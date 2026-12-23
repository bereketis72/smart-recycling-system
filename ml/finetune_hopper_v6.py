"""Fine-tune v5 MobileNetV1-192 into v6 using real ESP32-CAM hopper & user photos (no synthetic data)."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('KERAS_HOME', str(ROOT / 'data' / 'keras-cache'))
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
os.environ.setdefault('OMP_NUM_THREADS', '12')

import csv
import json
import sqlite3
import time
import platform
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageOps
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

LABELS = ['glass', 'metal', 'plastic', 'paper', 'other']
SIZE = 192
BASE_KERAS = ROOT / 'ml' / 'artifacts_retrained_v5' / 'best.keras'
BASE_TFLITE = ROOT / 'ml' / 'artifacts_retrained_v5' / 'btu_int8.tflite'
MANIFEST = ROOT / 'ml' / 'retraining_manifest.csv'
TRIALS_DB = ROOT / 'data' / 'camera_trials' / 'trials.sqlite3'
TRIALS_DIR = ROOT / 'data' / 'camera_trials'
USER_SAMPLES_DIR = ROOT / 'data' / 'real_user_samples'
OUT = ROOT / 'ml' / 'artifacts_retrained_v6'


def _load_u8(path: Path, size: int = SIZE) -> np.ndarray:
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert('RGB')
        return np.asarray(image.resize((size, size), Image.Resampling.BILINEAR), dtype=np.uint8)


def evaluate(labels: np.ndarray, scores: np.ndarray) -> dict:
    prediction = np.argmax(scores, axis=1)
    accepted = np.max(scores, axis=1) >= 0.8
    return {
        'accuracy': float(accuracy_score(labels, prediction)),
        'classification_report': classification_report(
            labels, prediction, labels=list(range(5)),
            target_names=LABELS, output_dict=True, zero_division=0,
        ),
        'confusion_matrix': confusion_matrix(labels, prediction, labels=list(range(5))).tolist(),
        'threshold_0_8': {
            'accepted_count': int(accepted.sum()),
            'total_count': len(labels),
            'coverage': float(accepted.mean()),
            'accepted_accuracy': float((prediction[accepted] == labels[accepted]).mean()) if accepted.any() else None,
        },
    }


def eval_tflite_int8(blob: bytes, images_u8: np.ndarray):
    interpreter = tf.lite.Interpreter(model_content=blob, num_threads=8)
    interpreter.allocate_tensors()
    inp = interpreter.get_input_details()[0]
    out = interpreter.get_output_details()[0]
    input_scale, input_zero = inp['quantization']
    output_scale, output_zero = out['quantization']
    scores = []
    timings = []
    for raw in images_u8:
        norm = raw.astype(np.float32) / 127.5 - 1.0
        quantized = np.clip(np.rint(norm / input_scale + input_zero), -128, 127).astype(np.int8)[None]
        interpreter.set_tensor(inp['index'], quantized)
        before = time.perf_counter()
        interpreter.invoke()
        timings.append((time.perf_counter() - before) * 1000)
        scores.append((interpreter.get_tensor(out['index'])[0].astype(np.float32) - output_zero) * output_scale)
    ops = sorted(set(o['op_name'] for o in interpreter._get_ops_details() if o['op_name'] != 'DELEGATE'))
    return np.array(scores), timings, (input_scale, input_zero), (output_scale, output_zero), ops


def collect_real_hopper_samples():
    samples = []
    if TRIALS_DB.exists():
        conn = sqlite3.connect(str(TRIALS_DB))
        rows = conn.execute(
            "SELECT id, expected FROM trials WHERE expected IN ('glass','metal','plastic','paper','other')"
        ).fetchall()
        conn.close()
        for trial_id, expected in rows:
            img_path = TRIALS_DIR / f'{trial_id}.jpg'
            if img_path.exists():
                samples.append((img_path, expected, 'esp32_hopper'))
    if USER_SAMPLES_DIR.exists():
        for cat in LABELS:
            cat_dir = USER_SAMPLES_DIR / cat
            if not cat_dir.exists():
                continue
            for img_path in sorted(cat_dir.iterdir()):
                if img_path.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp'):
                    samples.append((img_path, cat, 'user_real_photo'))
    return samples


def main():
    start = time.perf_counter()
    tf.config.threading.set_intra_op_parallelism_threads(12)
    tf.config.threading.set_inter_op_parallelism_threads(4)
    tf.keras.utils.set_random_seed(42)
    rng = np.random.default_rng(42)
    OUT.mkdir(parents=True, exist_ok=True)

    hopper_samples = collect_real_hopper_samples()
    if not hopper_samples:
        raise RuntimeError('No labeled real hopper/user photos found!')
    hopper_counts = {c: sum(1 for _, cat, _ in hopper_samples if cat == c) for c in LABELS}
    print(f'REAL_HOPPER_SAMPLES total={len(hopper_samples)} counts={hopper_counts}', flush=True)

    with ThreadPoolExecutor(max_workers=8) as pool:
        xh_u8 = np.stack(list(pool.map(lambda s: _load_u8(s[0]), hopper_samples)))
    yh = np.array([LABELS.index(s[1]) for s in hopper_samples], dtype=np.int32)

    # Evaluate existing v5 INT8 model on real hopper samples
    v5_blob = BASE_TFLITE.read_bytes()
    v5_hopper_scores, _, _, _, _ = eval_tflite_int8(v5_blob, xh_u8)
    v5_hopper_eval = evaluate(yh, v5_hopper_scores)
    print(f"V5_BASELINE_ON_HOPPER acc={v5_hopper_eval['accuracy']:.4f}", flush=True)

    # Load public real dataset splits from retraining_manifest.csv
    with MANIFEST.open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))

    train_by_cat = {c: [] for c in LABELS}
    val_by_cat = {c: [] for c in LABELS}
    test_rows = []
    for r in rows:
        if r['split'] == 'train':
            train_by_cat[r['category']].append(r)
        elif r['split'] == 'validation':
            val_by_cat[r['category']].append(r)
        elif r['split'] == 'test':
            test_rows.append(r)

    # Stratified subsample of public real train (600/class = 3000) + val (200/class = 1000) for fast domain adaptation
    pub_train_rows = []
    pub_val_rows = []
    for c in LABELS:
        t_idx = rng.choice(len(train_by_cat[c]), min(600, len(train_by_cat[c])), replace=False)
        pub_train_rows.extend(train_by_cat[c][i] for i in t_idx)
        v_idx = rng.choice(len(val_by_cat[c]), min(200, len(val_by_cat[c])), replace=False)
        pub_val_rows.extend(val_by_cat[c][i] for i in v_idx)

    with ThreadPoolExecutor(max_workers=8) as pool:
        xp_u8 = np.stack(list(pool.map(lambda r: _load_u8(ROOT / r['image_path']), pub_train_rows, chunksize=64)))
        yp = np.array([LABELS.index(r['category']) for r in pub_train_rows], dtype=np.int32)
        xv_u8 = np.stack(list(pool.map(lambda r: _load_u8(ROOT / r['image_path']), pub_val_rows, chunksize=64)))
        yv = np.array([LABELS.index(r['category']) for r in pub_val_rows], dtype=np.int32)
        xt_u8 = np.stack(list(pool.map(lambda r: _load_u8(ROOT / r['image_path']), test_rows, chunksize=64)))
        yt = np.array([LABELS.index(r['category']) for r in test_rows], dtype=np.int32)

    print(
        f'LOADED public_train={len(yp)} public_val={len(yv)} public_test={len(yt)} sec={time.perf_counter()-start:.1f}',
        flush=True,
    )

    # Oversample real hopper photos to ~240/class so domain adaptation is strong without synthetic generation
    oversampled_x = [xp_u8]
    oversampled_y = [yp]
    target_per_class = 240
    for cls_idx in range(5):
        cls_indices = np.where(yh == cls_idx)[0]
        if len(cls_indices) == 0:
            continue
        repeats = max(1, target_per_class // len(cls_indices))
        rem = target_per_class - repeats * len(cls_indices)
        chosen = np.concatenate([np.tile(cls_indices, repeats), rng.choice(cls_indices, rem, replace=True) if rem > 0 else np.array([], dtype=np.int64)])
        oversampled_x.append(xh_u8[chosen])
        oversampled_y.append(yh[chosen])

    x_train_u8 = np.concatenate(oversampled_x, axis=0)
    y_train = np.concatenate(oversampled_y, axis=0)
    y_train_oh = tf.one_hot(y_train, 5).numpy()

    # Combined validation: 1000 public val + real hopper samples (repeated 3x to balance val_loss)
    xv_comb_u8 = np.concatenate([xv_u8, xh_u8, xh_u8, xh_u8], axis=0)
    yv_comb = np.concatenate([yv, yh, yh, yh], axis=0)
    yv_comb_oh = tf.one_hot(yv_comb, 5).numpy()

    print(f'TRAIN_MIX total={len(y_train)} (public={len(yp)} + oversampled_hopper={len(y_train)-len(yp)})', flush=True)

    # Augmentation (applied on real photos during training only)
    augmentation = tf.keras.Sequential([
        tf.keras.layers.RandomFlip('horizontal'),
        tf.keras.layers.RandomRotation(0.08, fill_mode='reflect'),
        tf.keras.layers.RandomZoom(0.14, fill_mode='reflect'),
    ])

    def augment_images(images):
        images = augmentation(images, training=True)
        rgb = (images + 1.0) * 0.5
        gains = tf.random.uniform((tf.shape(rgb)[0], 1, 1, 3), 0.88, 1.12)
        brightness = tf.random.uniform((tf.shape(rgb)[0], 1, 1, 1), -0.08, 0.08)
        contrast = tf.random.uniform((tf.shape(rgb)[0], 1, 1, 1), 0.90, 1.12)
        rgb = (rgb - 0.5) * contrast + 0.5
        rgb = tf.clip_by_value(rgb * gains + brightness, 0.0, 1.0)
        return rgb * 2.0 - 1.0

    batch_size = 48

    def make_ds(arr_u8, labels_oh=None, training=False, augment=False):
        ds = tf.data.Dataset.from_tensor_slices(arr_u8 if labels_oh is None else (arr_u8, labels_oh))
        if training:
            ds = ds.shuffle(len(arr_u8), seed=42, reshuffle_each_iteration=True)
        ds = ds.batch(batch_size)
        if labels_oh is None:
            ds = ds.map(
                lambda b: augment_images(tf.cast(b, tf.float32) / 127.5 - 1.0) if augment else (tf.cast(b, tf.float32) / 127.5 - 1.0),
                num_parallel_calls=4,
            )
        else:
            ds = ds.map(
                lambda b, lbl: (
                    augment_images(tf.cast(b, tf.float32) / 127.5 - 1.0) if augment else (tf.cast(b, tf.float32) / 127.5 - 1.0),
                    lbl,
                ),
                num_parallel_calls=4,
            )
        return ds.prefetch(2)

    # Load v5 best.keras and unfreeze top 35 backbone layers (keep BatchNorm frozen for stability)
    model = tf.keras.models.load_model(BASE_KERAS)
    backbone_layers = [
        l for l in model.layers
        if l.name not in ('head_drop1', 'head_dense', 'head_relu6', 'head_drop2', 'waste_probs')
    ]
    for layer in backbone_layers:
        layer.trainable = True
    fine_layers = 35
    if fine_layers < len(backbone_layers):
        for layer in backbone_layers[:-fine_layers]:
            layer.trainable = False
    for layer in model.layers:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False

    epochs = 8
    steps_per_epoch = int(np.ceil(len(x_train_u8) / batch_size))
    lr_schedule = tf.keras.optimizers.schedules.CosineDecay(
        initial_learning_rate=5e-5,
        decay_steps=max(1, steps_per_epoch * epochs),
        alpha=0.05,
    )
    loss_fn = tf.keras.losses.CategoricalCrossentropy(label_smoothing=0.04)
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=lr_schedule, clipnorm=1.0),
        loss=loss_fn,
        metrics=['accuracy'],
    )

    best_path = OUT / 'best.keras'
    checkpoint = tf.keras.callbacks.ModelCheckpoint(best_path, monitor='val_loss', save_best_only=True)
    early_stop = tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=3, restore_best_weights=True)

    history = model.fit(
        make_ds(x_train_u8, y_train_oh, training=True, augment=True),
        validation_data=make_ds(xv_comb_u8, yv_comb_oh),
        epochs=epochs,
        callbacks=[checkpoint, early_stop],
        verbose=2,
    )

    model = tf.keras.models.load_model(best_path)
    val_float_scores = model.predict(make_ds(xv_u8), verbose=0)
    test_float_scores = model.predict(make_ds(xt_u8), verbose=0)
    hopper_float_scores = model.predict(make_ds(xh_u8), verbose=0)

    model.export(str(OUT / 'saved_model'), verbose=False)
    float_converter = tf.lite.TFLiteConverter.from_saved_model(str(OUT / 'saved_model'))
    (OUT / 'btu_float32.tflite').write_bytes(float_converter.convert())

    # Representative dataset: 800 stratified public real images + ALL real hopper images
    cal_images = []
    for label in range(5):
        indexes = np.where(yp == label)[0]
        chosen = rng.choice(indexes, min(160, len(indexes)), replace=False)
        cal_images.append(xp_u8[chosen])
    cal_images.append(xh_u8)
    cal_arr = np.concatenate(cal_images, axis=0)
    rng.shuffle(cal_arr)

    def representative():
        for i in range(len(cal_arr)):
            yield [cal_arr[i:i + 1].astype(np.float32) / 127.5 - 1.0]

    converter = tf.lite.TFLiteConverter.from_saved_model(str(OUT / 'saved_model'))
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type = tf.int8
    converter.inference_output_type = tf.int8
    blob = converter.convert()
    (OUT / 'btu_int8.tflite').write_bytes(blob)

    val_int8_scores, _, _, _, _ = eval_tflite_int8(blob, xv_u8)
    test_int8_scores, timings, (input_scale, input_zero), (output_scale, output_zero), ops = eval_tflite_int8(blob, xt_u8)
    hopper_int8_scores, _, _, _, _ = eval_tflite_int8(blob, xh_u8)

    # Also check v5 on full test set from saved evaluation.json
    v5_eval_path = ROOT / 'ml' / 'artifacts_retrained_v5' / 'evaluation.json'
    v5_test_acc = None
    if v5_eval_path.exists():
        v5_test_acc = json.loads(v5_eval_path.read_text(encoding='utf-8'))['test_int8']['accuracy']

    metadata = {
        'model_version': 'btu-mixed-mnv1-192-hopper-v6',
        'architecture': 'v1',
        'alpha': 1.0,
        'labels': LABELS,
        'input_shape': [1, SIZE, SIZE, 3],
        'color': 'RGB',
        'resize': f'full-frame bilinear stretch {SIZE}x{SIZE}; EXIF corrected for uploaded photos',
        'normalization': 'pixel / 127.5 - 1.0',
        'input_dtype': 'int8',
        'input_quantization': {'scale': float(input_scale), 'zero_point': int(input_zero)},
        'output_dtype': 'int8',
        'output_quantization': {'scale': float(output_scale), 'zero_point': int(output_zero)},
        'operator_names': ops,
        'model_bytes': len(blob),
        'parameter_count': int(model.count_params()),
        'device_validated': False,
        'tensor_arena_bytes': None,
        'score_threshold': 0.8,
        'threshold_status': 'provisional; fine-tuned with real ESP32-CAM hopper photos (no synthetic data)',
        'tensorflow_version': tf.__version__,
    }

    report = {
        'model': metadata,
        'base_model': 'btu-mixed-mnv1-192-retrained-v5',
        'real_hopper_samples': {
            'total': len(hopper_samples),
            'counts': hopper_counts,
            'synthetic_data_used': False,
        },
        'v5_baseline_hopper_int8': v5_hopper_eval,
        'v6_hopper_float': evaluate(yh, hopper_float_scores),
        'v6_hopper_int8': evaluate(yh, hopper_int8_scores),
        'v5_public_test_int8_accuracy': v5_test_acc,
        'validation_float': evaluate(yv, val_float_scores),
        'validation_int8': evaluate(yv, val_int8_scores),
        'test_float': evaluate(yt, test_float_scores),
        'test_int8': evaluate(yt, test_int8_scores),
        'float_int8_argmax_agreement': float((test_int8_scores.argmax(1) == test_float_scores.argmax(1)).mean()),
        'cpu_int8_ms': {
            'median': float(np.median(timings[1:])),
            'p95': float(np.percentile(timings[1:], 95)),
        },
        'training_seconds': time.perf_counter() - start,
        'python_version': platform.python_version(),
        'history': {k: [float(v) for v in vals] for k, vals in history.history.items()},
    }

    (OUT / 'metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    (OUT / 'evaluation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    (OUT / 'labels.txt').write_text('\n'.join(LABELS) + '\n', encoding='utf-8')

    summary = {
        'v5_public_test_int8': v5_test_acc,
        'v6_public_test_int8': report['test_int8']['accuracy'],
        'v6_public_test_macro_f1': report['test_int8']['classification_report']['macro avg']['f1-score'],
        'v5_hopper_int8': v5_hopper_eval['accuracy'],
        'v6_hopper_int8': report['v6_hopper_int8']['accuracy'],
        'v6_hopper_macro_f1': report['v6_hopper_int8']['classification_report']['macro avg']['f1-score'],
        'agreement': report['float_int8_argmax_agreement'],
        'bytes': len(blob),
        'seconds': round(report['training_seconds'], 1),
    }
    print('RESULT_V6', json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
