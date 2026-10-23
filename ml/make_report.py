"""Build a readable model card and scientific evaluation plots."""
from pathlib import Path
import csv
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'ml'/'artifacts'
report=json.loads((OUT/'evaluation.json').read_text(encoding='utf-8'))
metadata=report['model']; scores=report['test_int8']; classes=metadata['labels']
names=['Cam','Metal','Plastik','Kağıt','Diğer']
provenance=json.loads((ROOT/'ml'/'dataset_provenance.json').read_text(encoding='utf-8'))
stats=scores['classification_report']; selected=scores['threshold_0_8']
lines=[
'# İlk kamera modeli — 4 Ekim 2026','',
'Bu dosya eğitim çıktılarından üretilmiştir. Model bilgisayarda çalışır; ESP32-CAM üzerinde doğrulanmadı.','',
f"Model: `{metadata['model_version']}`. Girdi: 96×96 RGB. Çıktı sırası: cam, metal, plastik, kağıt, diğer.",'',
f"INT8 dosya boyutu: **{metadata['model_bytes']:,} bayt** ({metadata['model_bytes']/1024:.1f} KiB). Parametre: {metadata['parameter_count']:,}.",'',
'## Veri ve ayrım','',
'Kaynak: [TrashNet / Gary Thung ve Mindy Yang](https://github.com/garythung/trashnet). '
'[Resmi veri dağıtımı](https://huggingface.co/datasets/garythung/trashnet), MIT lisansı. Lisans kopyası `data/trashnet/LICENSE.txt` içinde.','',
'2.527 görüntü. Karton → kağıt; trash → diğer. 1.794 eğitim, 359 doğrulama ve 374 değerlendirme görüntüsü. '
'Aynı veya çok benzer görüntü grupları kümeler arasında paylaşılmadı. Fiziksel nesne kimlikleri mevcut olmadığından '
'tamamen farklı nesnelerle test garantisi yok.','',
'Bu açık veri holdout kümesi ilk INT8 küçültme sorununu fark etmekte kullanıldı; sonuçlar geliştirme kıyaslamasıdır. '
'Nihai bağımsız kabul testi gerçek kamerayla daha sonra toplanacak.','',
'## Ölçülen sonuç','',
f"Float model doğruluğu: **%{100*report['test_float']['accuracy']:.1f}**. INT8 model doğruluğu: **%{100*scores['accuracy']:.1f}**. "
'Bunlar 374 açık veri görüntüsüne ait sonuçlardır; gerçek kutunun başarı yüzdesi değildir.','',
f"INT8 macro-F1: **{stats['macro avg']['f1-score']:.3f}**. Float/INT8 karar uyumu: %{100*report['float_int8_argmax_agreement']:.1f}.",'',
'| Sınıf | Örnek | Precision | Recall | F1 |','|---|---:|---:|---:|---:|']
for label,name in zip(classes,names):
    row=stats[label]
    lines.append(f"| {name} | {int(row['support'])} | {row['precision']:.3f} | {row['recall']:.3f} | {row['f1-score']:.3f} |")
