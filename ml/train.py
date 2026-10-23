"""Reproducible small transfer model + integer-only TFLite export."""
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('KERAS_HOME', str(ROOT / 'data' / 'keras-cache'))
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
os.environ.setdefault('OMP_NUM_THREADS', '4')
import argparse
import csv
import json
import time
import platform
import numpy as np
from PIL import Image, ImageOps
import tensorflow as tf
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score

LABELS = ['glass','metal','plastic','paper','other']
SIZE = 96
OUT = ROOT / 'ml' / 'artifacts'


def preprocess(path,size=None):
    size=SIZE if size is None else size
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert('RGB')
        # Full-frame stretch, no cropping; same recipe must be used on the camera.
        pixels = np.asarray(image.resize((size,size), Image.Resampling.BILINEAR), dtype=np.float32)
    return pixels / 127.5 - 1.0


def batches(x,y=None, training=False):
    data = tf.data.Dataset.from_tensor_slices(x if y is None else (x,y))
    if training:
        data = data.shuffle(len(x), seed=42)
    options = tf.data.Options()
    options.threading.private_threadpool_size = 2
    return data.batch(32).with_options(options).prefetch(1)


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


def main():
    global OUT,SIZE
    parser = argparse.ArgumentParser()
    parser.add_argument('--fine-epochs',type=int,default=12)
    parser.add_argument('--architecture',choices=['v1','v2'],default='v2')
    parser.add_argument('--output',default='ml/artifacts')
    parser.add_argument('--manifest',default='ml/manifest.csv')
    parser.add_argument('--model-version',default=None)
    parser.add_argument('--camera-augmentation',action='store_true')
    parser.add_argument('--fine-layers',type=int,default=30)
    parser.add_argument('--fine-learning-rate',type=float,default=1e-5)
    parser.add_argument('--size',type=int,choices=(96,128),default=96)
    parser.add_argument('--alpha',type=float,default=None)
    args = parser.parse_args()
    SIZE=args.size
    OUT=(ROOT/args.output).resolve()
    if not OUT.is_relative_to(ROOT):
        raise ValueError('Output must stay in project workspace')
    start = time.perf_counter()
    tf.config.threading.set_intra_op_parallelism_threads(4)
    tf.config.threading.set_inter_op_parallelism_threads(2)
    tf.keras.utils.set_random_seed(42)
    OUT.mkdir(parents=True,exist_ok=True)
    with (ROOT/args.manifest).open(encoding='utf-8') as file:
        rows=list(csv.DictReader(file))
    sets={}
    for split in ['train','validation','test']:
        subset=[r for r in rows if r['split']==split]
        sets[split]=(np.stack([preprocess(ROOT/r['image_path']) for r in subset]),
                     np.array([LABELS.index(r['category']) for r in subset],dtype=np.int32))
    x,y=sets['train']; xv,yv=sets['validation']; xt,yt=sets['test']
    print('DATA', {s:len(a[1]) for s,a in sets.items()}, flush=True)
    base = (tf.keras.applications.MobileNet(input_shape=(SIZE,SIZE,3),alpha=args.alpha or .25,
                            include_top=False,weights='imagenet',pooling='avg') if args.architecture=='v1'
            else tf.keras.applications.MobileNetV2(input_shape=(SIZE,SIZE,3),alpha=args.alpha or .35,
                            include_top=False,weights='imagenet',pooling='avg'))
    base.trainable=False
    augmentation=tf.keras.Sequential([tf.keras.layers.RandomFlip('horizontal'),
        tf.keras.layers.RandomRotation(.08,fill_mode='reflect'),
        tf.keras.layers.RandomZoom(.18 if args.camera_augmentation else .10,fill_mode='reflect')])
    def augment_images(images):
        images=augmentation(images,training=True)
        if args.camera_augmentation:
            # Apply only to training; output inference preprocessing stays unchanged.
            rgb=(images+1.)*.5
            gains=tf.random.uniform((tf.shape(rgb)[0],1,1,3),.85,1.15)
            brightness=tf.random.uniform((tf.shape(rgb)[0],1,1,1),-.10,.10)
            edge=tf.random.uniform((tf.shape(rgb)[0],1,1,3),-.06,.06)
            gradient=tf.reshape(tf.linspace(-1.,1.,SIZE),(1,1,SIZE,1))
            rgb=tf.clip_by_value(rgb*gains+brightness+edge*gradient,0.,1.)
            images=rgb*2.-1.
        return images
    # Feature caching makes the first stage cheap on this CPU. Augmentation is train-only.
    feature_sets=[]
    for index in range(3):
        source=x if index==0 else np.concatenate([augment_images(b).numpy() for b in batches(x)])
        feature_sets.append(base.predict(batches(source),verbose=0))
        print('FEATURE PASS', index+1, flush=True)
    features=np.concatenate(feature_sets); feature_y=np.tile(y,3)
    validation_features=base.predict(batches(xv),verbose=0)
    head=tf.keras.Sequential([tf.keras.Input((base.output_shape[-1],)),tf.keras.layers.Dropout(.25),
                              tf.keras.layers.Dense(5,activation='softmax')],name='waste_head')
    counts=np.bincount(y,minlength=5)
    weights={i:float(len(y)/(5*counts[i])) for i in range(5)}
    head.compile(optimizer=tf.keras.optimizers.Adam(.001),
                 loss='sparse_categorical_crossentropy',metrics=['accuracy'])
    callbacks=[tf.keras.callbacks.EarlyStopping(monitor='val_loss',patience=7,restore_best_weights=True)]
    history=head.fit(batches(features,feature_y,True),
            validation_data=batches(validation_features,yv),epochs=60,class_weight=weights,
            callbacks=callbacks,verbose=2)
    input_layer=tf.keras.Input((SIZE,SIZE,3),name='rgb_normalized')
    output=head(base(input_layer,training=False))
    model=tf.keras.Model(input_layer,output,name='btu_waste_'+args.architecture)
    model.save(OUT/'baseline.keras')
    # Compile before measuring/selecting the frozen baseline.
    model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),loss='sparse_categorical_crossentropy',metrics=['accuracy'])
    baseline_loss=float(model.evaluate(batches(xv,yv),verbose=0)[0])
    best=OUT/'best.keras'
    model.save(best)
    fine_history={}
    if args.fine_epochs:
        base.trainable=True
        for layer in base.layers[:-args.fine_layers]:
            layer.trainable=False
        for layer in base.layers:
            if isinstance(layer,tf.keras.layers.BatchNormalization):
                layer.trainable=False
        model.compile(optimizer=tf.keras.optimizers.Adam(args.fine_learning_rate),loss='sparse_categorical_crossentropy',metrics=['accuracy'])
        def augmented(image,label):
            return augment_images(image),label
        training=batches(x,y,True).map(augmented,num_parallel_calls=1)
        checkpoint=tf.keras.callbacks.ModelCheckpoint(best,monitor='val_loss',save_best_only=True,
                                                       initial_value_threshold=baseline_loss)
        fine=model.fit(training,validation_data=batches(xv,yv),epochs=args.fine_epochs,
             class_weight=weights,callbacks=[checkpoint,tf.keras.callbacks.EarlyStopping(monitor='val_loss',patience=4)],verbose=2)
        fine_history=fine.history
    model=tf.keras.models.load_model(best)
    validation_scores=model.predict(batches(xv),verbose=0)
    float_scores=model.predict(batches(xt),verbose=0)
    model.export(str(OUT/'saved_model'),verbose=False)
    float_converter=tf.lite.TFLiteConverter.from_saved_model(str(OUT/'saved_model'))
    (OUT/'btu_float32.tflite').write_bytes(float_converter.convert())
    calibration=[]
    rng=np.random.default_rng(42)
    for label in range(5):
        indexes=np.where(y==label)[0]
        calibration.extend(rng.choice(indexes,min(40,len(indexes)),replace=False).tolist())
    def representative():
        for index in calibration:
            yield [x[index:index+1]]
    converter=tf.lite.TFLiteConverter.from_saved_model(str(OUT/'saved_model'))
    converter.optimizations=[tf.lite.Optimize.DEFAULT]
    converter.representative_dataset=representative
    converter.target_spec.supported_ops=[tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type=tf.int8
    converter.inference_output_type=tf.int8
    blob=converter.convert()
    (OUT/'btu_int8.tflite').write_bytes(blob)
    interpreter=tf.lite.Interpreter(model_content=blob,num_threads=4)
    interpreter.allocate_tensors()
    inp=interpreter.get_input_details()[0]; out=interpreter.get_output_details()[0]
    input_scale,input_zero=inp['quantization']; output_scale,output_zero=out['quantization']
    scores=[]; timings=[]
    for image in xt:
        quantized=np.clip(np.rint(image/input_scale+input_zero),-128,127).astype(np.int8)[None]
        interpreter.set_tensor(inp['index'],quantized)
        before=time.perf_counter(); interpreter.invoke(); timings.append((time.perf_counter()-before)*1000)
        scores.append((interpreter.get_tensor(out['index'])[0].astype(np.float32)-output_zero)*output_scale)
    scores=np.array(scores)
    ops=sorted(set(o['op_name'] for o in interpreter._get_ops_details() if o['op_name']!='DELEGATE'))
    metadata={'model_version':args.model_version or 'trashnet-mn'+args.architecture+'-96-prototype-v1','architecture':args.architecture,
        'labels':LABELS,'input_shape':[1,SIZE,SIZE,3],
        'color':'RGB','resize':f'full-frame bilinear stretch {SIZE}x{SIZE}; EXIF corrected for uploaded photos',
        'normalization':'pixel / 127.5 - 1.0', 'input_dtype':'int8',
        'input_quantization':{'scale':input_scale,'zero_point':input_zero},
        'output_dtype':'int8','output_quantization':{'scale':output_scale,'zero_point':output_zero},
        'operator_names':ops,'model_bytes':len(blob),'parameter_count':model.count_params(),
        'device_validated':False,'tensor_arena_bytes':None,
        'score_threshold':.8,'threshold_status':'provisional; not calibrated to hardware or guaranteed accuracy',
        'tensorflow_version':tf.__version__}
    report={'model':metadata,'validation_float':evaluate(yv,validation_scores),'test_float':evaluate(yt,float_scores),
        'test_int8':evaluate(yt,scores),'float_int8_argmax_agreement':float((scores.argmax(1)==float_scores.argmax(1)).mean()),
        'cpu_int8_ms':{'median':float(np.median(timings[1:])),'p95':float(np.percentile(timings[1:],95)),
                       'note':'This PC only; not ESP32 timing'},
        'training_seconds':time.perf_counter()-start,'python_version':platform.python_version(),
        'history':{'head':history.history,'fine':fine_history},
        'manifest':args.manifest,'training_config':vars(args),'split_counts':{s:len(a[1]) for s,a in sets.items()},
        'limitations':['Public dataset only; no ESP32-CAM samples',
                       'Visual grouping cannot guarantee physical-object holdout',
                       'Other is a heterogeneous material class; unknown objects are not validated',
                       'Tensor arena and ESP32 operator compatibility not tested']}
    (OUT/'metadata.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    (OUT/'evaluation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    header=['// Generated INT8 model. Device inference is not validated.','#pragma once','#include <stdint.h>',
            'alignas(16) const unsigned char btu_model[] = {']
    header += ['  '+', '.join(f'0x{v:02x}' for v in blob[i:i+16])+',' for i in range(0,len(blob),16)]
    header += ['};',f'const unsigned int btu_model_len = {len(blob)};']
    (OUT/'btu_model.h').write_text('\n'.join(header),encoding='ascii')
    (OUT/'labels.txt').write_text('\n'.join(LABELS)+'\n',encoding='utf-8')
    np.savez_compressed(OUT/'test_predictions.npz',true=yt,float_scores=float_scores,int8_scores=scores)
    print('RESULT',json.dumps({'float_accuracy':report['test_float']['accuracy'],
        'int8_accuracy':report['test_int8']['accuracy'],
        'int8_macro_f1':report['test_int8']['classification_report']['macro avg']['f1-score'],
        'bytes':len(blob),'seconds':report['training_seconds']}),flush=True)


if __name__=='__main__':
    main()
