"""Document and promote the audited retrain only when frozen validation improves."""
import argparse,hashlib,json,shutil
from datetime import date
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--artifacts',default='ml/artifacts_retrained_v5')
    parser.add_argument('--backup',default='ml/artifacts_before_retraining_v5')
    parser.add_argument('--report',default='docs/YENIDEN_EGITIM_2026_12_02.md')
    parser.add_argument('--title-date',default=None)
    args=parser.parse_args()
    candidate=(ROOT/args.artifacts).resolve()
    active=(ROOT/'ml/artifacts').resolve()
    backup=(ROOT/args.backup).resolve()
    report_path=(ROOT/args.report).resolve()
    if not all(p.is_relative_to(ROOT.resolve()) for p in (candidate,active,backup,report_path)):
        raise ValueError('Artifact paths must stay inside workspace')
    comparison=json.loads((candidate/'comparison.json').read_text(encoding='utf-8'))
    evaluation=json.loads((candidate/'evaluation.json').read_text(encoding='utf-8'))
    audit=json.loads((ROOT/'ml/retraining_audit.json').read_text(encoding='utf-8-sig'))
    eligible=comparison['promotion']['eligible']
    for name in ('LICENSE_TrashNet.txt','DATA_ATTRIBUTIONS.txt'):
        source=active/name
        if source.exists():shutil.copy2(source,candidate/name)
    sc=evaluation['split_counts']
    cfg=evaluation['training_config']
    alpha=evaluation['model'].get('alpha') or cfg.get('alpha') or (.25 if evaluation['model']['architecture']=='v1' else .35)
    title_date=args.title_date or date.today().isoformat()
    lines=[f'# BTU yeniden eğitim — {title_date}','',
        f"Model: `{evaluation['model']['model_version']}`.", '',
        f"{sc['train']:,} eğitim, {sc['validation']:,} doğrulama ve {sc['test']:,} test görüntüsü. Ayrılmış doğrulama/test görüntüleri korunmuştur. Eğitim ve test arasında birebir aynı decoded RGB görüntü bulunmadı; {audit.get('removed_training_duplicates_or_conflicts',0)} eğitim tekrarı çıkarıldı.", '',
        '76 eğitim örneğinin etiketleri görsel olarak incelendi. İki belirsiz/uygunsuz diğer örneği karantinaya alındı. Tüm etiketler elle doğrulanmış değildir. Kaynakların görsel ve sahne grupları korundu; bu fiziksel nesne bağımsızlığını garanti etmez.', '',
        f"Mimari: {evaluation['model']['architecture']}; alpha: {alpha}; giriş: {evaluation['model']['input_shape'][1]}×{evaluation['model']['input_shape'][2]} RGB; başlık gizli katmanı: {cfg.get('head_units',0)} ReLU6 birim; etiket yumuşatma: {cfg.get('label_smoothing',0)}; CosineDecay öğrenme takvimi. Sınıf ağırlıkları (üs={cfg.get('weight_power',1.0)}), yatay çevirme, dönüş/ölçek değişimi, kontrast/aydınlık, RGB kazanç ve yatay renk geçişleri yalnız eğitimde uygulandı. Son {cfg['fine_layers']} katmana kadar ince ayar; BatchNorm sabit. En iyi sürüm doğrulama kaybıyla seçildi.", '',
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
    lines+=['',f"0,80 eşikte kapsam {t['coverage']:.2%}; kabul edilenlerde doğruluk {t['accepted_accuracy']:.2%}. Float32–INT8 argmax uyumu: {evaluation['float_int8_argmax_agreement']:.2%}. Model skoru garantili olasılık değildir; eşik hâlâ geçicidir.",'',
        '| Kamera tanı denemesi | Eski sınıf / skor | Yeni sınıf / skor |','|---|---|---|']
    for image,b in comparison['camera_diagnostics']['retrained'].items():
        a=comparison['camera_diagnostics']['current'][image]
        lines.append(f"| {image} | {a['category']} / {a['score']:.2%} | {b['category']} / {b['score']:.2%} |")
    lines+=['','Kamera görüntüleri aynı şişenin daha önce görülen dört karesidir. Eğitime katılmadı; bağımsız kamera doğruluğu ölçümü değildir. Gerçek hazne içi kamera/LED doğrulaması ayrıca yapılacaktır.', '',
        '## Kullanım kararı','',
        'Yeni model PC fotoğraf ve kamera çıkarımına alındı; önceki v4 modeli ayrı yedek klasöründe korunuyor.' if eligible else 'Yeni model doğrulama ölçütünü karşılamadığı için etkin model değiştirilmedi.', '',
        f"INT8 boyutu: {evaluation['model']['model_bytes']:,} bayt ({evaluation['model']['parameter_count']:,} parametre). Operatörler: {', '.join(evaluation['model']['operator_names'])}.", '',
        'Bu model PC üzerinde yüksek doğruluklu INT8 TFLite çıkarımı içindir (~3.7 MB); ESP32-CAM kartı USB üzerinden görüntü aktarır ve sınıflandırma bilgisayarda çalışır. Cihaz içi TinyML doğrulaması yapılmamıştır.', '',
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
                partial=(ROOT/'ml/artifacts_failed_retraining_v5').resolve()
                if not partial.is_relative_to(ROOT.resolve()) or partial.exists():raise
                active.rename(partial)
            backup.rename(active)
            raise
    report_path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('PROMOTED',eligible,flush=True)

if __name__=='__main__':main()