lines += ['',f"Başlangıç 0,80 eşiğinde {selected['accepted_count']}/{selected['total_count']} görüntü kabul ediliyor "
          f"(kapsama %{100*selected['coverage']:.1f}). "
          +(f"Kabul edilenlerde doğruluk %{100*selected['accepted_accuracy']:.1f}." if selected['accepted_accuracy'] is not None else ''),
          'Skor doğruluk olasılığı olarak kalibre edilmedi; 0,80 eşiği mekanik hareket için güvenlik garantisi değildir.','',
          f"Bu bilgisayarda INT8 model çağrısı ortancası {report['cpu_int8_ms']['median']:.2f} ms; "
          f"p95 {report['cpu_int8_ms']['p95']:.2f} ms. ESP32 süresi değildir; fotoğraf okuma ve yeniden boyutlandırma hariçtir.",'',
          '## Nasıl denersin?','',
          '```powershell','python -m ml.photo_server','```','',
          'http://127.0.0.1:8766 adresinde kendi JPG/PNG fotoğrafını seç. Fotoğraf yerel işlenir ve sunucu tarafından kaydedilmez.','',
          'Komut satırında:','```powershell','python -m ml.predict "C:\\fotograflar\\atik.jpg"','```','',
          '## Kameraya aktarım','',
          '`btu_int8.tflite`: tam INT8 model. `btu_model.h`: C++ byte dizisi. `metadata.json`: '
          'girdi/çıktı ölçeği, zero point, sınıflar ve gereken işlemler.','',
          'Tüm görüntü RGB olarak 96×96 boyutuna bilinear yöntemle ölçeklenir; kırpılmaz. '
          'Önce `pixel/127.5 - 1`, sonra `round(normalized/input_scale + input_zero_point)` ile INT8 giriş hazırlanır. '
          'Çıktı `(int8_output-output_zero_point)*output_scale` olarak açılır. '
          'Kamerada RGB/BGR sırası ve yeniden boyutlandırma uygulaması altın test görüntüsüyle karşılaştırılacak.','',
          'Gereken TFLite işlemleri: '+', '.join(metadata['operator_names'])+'.',
          'Tensor arena boyutu, kamera + model toplam RAM ihtiyacı ve TFLite Micro işlem/sürüm uyumluluğu cihazda ölçülecek. '
          'Model dosyasının küçük olması tek başına karta uyduğu anlamına gelmez.','',
          '## Sınırlar ve sonraki adım','',
          '- Beyaz fondaki tek nesnelerle çalışıldı; karanlık, karmaşık fon, el ve birden fazla nesne henüz doğrulanmadı.',
          '- Diğer sınıfı yalnız 137 görüntü; bu sınıf bütün tanınmayan nesneleri kapsamaz.',
          '- Kamera geldiğinde her sınıf için farklı nesnelerden kendi fotoğraflarımız toplanacak; '
          'nesne bazında ayrılmış eğitim ve bağımsız test yapılacak.',
          '- ESP32-CAM üzerinde bellek, süre ve ardışık çevrim kararlılığı doğrulanmadan motorla otomatik kullanım yapılmayacak.','',
          '## Yeniden üretim','',
          '```powershell','python ml/prepare_data.py',
          'python ml/train.py --architecture v1 --output ml/artifacts --fine-epochs 12',
          'python ml/make_report.py','```','',
          'Eğitim ortamı `ml/requirements-training.txt` içinde. Seed 42. CPU işlemleri platformlar arasında bit düzeyinde aynı sonuç vermeyebilir. '
          'Veri SHA256 değerleri ve sabit manifest mevcut. Başlangıç ağırlıkları Keras MobileNet/ImageNet dağıtımından alınmıştır.',
          'Kaynaklar: [TensorFlow MobileNet](https://www.tensorflow.org/api_docs/python/tf/keras/applications/MobileNet), '
          '[Google tam sayı nicemleme rehberi](https://developers.google.com/edge/litert/conversion/tensorflow/quantization/post_training_integer_quant).','']
(OUT/'MODEL_KARTI.md').write_text('\n'.join(lines),encoding='utf-8')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,axis=plt.subplots(figsize=(7,6))
matrix=np.array(scores['confusion_matrix'])
axis.imshow(matrix,cmap='Blues')
axis.set_xticks(range(5),names); axis.set_yticks(range(5),names)
axis.set_xlabel('Tahmin');axis.set_ylabel('Gerçek sınıf');axis.set_title('BTU INT8 · Açık veri değerlendirmesi (374 fotoğraf)')
for i in range(5):
    for j in range(5):
        axis.text(j,i,str(matrix[i,j]),ha='center',va='center',color='white' if matrix[i,j]>matrix.max()/2 else '#142d42')
fig.tight_layout();fig.savefig(OUT/'confusion_matrix.png',dpi=160);plt.close(fig)
with (ROOT/'ml'/'manifest.csv').open(encoding='utf-8') as file:
    rows=[r for r in csv.DictReader(file) if r['split']=='test']
predictions=np.load(OUT/'test_predictions.npz')['int8_scores']
fig,axes=plt.subplots(1,5,figsize=(15,4))
for k,(label,axis) in enumerate(zip(classes,axes)):
    index=next(i for i,r in enumerate(rows) if r['category']==label)
    with Image.open(ROOT/rows[index]['image_path']) as image:
        axis.imshow(image)
    prediction=int(predictions[index].argmax())
    axis.set_title(f'Gerçek: {names[k]}\nTahmin: {names[prediction]}\nSkor: {predictions[index,prediction]:.3f}',fontsize=11)
    axis.axis('off')
fig.suptitle('Her sınıfın ilk değerlendirme örneği · Başarı örneklerine göre seçilmedi')
fig.tight_layout();fig.savefig(OUT/'sample_predictions.png',dpi=140);plt.close(fig)
print('Model card and evaluation plots written')
