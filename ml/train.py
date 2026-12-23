"""Reproducible transfer model + integer-only TFLite export."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('KERAS_HOME', str(ROOT / 'data' / 'keras-cache'))
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
os.environ.setdefault('OMP_NUM_THREADS', '12')
import argparse
import csv
import json
import time
import platform
from types import SimpleNamespace
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageOps
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

LABELS = ['glass','metal','plastic','paper','other']
SIZE = 96
OUT = ROOT / 'ml' / 'artifacts'


def _load_u8(path, size):
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert('RGB')
        # Full-frame stretch, no cropping; same recipe must be used on the camera.
        return np.asarray(image.resize((size, size), Image.Resampling.BILINEAR), dtype=np.uint8)


def preprocess(path, size=None):
    size = SIZE if size is None else size
    return _load_u8(path, size).astype(np.float32) / 127.5 - 1.0


def evaluate(labels, scores):
    prediction = np.argmax(scores, axis=1)
    accepted = np.max(scores, axis=1) >= .8
    return {
        'accuracy':float(accuracy_score(labels,prediction)),
        'classification_report':classification_report(labels,prediction,labels=list(range(5)),
                             target_names=LABELS,output_dict=True,zero_division=0),
        'confusion_matrix':confusion_matrix(labels,prediction,labels=list(range(5))).tolist(),
        'threshold_0_8':{'accepted_count':int(accepted.sum()),'total_count':len(labels),
                        'coverage':float(accepted.mean()),
                        'accepted_accuracy':float((prediction[accepted]==labels[accepted]).mean()) if accepted.any() else None},
    }


def _eval_tflite_int8(blob, images_u8):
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


def main():
    global OUT, SIZE
    parser = argparse.ArgumentParser()
    parser.add_argument('--fine-epochs', type=int, default=14)
    parser.add_argument('--architecture', choices=['v1', 'v2'], default='v1')
    parser.add_argument('--output', default='ml/artifacts')
    parser.add_argument('--manifest', default='ml/manifest.csv')
    parser.add_argument('--model-version', default=None)
    parser.add_argument('--camera-augmentation', action='store_true')
    parser.add_argument('--fine-layers', type=int, default=65)
    parser.add_argument('--fine-learning-rate', type=float, default=1.5e-4)
    parser.add_argument('--size', type=int, choices=(96, 128, 160, 192, 224), default=192)
    parser.add_argument('--alpha', type=float, default=None)
    parser.add_argument('--batch-size', type=int, default=48)
    parser.add_argument('--head-units', type=int, default=256)
    parser.add_argument('--label-smoothing', type=float, default=0.05)
    parser.add_argument('--weight-power', type=float, default=0.35)
    parser.add_argument('--feature-passes', type=int, default=3)
    parser.add_argument('--head-epochs', type=int, default=35)
    parser.add_argument('--resume-head', default=None, help='Continue this experiment from its saved head checkpoint')
    parser.add_argument('--rotation-factor', type=float, default=0.08)
    parser.add_argument('--translation-factor', type=float, default=0.0)
    args = parser.parse_args()
    if not (1 <= args.head_epochs <= 100 and 0 <= args.rotation_factor <= 0.5 and 0 <= args.translation_factor <= 0.3):
        parser.error('Invalid epoch count or augmentation factor')
    SIZE = args.size
    OUT = (ROOT / args.output).resolve()
    if not OUT.is_relative_to(ROOT):
        raise ValueError('Output must stay in project workspace')
    start = time.perf_counter()
    tf.config.threading.set_intra_op_parallelism_threads(12)
    tf.config.threading.set_inter_op_parallelism_threads(4)
    tf.keras.utils.set_random_seed(42)
    OUT.mkdir(parents=True, exist_ok=True)

    with (ROOT / args.manifest).open(encoding='utf-8-sig') as file:
        rows = list(csv.DictReader(file))
    sets = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for split in ['train', 'validation', 'test']:
            subset = [r for r in rows if r['split'] == split]
            imgs = list(pool.map(lambda r: _load_u8(ROOT / r['image_path'], SIZE), subset, chunksize=64))
            sets[split] = (
                np.stack(imgs),
                np.array([LABELS.index(r['category']) for r in subset], dtype=np.int32),
            )
    x_u8, y = sets['train']
    xv_u8, yv = sets['validation']
    xt_u8, yt = sets['test']
    y_oh = tf.one_hot(y, 5).numpy()
    yv_oh = tf.one_hot(yv, 5).numpy()
    print('DATA', {s: len(a[1]) for s, a in sets.items()}, f'load_sec={time.perf_counter()-start:.1f}', flush=True)

    alpha = args.alpha or (1.0 if SIZE >= 160 and args.architecture == 'v1' else (0.25 if args.architecture == 'v1' else 0.35))
    base = (
        tf.keras.applications.MobileNet(
            input_shape=(SIZE, SIZE, 3), alpha=alpha, include_top=False, weights='imagenet', pooling='avg'
        )
        if args.architecture == 'v1'
        else tf.keras.applications.MobileNetV2(
            input_shape=(SIZE, SIZE, 3), alpha=alpha, include_top=False, weights='imagenet', pooling='avg'
        )
    )
    base.trainable = False

    augmentation = tf.keras.Sequential([
        tf.keras.layers.RandomFlip('horizontal'),
        tf.keras.layers.RandomRotation(args.rotation_factor, fill_mode='reflect'),
        tf.keras.layers.RandomTranslation(args.translation_factor,args.translation_factor,fill_mode='reflect'),
        tf.keras.layers.RandomZoom(0.16 if args.camera_augmentation else 0.10, fill_mode='reflect'),
    ])

    def augment_images(images):
        images = augmentation(images, training=True)
        if args.camera_augmentation:
            # Apply only to training; output inference preprocessing stays unchanged.
            rgb = (images + 1.0) * 0.5
            gains = tf.random.uniform((tf.shape(rgb)[0], 1, 1, 3), 0.84, 1.16)
            brightness = tf.random.uniform((tf.shape(rgb)[0], 1, 1, 1), -0.10, 0.10)
            contrast = tf.random.uniform((tf.shape(rgb)[0], 1, 1, 1), 0.88, 1.14)
            edge = tf.random.uniform((tf.shape(rgb)[0], 1, 1, 3), -0.07, 0.07)
            gradient = tf.reshape(tf.linspace(-1.0, 1.0, SIZE), (1, 1, SIZE, 1))
            rgb = (rgb - 0.5) * contrast + 0.5
            rgb = tf.clip_by_value(rgb * gains + brightness + edge * gradient, 0.0, 1.0)
            images = rgb * 2.0 - 1.0
        return images

    def u8_ds(arr_u8, labels_oh=None, training=False, augment=False):
        ds = tf.data.Dataset.from_tensor_slices(arr_u8 if labels_oh is None else (arr_u8, labels_oh))
        if training:
            ds = ds.shuffle(len(arr_u8), seed=42, reshuffle_each_iteration=True)
        ds = ds.batch(args.batch_size)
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

    def feat_ds(feats, labels_oh, training=False):
        ds = tf.data.Dataset.from_tensor_slices((feats, labels_oh))
        if training:
            ds = ds.shuffle(len(feats), seed=42, reshuffle_each_iteration=True)
        return ds.batch(args.batch_size).prefetch(2)

    counts = np.bincount(y, minlength=5)
    weights = {i: float((len(y) / (5.0 * counts[i])) ** args.weight_power) for i in range(5)}
    loss_fn = tf.keras.losses.CategoricalCrossentropy(label_smoothing=args.label_smoothing)

    if args.resume_head is None:
        # Stage 1: Feature caching for fast head warmup.
        feature_sets = []
        for index in range(args.feature_passes):
            t_pass = time.perf_counter()
            feature_sets.append(base.predict(u8_ds(x_u8, augment=(index > 0)), verbose=0))
            print('FEATURE PASS', index + 1, f'sec={time.perf_counter()-t_pass:.1f}', flush=True)
        features = np.concatenate(feature_sets)
        feature_y_oh = np.tile(y_oh, (args.feature_passes, 1))
        validation_features = base.predict(u8_ds(xv_u8), verbose=0)

        head_layers = [tf.keras.Input((base.output_shape[-1],)), tf.keras.layers.Dropout(0.30, name='head_drop1')]
        if args.head_units > 0:
            head_layers += [
                tf.keras.layers.Dense(args.head_units, kernel_regularizer=tf.keras.regularizers.l2(1e-4), name='head_dense'),
                tf.keras.layers.ReLU(max_value=6.0, name='head_relu6'),
                tf.keras.layers.Dropout(0.20, name='head_drop2'),
            ]
        head_layers.append(tf.keras.layers.Dense(5, activation='softmax', name='waste_probs'))
        head_warmup = tf.keras.Sequential(head_layers, name='waste_head')

        head_steps = max(1, int(np.ceil(len(features) / args.batch_size)) * args.head_epochs)
        head_lr = tf.keras.optimizers.schedules.CosineDecay(initial_learning_rate=1e-3, decay_steps=head_steps, alpha=0.05)
        head_warmup.compile(optimizer=tf.keras.optimizers.Adam(head_lr), loss=loss_fn, metrics=['accuracy'])
        callbacks = [tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=7, restore_best_weights=True)]
        history = head_warmup.fit(
            feat_ds(features, feature_y_oh, training=True),
            validation_data=feat_ds(validation_features, yv_oh),
            epochs=args.head_epochs,
            class_weight=weights,
            callbacks=callbacks,
            verbose=2,
        )
        del features, feature_sets, validation_features

        # Build a flat Functional graph so BatchNormalization folds cleanly into Conv/DepthwiseConv for INT8 TFLite.
        z = tf.keras.layers.Dropout(0.30, name='head_drop1')(base.output)
        if args.head_units > 0:
            flat_dense = tf.keras.layers.Dense(args.head_units, kernel_regularizer=tf.keras.regularizers.l2(1e-4), name='head_dense')
            z = flat_dense(z)
            z = tf.keras.layers.ReLU(max_value=6.0, name='head_relu6')(z)
            z = tf.keras.layers.Dropout(0.20, name='head_drop2')(z)
            flat_dense.set_weights(head_warmup.get_layer('head_dense').get_weights())
        flat_out = tf.keras.layers.Dense(5, activation='softmax', name='waste_probs')
        output = flat_out(z)
        flat_out.set_weights(head_warmup.get_layer('waste_probs').get_weights())

        model = tf.keras.Model(inputs=base.input, outputs=output, name='btu_waste_' + args.architecture)
        model.save(OUT / 'baseline.keras')
    else:
        resume_path=(ROOT / args.resume_head).resolve()
        if not resume_path.is_relative_to(ROOT):
            raise ValueError('Resume checkpoint must stay in workspace')
        model=tf.keras.models.load_model(resume_path)
        if tuple(model.input_shape[1:])!=(SIZE,SIZE,3) or model.output_shape[-1]!=5:
            raise ValueError('Resume checkpoint shape does not match training task')
        history=SimpleNamespace(history={})
        model.save(OUT / 'baseline.keras')
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5), loss=loss_fn, metrics=['accuracy'])
    baseline_eval = model.evaluate(u8_ds(xv_u8, yv_oh), verbose=0)
    baseline_loss = float(baseline_eval[0])
    print(f'BASELINE val_loss={baseline_loss:.4f} val_acc={baseline_eval[1]:.4f}', flush=True)
    best = OUT / 'best.keras'
    model.save(best)

    fine_history = {}
    if args.fine_epochs:
        # Unfreeze top backbone layers while keeping BatchNormalization in inference mode.
        backbone_layers = [l for l in model.layers if l.name not in ('head_drop1', 'head_dense', 'head_relu6', 'head_drop2', 'waste_probs')]
        for layer in backbone_layers:
            layer.trainable = True
        if args.fine_layers < len(backbone_layers):
            for layer in backbone_layers[:-args.fine_layers]:
                layer.trainable = False
        for layer in model.layers:
            if isinstance(layer, tf.keras.layers.BatchNormalization):
                layer.trainable = False

        steps_per_epoch = int(np.ceil(len(x_u8) / args.batch_size))
        fine_schedule = tf.keras.optimizers.schedules.CosineDecay(
            initial_learning_rate=args.fine_learning_rate,
            decay_steps=max(1, steps_per_epoch * args.fine_epochs),
            alpha=0.02,
        )
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=fine_schedule, clipnorm=1.0),
            loss=loss_fn,
            metrics=['accuracy'],
        )
        checkpoint = tf.keras.callbacks.ModelCheckpoint(
            best, monitor='val_loss', save_best_only=True, initial_value_threshold=baseline_loss
        )
        fine = model.fit(
            u8_ds(x_u8, y_oh, training=True, augment=True),
            validation_data=u8_ds(xv_u8, yv_oh),
            epochs=args.fine_epochs,
            class_weight=weights,
            callbacks=[checkpoint, tf.keras.callbacks.EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)],
            verbose=2,
        )
        fine_history = fine.history

    model = tf.keras.models.load_model(best)
    validation_scores = model.predict(u8_ds(xv_u8), verbose=0)
    float_scores = model.predict(u8_ds(xt_u8), verbose=0)
    model.export(str(OUT / 'saved_model'), verbose=False)
    float_converter = tf.lite.TFLiteConverter.from_saved_model(str(OUT / 'saved_model'))
    (OUT / 'btu_float32.tflite').write_bytes(float_converter.convert())

    # Stratified 1,000-sample representative dataset across all 5 classes for accurate INT8 activation ranges.
    calibration = []
    rng = np.random.default_rng(42)
    for label in range(5):
        indexes = np.where(y == label)[0]
        calibration.extend(rng.choice(indexes, min(200, len(indexes)), replace=False).tolist())
    rng.shuffle(calibration)

    def representative():
        for index in calibration:
            yield [x_u8[index:index + 1].astype(np.float32) / 127.5 - 1.0]

    converter = tf.lite.TFLiteConverter.from_saved_model(str(OUT / 'saved_model'))
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    converter.representative_dataset = representative
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type = tf.int8
    converter.inference_output_type = tf.int8
    blob = converter.convert()
    (OUT / 'btu_int8.tflite').write_bytes(blob)

    val_int8_scores, _, _, _, _ = _eval_tflite_int8(blob, xv_u8)
    scores, timings, (input_scale, input_zero), (output_scale, output_zero), ops = _eval_tflite_int8(blob, xt_u8)

    metadata = {
        'model_version': args.model_version or f'btu-mixed-mn{args.architecture}-{SIZE}-retrained-v5',
        'architecture': args.architecture,
        'alpha': alpha,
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
        'threshold_status': 'provisional; not calibrated to hardware or guaranteed accuracy',
        'tensorflow_version': tf.__version__,
    }
    report = {
        'model': metadata,
        'validation_float': evaluate(yv, validation_scores),
        'validation_int8': evaluate(yv, val_int8_scores),
        'test_float': evaluate(yt, float_scores),
        'test_int8': evaluate(yt, scores),
        'float_int8_argmax_agreement': float((scores.argmax(1) == float_scores.argmax(1)).mean()),
        'cpu_int8_ms': {
            'median': float(np.median(timings[1:])),
            'p95': float(np.percentile(timings[1:], 95)),
            'note': 'This PC only; not ESP32 timing',
        },
        'training_seconds': time.perf_counter() - start,
        'python_version': platform.python_version(),
        'history': {
            'head': {k: [float(v) for v in vals] for k, vals in history.history.items()},
            'fine': {k: [float(v) for v in vals] for k, vals in fine_history.items()},
        },
        'manifest': args.manifest,
        'training_config': vars(args),
        'split_counts': {s: len(a[1]) for s, a in sets.items()},
        'limitations': [
            'Public dataset only; no ESP32-CAM samples',
            'Visual grouping cannot guarantee physical-object holdout',
            'Other is a heterogeneous material class; unknown objects are not validated',
            'Tensor arena and ESP32 operator compatibility not tested (desktop INT8 inference model)',
        ],
    }
    (OUT / 'metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    (OUT / 'evaluation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    header = [
        '// Generated INT8 model. Device inference is not validated.',
        '#pragma once',
        '#include <stdint.h>',
        'alignas(16) const unsigned char btu_model[] = {',
    ]
    header += ['  ' + ', '.join(f'0x{v:02x}' for v in blob[i:i + 16]) + ',' for i in range(0, len(blob), 16)]
    header += ['};', f'const unsigned int btu_model_len = {len(blob)};']
    (OUT / 'btu_model.h').write_text('\n'.join(header), encoding='ascii')
    (OUT / 'labels.txt').write_text('\n'.join(LABELS) + '\n', encoding='utf-8')
    np.savez_compressed(OUT / 'test_predictions.npz', true=yt, float_scores=float_scores, int8_scores=scores)
    print(
        'RESULT',
        json.dumps({
            'val_float_accuracy': report['validation_float']['accuracy'],
            'val_int8_accuracy': report['validation_int8']['accuracy'],
            'float_accuracy': report['test_float']['accuracy'],
            'int8_accuracy': report['test_int8']['accuracy'],
            'int8_macro_f1': report['test_int8']['classification_report']['macro avg']['f1-score'],
            'agreement': report['float_int8_argmax_agreement'],
            'bytes': len(blob),
            'seconds': report['training_seconds'],
        }),
        flush=True,
    )


if __name__ == '__main__':
    main()
