"""Write the experiment card; promote only against the frozen validation criterion."""
import json, shutil, hashlib
from pathlib import Path
from .train import ROOT, LABELS

def main():
    folder=ROOT/'ml/artifacts_expanded_v1'
    comparison=json.loads((folder/'comparison.json').read_text())
    evaluation=json.loads((folder/'evaluation.json').read_text())
    metadata=evaluation['model']
    license_file=ROOT/'ml/artifacts_v1/LICENSE_TrashNet.txt'
    if not license_file.exists(): license_file=ROOT/'ml/artifacts_before_expanded/LICENSE_TrashNet.txt'
    if license_file.exists(): shutil.copy2(license_file,folder/license_file.name)
    attributions=[]
    for source in ('realwaste','warp','garbage_dataset'):
        file=ROOT/'data/external'/source/'ATTRIBUTION.txt'
        if file.exists(): attributions.append(source+'\n'+file.read_text(encoding='utf-8'))
    (folder/'DATA_ATTRIBUTIONS.txt').write_text('\n\n'.join(attributions),encoding='utf-8')
    accepted=comparison['promotion']['eligible']
    lines=['# BTU genişletilmiş veri deneyi', '',
           f"Model: `{metadata['model_version']}`. Tarih: 5 Ekim 2026.", '',
           '8.157 eğitim, 3.089 doğrulama ve 3.104 test görüntüsü. Yeni veri grupları kaynak/sınıf katmanlarıyla ayrıldı. Eski TrashNet bölümleri korunmuştur.', '',
           'Eğitimde her yeni kaynak/sınıf için en çok 500 görüntü ve ters sınıf sıklığı ağırlıkları kullanıldı. Pil, kıyafet, ayakkabı ve hakları kısıtlı kaynak eğitim dışında tutuldu.', '',
           '| Aynı değerlendirme grubu | Eski INT8 doğruluk | Yeni INT8 doğruluk | Yeni makro F1 |',
           '|---|---:|---:|---:|']
    for key,new in comparison['expanded'].items():
        old=comparison['previous'][key]
        lines.append(f"| {key} | {old['accuracy']:.2%} | {new['accuracy']:.2%} | {new['classification_report']['macro avg']['f1-score']:.3f} |")
    test=comparison['expanded']['test:all']
    selective=test['threshold_0_8']
    lines+=['',f"Model boyutu: {metadata['model_bytes']:,} bayt. Test float doğruluğu: {evaluation['test_float']['accuracy']:.2%}; INT8: {test['accuracy']:.2%}.", '',
            f"0,80 skor eşiğinde test kapsamı {selective['coverage']:.2%}; kabul edilen alt kümede doğruluk {selective['accepted_accuracy']:.2%}. Bu değer tüm testin doğruluğu veya garantili olasılık değildir.", '',
            '| Sınıf | Test INT8 precision | Recall | F1 |', '|---|---:|---:|---:|']
    for label in LABELS:
        r=test['classification_report'][label]
        lines.append(f"| {label} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1-score']:.3f} |")
    lines+=['', '## Kullanım kararı', '',
            'Yeni model doğrulama INT8 doğruluğu ve makro F1 ölçütlerinin ikisinde de eski modeli karşıladığı için fotoğraf demosuna alındı.' if accepted else 'Yeni model doğrulama ölçütlerini karşılamadı; fotoğraf demosunda eski model korundu.', '',
            'Test sonuçları sürüm seçimi için kullanılmadı. Eski TrashNet testi önceki geliştirmelerde görüldü; kaynak bazında yeni testler ayrıca raporlanmıştır.', '',
            '## Sınırlar', '',
            '42 görüntünün örnek etiket incelemesi yapıldı; tüm veriler elle doğrulanmadı. Diğer sınıfı karışık atık ve organik görüntüler içerir; bilinmeyen nesne algılayıcısı değildir. Görsel benzerlik grupları fiziksel nesne bağımsızlığını garanti etmez.', '',
            'ESP32-CAM bellek, hız, operatör uyumluluğu ve gerçek hazne görüntüleri henüz doğrulanmadı. Fotoğraf analizi ve kapı hareketleri bilgisayarda simülasyondur.', '',
            'Kaynak lisansları ve atıflar `data/external/*/ATTRIBUTION.txt`, `ml/external_sources.json` ve `docs/EK_VERI_KAYNAKLARI.md` içinde kayıtlıdır. RealWaste CC BY 4.0; diğer kaynakların yayıncı beyanları veri raporundadır.']
    (folder/'MODEL_KARTI.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    checksums={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.iterdir() if p.is_file() and p.suffix in ('.tflite','.keras','.h')}
    (folder/'checksums.json').write_text(json.dumps(checksums,indent=2),encoding='utf-8')
    if accepted:
        active=ROOT/'ml/artifacts'
        backup=ROOT/'ml/artifacts_before_expanded'
        if not active.resolve().is_relative_to(ROOT.resolve()):
            raise ValueError('Active artifact path must remain in workspace')
        if not backup.exists(): shutil.copytree(active,backup)
        # Replace complete folder contents to avoid stale model cards or prediction fixtures.
        for p in active.iterdir():
            if not p.resolve().is_relative_to(active.resolve()):
                raise ValueError('Artifact entry resolves outside active folder')
            if p.is_dir(): shutil.rmtree(p)
            else: p.unlink()
        for p in folder.iterdir():
            if p.is_dir(): shutil.copytree(p,active/p.name)
            else: shutil.copy2(p,active/p.name)
    print('PROMOTED',accepted)

if __name__=='__main__': main()
