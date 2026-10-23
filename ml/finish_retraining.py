"""Document and promote the audited retrain only when frozen validation improves."""
import argparse,hashlib,json,shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--artifacts',default='ml/artifacts_retrained_v3')
    args=parser.parse_args()
    candidate=(ROOT/args.artifacts).resolve()
    active=(ROOT/'ml/artifacts').resolve()
    backup=(ROOT/'ml/artifacts_before_retraining_v3').resolve()
    if not all(p.is_relative_to(ROOT.resolve()) for p in (candidate,active,backup)):
        raise ValueError('Artifact paths must stay inside workspace')
    comparison=json.loads((candidate/'comparison.json').read_text(encoding='utf-8'))
    evaluation=json.loads((candidate/'evaluation.json').read_text(encoding='utf-8'))
    audit=json.loads((ROOT/'ml/retraining_audit.json').read_text(encoding='utf-8-sig'))
    eligible=comparison['promotion']['eligible']
    for name in ('LICENSE_TrashNet.txt','DATA_ATTRIBUTIONS.txt'):
        source=active/name
        if source.exists():shutil.copy2(source,candidate/name)
    lines=['# BTU yeniden eğitim — 10 Ekim 2026','',
        f"Model: `{evaluation['model']['model_version']}`.", '',
        '11.477 eğitim, 3.089 doğrulama ve 3.104 test görüntüsü. Ayrılmış doğrulama/test görüntüleri korunmuştur. Eğitim ve test arasında birebir aynı decoded RGB görüntü bulunmadı; altı eğitim tekrarı çıkarıldı.', '',
        '76 eğitim örneğinin etiketleri görsel olarak incelendi. İki belirsiz/uygunsuz diğer örneği karantinaya alındı. Tüm etiketler elle doğrulanmış değildir. Kaynakların görsel ve sahne grupları korundu; bu fiziksel nesne bağımsızlığını garanti etmez.', '',
        f"Mimari: {evaluation['model']['architecture']}; alpha: {evaluation['training_config'].get('alpha') or (.25 if evaluation['model']['architecture']=='v1' else .35)}; giriş: {evaluation['model']['input_shape'][1]}×{evaluation['model']['input_shape'][2]} RGB. Sınıf ağırlıkları, yatay çevirme, dönüş/ölçek değişimi, aydınlık, RGB kazanç ve hafif yatay renk değişimleri yalnız eğitimde uygulandı. Son {evaluation['training_config']['fine_layers']} katmana kadar ince ayar; BatchNorm sabit. En iyi sürüm doğrulama kaybıyla seçildi.", '',
        '| Değerlendirme | Eski INT8 doğruluk | Yeni INT8 doğruluk | Eski makro F1 | Yeni makro F1 |',
        '|---|---:|---:|---:|---:|']
    for split in ('validation','test'):
        a=comparison['current'][split+':all'];b=comparison['retrained'][split+':all']
        lines.append(f"| {split} | {a['accuracy']:.2%} | {b['accuracy']:.2%} | {a['classification_report']['macro avg']['f1-score']:.3f} | {b['classification_report']['macro avg']['f1-score']:.3f} |")
    lines+=['','| Sınıf | Yeni test precision | Recall | F1 |','|---|---:|---:|---:|']
    for label in evaluation['model']['labels']:
        r=comparison['retrained']['test:all']['classification_report'][label]
        lines.append(f"| {label} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1-score']:.3f} |")
    t=comparison['retrained']['test:all']['threshold_0_8']
    lines+=['',f"0,80 eşikte kapsam {t['coverage']:.2%}; kabul edilenlerde doğruluk {t['accepted_accuracy']:.2%}. Model skoru garantili olasılık değildir; eşik hâlâ geçicidir.",'',
        '| Kamera tanı denemesi | Eski sınıf / skor | Yeni sınıf / skor |','|---|---|---|']
    for image,b in comparison['camera_diagnostics']['retrained'].items():
        a=comparison['camera_diagnostics']['current'][image]
        lines.append(f"| {image} | {a['category']} / {a['score']:.2%} | {b['category']} / {b['score']:.2%} |")
    lines+=['','Kamera görüntüleri aynı şişenin daha önce görülen dört karesidir. Eğitime katılmadı; bağımsız kamera doğruluğu ölçümü değildir. Renk sorunu sürmektedir.', '',
        '## Kullanım kararı','',
        'Yeni model PC fotoğraf demosuna alındı; eski model ayrı klasörde korunuyor.' if eligible else 'Yeni model doğrulama ölçütünü karşılamadığı için etkin model değiştirilmedi.', '',
        f"INT8 boyutu: {evaluation['model']['model_bytes']:,} bayt. Operatörler: {', '.join(evaluation['model']['operator_names'])}.", '',
        'Kamera kartına model yüklenmedi. Mevcut kart USB görüntü yazılımıyla çalışır. Yeni model için firmware giriş boyutu, operatörleri, arena belleği ve hız fiziksel cihazda doğrulanmalıdır. Firmware içindeki önceki model dosyaları ve derleme raporu bu yeni modelin doğrulandığı anlamına gelmez.', '',
        'Etiket ve veri audit kaydı: ml/retraining_audit.json. Kaynak lisansları DATA_ATTRIBUTIONS.txt ve LICENSE_TrashNet.txt içinde. Test sonuçları model seçimi ölçütü değildir; seçim doğrulama INT8 doğruluk, makro F1 ve plastik F1 üzerinden yapıldı.']
    (candidate/'MODEL_KARTI.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (candidate/'retraining_audit.json').write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding='utf-8')
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in candidate.iterdir() if p.is_file() and p.suffix in ('.tflite','.keras','.h')}
    (candidate/'checksums.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
    if eligible:
        if backup.exists():raise ValueError('Backup already exists; do not replace it')
        active.rename(backup)
        try:
            shutil.copytree(candidate,active)
        except Exception:
            if active.exists():
                partial=(ROOT/'ml/artifacts_failed_retraining_20261010').resolve()
                if not partial.is_relative_to(ROOT.resolve()) or partial.exists():raise
                active.rename(partial)
            backup.rename(active)
            raise
    (ROOT/'docs/YENIDEN_EGITIM_2026_10_10.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('PROMOTED',eligible,flush=True)

if __name__=='__main__':main()
