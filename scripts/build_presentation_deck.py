"""Build a concise 9-slide 16:9 presentation deck (.html) and Q&A cheat-sheet (.md)."""
from __future__ import annotations

import argparse
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "output" / "raporlar"


def build_deck_html(meta: dict[str, str]) -> str:
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Akıllı Geri Dönüşüm ve Otomatik Atık Ayırma — Sunum</title>
<style>
  @page {{
    size: 338.67mm 190.5mm; /* 16:9 widescreen */
    margin: 0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: #0f172a;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    color: #0f172a;
  }}
  .toolbar {{
    position: fixed;
    top: 12px;
    right: 16px;
    z-index: 100;
    display: flex;
    gap: 8px;
    background: rgba(15, 23, 42, 0.88);
    padding: 8px 12px;
    border-radius: 999px;
    border: 1px solid #334155;
    color: #f8fafc;
    font-size: 13px;
    align-items: center;
  }}
  .toolbar button {{
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 999px;
    padding: 5px 12px;
    cursor: pointer;
    font-weight: 600;
  }}
  .toolbar button:hover {{ background: #334155; }}
  .deck {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 24px;
    padding: 24px 0 40px 0;
  }}
  .slide {{
    width: 1280px;
    height: 720px;
    background: #ffffff;
    border-radius: 10px;
    box-shadow: 0 20px 50px rgba(0, 0, 0, 0.45);
    padding: 52px 68px 46px 68px;
    position: relative;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }}
  .slide.cover {{
    background: linear-gradient(135deg, #06281f 0%, #0b3b2c 52%, #0f172a 100%);
    color: #f8fafc;
    justify-content: center;
    padding: 64px 82px;
  }}
  .cover-tag {{
    display: inline-block;
    background: rgba(34, 197, 94, 0.16);
    border: 1px solid rgba(74, 222, 128, 0.45);
    color: #86efac;
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.4px;
    margin-bottom: 20px;
    width: fit-content;
  }}
  .cover h1 {{
    font-size: 48px;
    line-height: 1.15;
    margin: 0 0 18px 0;
    font-weight: 800;
  }}
  .cover .sub {{
    font-size: 21px;
    color: #cbd5e1;
    margin-bottom: 42px;
    line-height: 1.45;
  }}
  .cover-meta {{
    border-top: 1px solid rgba(148, 163, 184, 0.35);
    padding-top: 18px;
    font-size: 17px;
    color: #e2e8f0;
    line-height: 1.65;
  }}
  h2 {{
    font-size: 33px;
    margin: 0 0 8px 0;
    color: #06281f;
    font-weight: 800;
  }}
  .lead {{
    font-size: 18px;
    color: #166534;
    font-weight: 700;
    margin: 0 0 18px 0;
  }}
  .slide-num {{
    position: absolute;
    right: 36px;
    bottom: 24px;
    font-size: 15px;
    font-weight: 700;
    color: #64748b;
  }}
  .slide.cover .slide-num {{ color: #94a3b8; }}
  .footer-note {{
    font-size: 14px;
    color: #64748b;
    border-top: 1px solid #e2e8f0;
    padding-top: 10px;
    margin-top: 14px;
  }}
  .big-stats {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 28px;
    margin: 22px 0;
  }}
  .stat-box {{
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 6px solid #15803d;
    border-radius: 10px;
    padding: 22px 24px;
  }}
  .stat-num {{
    font-size: 48px;
    font-weight: 800;
    color: #15803d;
    line-height: 1.05;
  }}
  .stat-lbl {{
    font-size: 18px;
    color: #334155;
    font-weight: 600;
    margin-top: 8px;
  }}
  .stat-sub {{
    font-size: 14px;
    color: #64748b;
    margin-top: 4px;
  }}
  ul.clean {{
    list-style: none;
    padding: 0;
    margin: 8px 0;
    display: flex;
    flex-direction: column;
    gap: 11px;
  }}
  ul.clean li {{
    font-size: 19px;
    line-height: 1.4;
    padding-left: 24px;
    position: relative;
    color: #1e293b;
  }}
  ul.clean li::before {{
    content: "▸";
    position: absolute;
    left: 0;
    color: #15803d;
    font-weight: 800;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0;
    font-size: 16.5px;
  }}
  th, td {{
    border: 1px solid #cbd5e1;
    padding: 10px 14px;
    text-align: left;
    vertical-align: middle;
  }}
  th {{
    background: #06281f;
    color: #ffffff;
    font-weight: 700;
  }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 22px;
    margin-top: 8px;
  }}
  .card {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 18px 20px;
  }}
  .card h3 {{
    margin: 0 0 8px 0;
    font-size: 18.5px;
    color: #06281f;
  }}
  .card p {{
    margin: 0;
    font-size: 16px;
    line-height: 1.45;
    color: #334155;
  }}
  .flow {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 10px;
    margin: 18px 0;
  }}
  .flow-step {{
    background: #f0fdf4;
    border: 1px solid #86efac;
    border-radius: 10px;
    padding: 14px 10px;
    text-align: center;
  }}
  .flow-step b {{
    display: block;
    font-size: 15px;
    color: #166534;
    margin-bottom: 6px;
  }}
  .flow-step span {{
    font-size: 14px;
    color: #1e293b;
    line-height: 1.3;
    display: block;
  }}
  .pill-row {{
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
    margin-top: 10px;
  }}
  .pill {{
    background: #e2e8f0;
    color: #0f172a;
    padding: 6px 12px;
    border-radius: 999px;
    font-size: 14.5px;
    font-weight: 700;
  }}
  @media print {{
    body {{ background: #ffffff; }}
    .toolbar {{ display: none !important; }}
    .deck {{ padding: 0; gap: 0; }}
    .slide {{
      box-shadow: none;
      border-radius: 0;
      page-break-after: always;
      break-after: page;
    }}
    .slide:last-child {{
      page-break-after: auto;
      break-after: auto;
    }}
  }}
</style>
</head>
<body>
<div class="toolbar">
  <button onclick="go(-1)">◀ Önceki</button>
  <span id="counter">1 / 9</span>
  <button onclick="go(1)">Sonraki ▶</button>
  <button onclick="window.print()">🖨️ PDF Kaydet</button>
</div>

<div class="deck">

  <!-- SLAYT 1: KAPAK -->
  <section class="slide cover">
    <div class="cover-tag">{escape(meta['university'])} · {escape(meta['department'])}</div>
    <h1>Akıllı Geri Dönüşüm ve<br>Otomatik Atık Ayırma Sistemi</h1>
    <div class="sub">ESP32-CAM + MobileNetV1 (TFLite) + 6× HC-SR04 + Çift Servo + MSSQL ile<br>Kablosuz Otonom Ayrıştırma ve Çoklu Platform İzleme</div>
    <div class="cover-meta">
      <div><b>Ders:</b> {escape(meta['course'])}</div>
      <div><b>Hazırlayan:</b> {escape(meta['student_name'])} ({escape(meta['student_id'])})</div>
      <div><b>Danışman:</b> {escape(meta['advisor'])} &nbsp;·&nbsp; <b>Tarih:</b> {escape(meta['date'])}</div>
    </div>
    <div class="slide-num">01</div>
  </section>

  <!-- SLAYT 2: AMAÇ, SKA VE ÇALIŞMA AKIŞI -->
  <section class="slide">
    <div>
      <h2>Amaç, SKA Katkısı ve Sistem Akışı</h2>
      <p class="lead">Atığı el değmeden tanıma, dolu kutuyu koruma ve veriyi MSSQL'de kalıcı tutma</p>
      <div class="flow">
        <div class="flow-step"><b>1. Algılama</b><span>6. Sensör (P13/P34)<br>≤ 35 cm tetik</span></div>
        <div class="flow-step"><b>2. Çekim</b><span>ESP32-CAM<br>Wi-Fi + Flaş JPEG</span></div>
        <div class="flow-step"><b>3. Yapay Zekâ</b><span>MobileNetV1 v5<br>5 Sınıf (~4 ms)</span></div>
        <div class="flow-step"><b>4. Doluluk</b><span>5× HC-SR04<br>≤ 4 cm ise engelle</span></div>
        <div class="flow-step"><b>5. Mekanik</b><span>SG90 (20..145°)<br>+ MG995 (60→110°)</span></div>
        <div class="flow-step"><b>6. Kayıt</b><span>8870 FastAPI<br>→ MSSQL Tabloları</span></div>
      </div>
      <ul class="clean" style="margin-top:16px;">
        <li><b>BM SKA 12 (Sorumlu Üretim ve Tüketim):</b> Atıkları kaynağında Kağıt, Plastik, Cam, Metal ve Diğer olarak 5 sınıfa ayırır.</li>
        <li><b>BM SKA 11 (Sürdürülebilir Şehirler):</b> 5 kutudaki ultrasonik sensörlerle taşmayı önler, toplama planlaması sağlar.</li>
        <li><b>BM SKA 9 &amp; 13:</b> IoT + Yapay Zekâ altyapısı ile geri dönüşüm verimini artırır.</li>
      </ul>
    </div>
    <div class="footer-note">Otomatik ayırma akışı canlı olarak 8899 panelinden, veritabanı istatistikleri 8870 panelinden izlenir.</div>
    <div class="slide-num">02</div>
  </section>

  <!-- SLAYT 3: HANGİ DİL VE ARACI NEREDE KULLANDIK? -->
  <section class="slide">
    <div>
      <h2>Hangi Dil ve Aracı Nerede Kullandık?</h2>
      <p class="lead">Çoklu platform (Masaüstü Web + Mobil Web + Flutter) ve modüler katmanlar</p>
      <table>
        <thead>
          <tr><th>Katman</th><th>Dil / Araç / Kütüphane</th><th>Sistemdeki Görevi</th></tr>
        </thead>
        <tbody>
          <tr><td><b>Gömülü Yazılım</b></td><td>C++ (Arduino / PlatformIO)</td><td>ESP32-CAM (Wi-Fi + Flaş) ve Kontrol ESP32 (6× HC-SR04, SG90/MG995 PWM)</td></tr>
          <tr><td><b>Yapay Zekâ</b></td><td>Python 3.12, TensorFlow / TFLite INT8</td><td>MobileNetV1 v5 (192×192) çıkarımı, ön işleme ve olasılık skoru</td></tr>
          <tr><td><b>Arka Uç (API)</b></td><td>Python, FastAPI, Uvicorn, pyodbc</td><td>8870 REST API (/events, /telemetry, /status, /summary) ve 8899 orkestratör</td></tr>
          <tr><td><b>Veri Tabanı</b></td><td>Microsoft SQL Server (SQLEXPRESS)</td><td>dbo.BtuApiEvents, dbo.BtuApiTelemetry ve Türkçe sunum görünümleri</td></tr>
          <tr><td><b>Çoklu Platform UI</b></td><td>HTML5 / CSS3 / JS + Flutter (Dart)</td><td>PC &amp; Telefon tarayıcı (8899/8870 LAN) + mobile/ Flutter izleme uygulaması</td></tr>
        </tbody>
      </table>
    </div>
    <div class="footer-note">Kritik nokta: Model ESP32 içinde değil bilgisayarda çalışır; ESP32-CAM yalnızca görüntüyü Wi-Fi ile gönderir.</div>
    <div class="slide-num">03</div>
  </section>

  <!-- SLAYT 4: YAZILIM YAŞAM DÖNGÜSÜ (SDLC) -->
  <section class="slide">
    <div>
      <h2>Yazılım Yaşam Döngüsü (SDLC)</h2>
      <p class="lead">Analizden dağıtıma kadar her aşama belgelenmiş ve doğrulanmıştır</p>
      <table>
        <thead>
          <tr><th>SDLC Aşaması</th><th>Yapılan İşler</th><th>Somut Çıktı / Kanıt</th></tr>
        </thead>
        <tbody>
          <tr><td><b>1. Analiz &amp; Planlama</b></td><td>Sınıf tanımları, doluluk eşiği (%80 / ≤4 cm) ve veri sözleşmesi</td><td>docs/VERI_SOZLESMESI.md, TEST_PLANI.md</td></tr>
          <tr><td><b>2. Tasarım</b></td><td>4 katmanlı mimari, pin haritası, 1k/2k bölücü ve MSSQL şeması</td><td>docs/MIMARI_VE_DONANIM.md, database/schema.sql</td></tr>
          <tr><td><b>3. Geliştirme</b></td><td>Sürüm kontrollü C++, Python, JS, SQL ve Flutter geliştirme</td><td>Git &amp; GitHub (bereketis72/btu-projesi)</td></tr>
          <tr><td><b>4. Test &amp; Doğrulama</b></td><td>Birim testleri, gerçek sensör/servo kalibrasyonu ve kablosuz akış</td><td>42/42 Python birim testi + 106 MSSQL olayı</td></tr>
          <tr><td><b>5. Dağıtım &amp; Bakım</b></td><td>Tek tıkla kablosuz keşif ve tüm servisleri başlatma</td><td>SUNUM_BASLAT_KABLOSUZ.cmd, PROJE_GUNLUGU.md</td></tr>
        </tbody>
      </table>
    </div>
    <div class="footer-note">Her donanım/yazılım adımı tarihli test raporlarıyla kayıt altına alınmıştır.</div>
    <div class="slide-num">04</div>
  </section>

  <!-- SLAYT 5: EĞİTİM VERİSİNİN KAYNAĞI VE HAZIRLANMASI -->
  <section class="slide">
    <div>
      <h2>Eğitim Verisinin Kaynağı ve Hazırlanması</h2>
      <p class="lead">TrashNet, RealWaste, Garbage Dataset ve WaRP-C</p>
      <div class="big-stats">
        <div class="stat-box">
          <div class="stat-num">12.955</div>
          <div class="stat-lbl">Eğitim Görüntüsü</div>
          <div class="stat-sub">Veri artırma yalnız bu kümede</div>
        </div>
        <div class="stat-box">
          <div class="stat-num">3.089</div>
          <div class="stat-lbl">Doğrulama Görüntüsü</div>
          <div class="stat-sub">Model seçimi ve erken durdurma</div>
        </div>
        <div class="stat-box">
          <div class="stat-num">3.104</div>
          <div class="stat-lbl">Test Görüntüsü</div>
          <div class="stat-sub">Tamamen ayrılmış değerlendirme</div>
        </div>
      </div>
      <ul class="clean">
        <li><b>Ortak 5 Sınıf Eşlemesi:</b> Farklı veri setlerindeki etiketler <i>Kağıt, Plastik, Cam, Metal, Diğer</i> altında birleştirildi.</li>
        <li><b>Veri Sızıntısı Kontrolü:</b> Eğitim ve test arasında birebir aynı görüntü bulunmadı (6 tekrar çıkarıldı); sahne grupları korundu.</li>
        <li><b>Veri Artırma (Augmentation):</b> Yatay çevirme, dönüş/ölçek, kontrast/aydınlık ve RGB kazanç yalnız eğitim setine uygulandı.</li>
      </ul>
    </div>
    <div class="footer-note">Kayıt ve lisans takibi: docs/EK_VERI_KAYNAKLARI.md ve ml/retraining_audit.json.</div>
    <div class="slide-num">05</div>
  </section>

  <!-- SLAYT 6: MODEL NASIL EĞİTİLDİ? -->
  <section class="slide">
    <div>
      <h2>Model Nasıl Eğitildi? (MobileNetV1 v5)</h2>
      <p class="lead">Transfer öğrenme, ince ayar (fine-tuning) ve INT8 kuantizasyon</p>
      <div class="grid-2">
        <div class="card">
          <h3>Mimari ve Eğitim Parametreleri</h3>
          <ul class="clean" style="gap:8px; margin-top:8px;">
            <li style="font-size:17px;"><b>Omurga:</b> MobileNetV1 (alpha=1.0), giriş: 192×192×3 RGB</li>
            <li style="font-size:17px;"><b>Başlık:</b> 256 birimli ReLU6 gizli katman + 5 çıkış (Softmax)</li>
            <li style="font-size:17px;"><b>İnce Ayar:</b> Son 65 katmana kadar fine-tune (BatchNorm sabit)</li>
            <li style="font-size:17px;"><b>Düzenlileştirme:</b> Label smoothing 0,05, sınıf ağırlığı (üs 0,35), CosineDecay</li>
          </ul>
        </div>
        <div class="card">
          <h3>Dağıtım ve Çalışma Biçimi</h3>
          <ul class="clean" style="gap:8px; margin-top:8px;">
            <li style="font-size:17px;"><b>Format:</b> TFLite INT8 (btu-mixed-mnv1-192-retrained-v5)</li>
            <li style="font-size:17px;"><b>Boyut:</b> 3.781.600 bayt (~3,78 MB · 3,49M parametre)</li>
            <li style="font-size:17px;"><b>Tutarlılık:</b> Float32–INT8 argmax uyumu %95,68</li>
            <li style="font-size:17px;"><b>Çıkarım Yeri:</b> Bilgisayarda (~1,4–4,1 ms / kare)</li>
          </ul>
        </div>
      </div>
    </div>
    <div class="footer-note">En iyi ağırlık sürümü test kümesine göre değil, doğrulama kaybı ve makro F1 skoruna göre seçilmiştir.</div>
    <div class="slide-num">06</div>
  </section>

  <!-- SLAYT 7: MODEL ÖLÇÜMLERİ VE FİZİKSEL KALİBRASYON -->
  <section class="slide">
    <div>
      <h2>Model Başarısı ve Fiziksel Kalibrasyon</h2>
      <p class="lead">3.104 test görüntüsü sonucu ve gerçek kutu/kapak açıları</p>
      <div class="big-stats">
        <div class="stat-box">
          <div class="stat-num">%90,01</div>
          <div class="stat-lbl">INT8 Test Doğruluğu</div>
          <div class="stat-sub">Önceki sürümden %80,54 → %90,01</div>
        </div>
        <div class="stat-box">
          <div class="stat-num">0,889</div>
          <div class="stat-lbl">Makro F1 Skoru</div>
          <div class="stat-sub">Önceki sürümden 0,788 → 0,889</div>
        </div>
        <div class="stat-box">
          <div class="stat-num">%97,42</div>
          <div class="stat-lbl">≥ 0,80 Eşik Doğruluğu</div>
          <div class="stat-sub">Kapsam: %76,13 yüksek güvenli karar</div>
        </div>
      </div>
      <table>
        <thead>
          <tr><th>Sınıf</th><th>Kağıt (K1)</th><th>Plastik (K2)</th><th>Cam (K3)</th><th>Metal (K4)</th><th>Diğer (K5)</th></tr>
        </thead>
        <tbody>
          <tr><td><b>Test F1 Skoru</b></td><td>0,901</td><td>0,919</td><td>0,850</td><td>0,866</td><td>0,910</td></tr>
          <tr><td><b>SG90 Kanal Açısı</b></td><td><b>20°</b></td><td><b>55°</b></td><td><b>85°</b></td><td><b>115°</b></td><td><b>145°</b></td></tr>
        </tbody>
      </table>
    </div>
    <div class="footer-note">MG995 Kapak Servosu: Kapalı 60° → Açık 110° (3,0 sn bekleme, sürekli tutma) · 6. Sensör: ≤ 35 cm tetik.</div>
    <div class="slide-num">07</div>
  </section>

  <!-- SLAYT 8: VERİTABANI TABLOLARI VE NORMALİZASYON -->
  <section class="slide">
    <div>
      <h2>Veritabanı Tabloları ve Normalizasyon (MSSQL)</h2>
      <p class="lead">Canlı performanslı JSON tabanlı yapı + ilişkisel 3NF tasarım ayrımı</p>
      <div class="grid-2">
        <div class="card">
          <h3>Aktif MSSQL Tabloları ve Görünümler</h3>
          <p style="margin-bottom:8px;"><b>1) dbo.BtuApiEvents:</b> Olay kayıtları (id PK, device, received, payload JSON, seq)</p>
          <p style="margin-bottom:8px;"><b>2) dbo.BtuApiTelemetry:</b> 5 kutu mesafe/doluluk ölçümleri (ayrı indeksli tablo)</p>
          <p><b>3) Türkçe VIEW'lar:</b> dbo.AtikAyirmaKayitlari ve dbo.KutuDolulukOlcumleri (SSMS sunumu için)</p>
        </div>
        <div class="card">
          <h3>"Normalizasyon Var mı?" Sorusunun Net Cevabı</h3>
          <p style="margin-bottom:8px;"><b>Tasarım Şeması (3NF):</b> database/schema.sql içinde <i>BtuDevices, BtuEvents, BtuTelemetry</i> tabloları Foreign Key ile 3NF normalize tasarlandı.</p>
          <p><b>Aktif Tercih:</b> Canlı IoT akışında olay/telemetri ayrımı, <i>ISJSON</i> kısıtı, birleşik indeks ve <i>idempotency</i> (HTTP 409) ile hızlı JSON saklama seçildi; eşzamanlılık <i>MARS</i> ile çözüldü.</p>
        </div>
      </div>
      <div class="pill-row">
        <span class="pill">Sunucu: localhost\\SQLEXPRESS</span>
        <span class="pill">DB: BTU_Preparation_20261005</span>
        <span class="pill">Kayıt: 106 Olay / 93 Ayrıldı</span>
        <span class="pill">MARS_Connection=yes</span>
      </div>
    </div>
    <div class="footer-note">Dürüst mühendislik yaklaşımı: Aktif tablolar esnek JSON payload kullanır; ilişkisel 3NF şema da tasarım olarak mevcuttur.</div>
    <div class="slide-num">08</div>
  </section>

  <!-- SLAYT 9: KRİTİK HOCA SORULARI VE HAZIR CEVAPLAR -->
  <section class="slide">
    <div>
      <h2>Kritik Sorular ve Hızlı Cevaplar</h2>
      <p class="lead">Sunum sırasında gelebilecek temel teknik soruların özeti</p>
      <div class="grid-2">
        <div class="card">
          <h3>1. Neden iki ayrı ESP32 kullandınız?</h3>
          <p>ESP32-CAM kamera pinleri ve Wi-Fi çekimi yoğun olduğu için; 6 ultrasonik sensör ve 2 servo PWM zamanlamasını ayrı Kontrol ESP32'sine ayırarak donma ve pin çakışmasını önledik.</p>
        </div>
        <div class="card">
          <h3>2. ECHO pinlerinde neden 1 kΩ / 2 kΩ direnç var?</h3>
          <p>HC-SR04 sensörü 5V çıkış verirken ESP32 GPIO pinleri 3,3V çalışır. Gerilim bölücü ile sinyali ~3,3V seviyesine düşürüp kartı koruduk.</p>
        </div>
        <div class="card">
          <h3>3. Kutu dolunca nasıl haber veriyorsunuz?</h3>
          <p>Ardışık 3 okumada ≤ 4 cm görülünce motorlar kilitlenir (taşma önlenir), olay MSSQL'e <i>bin_full</i> olarak yazılır ve 8899/8870/mobil ekranlarında kırmızı uyarı çıkar.</p>
        </div>
        <div class="card">
          <h3>4. Neden harici 5V adaptör ve Wi-Fi kullandınız?</h3>
          <p>MG995 kapak servosu yüksek akım çektiği için PC USB'sinden ayrıldı (ortak GND ile harici 5V); veri aktarımı ise kabloları azaltmak için Wi-Fi HTTP + X-BTU-Key ile yapıldı.</p>
        </div>
      </div>
    </div>
    <div class="footer-note">Hazırlayan: {escape(meta['student_name'])} ({escape(meta['student_id'])}) · {escape(meta['university'])}</div>
    <div class="slide-num">09</div>
  </section>

</div>

<script>
const slides = Array.from(document.querySelectorAll('.slide'));
let idx = 0;
function showCurrent() {{
  document.getElementById('counter').innerText = (idx + 1) + ' / ' + slides.length;
  slides[idx].scrollIntoView({{ behavior: 'smooth', block: 'center' }});
}}
function go(delta) {{
  idx = Math.max(0, Math.min(slides.length - 1, idx + delta));
  showCurrent();
}}
document.addEventListener('keydown', (e) => {{
  if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {{ e.preventDefault(); go(1); }}
  if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); go(-1); }}
}});
</script>
</body>
</html>
"""


def build_qa_markdown(meta: dict[str, str]) -> str:
    return f"""# Sunum Öncesi Kritik Soru–Cevap Çalışma Kağıdı
**Öğrenci:** {meta['student_name']} ({meta['student_id']}) · **{meta['university']}** · **{meta['course']}**

---

### 1. Yazılım Yaşam Döngüsü (SDLC) olarak ne yaptınız?
5 aşamayı birebir uyguladık:
- **Analiz:** 5 atık sınıfı, doluluk kuralı (`24 cm` boş, `≤ 4 cm` dolu) ve veri sözleşmesi belirlendi (`docs/VERI_SOZLESMESI.md`).
- **Tasarım:** 4 katmanlı mimari, pin şeması, 1k/2k gerilim bölücü ve MSSQL şeması tasarlandı (`database/schema.sql`).
- **Geliştirme:** C++ (PlatformIO), Python (FastAPI/TFLite), HTML/JS ve Flutter kodları GitHub sürüm kontrolüyle geliştirildi.
- **Test:** `42/42` otomatik Python birim testi + tarihli sensör, kamera, servo ve kablosuz tam akış testleri yapıldı.
- **Dağıtım:** Tek tıkla kablosuz sistem başlatıcı (`SUNUM_BASLAT_KABLOSUZ.cmd`) oluşturuldu.

### 2. Veritabanında hangi tablolar var, normalizasyon var mı?
- **Aktif sistemde 2 ana tablo var:** `dbo.BtuApiEvents` (ayırma olayları) ve `dbo.BtuApiTelemetry` (5 kutu sensör ölçümleri). Ayrıca SSMS'de sunum için Türkçe `VIEW`'lar (`dbo.AtikAyirmaKayitlari`, `dbo.KutuDolulukOlcumleri`) oluşturduk.
- **Normalizasyon sorusuna net cevap:** *"Tasarım aşamasında `database/schema.sql` içinde `BtuDevices`, `BtuEvents` ve `BtuTelemetry` tablolarıyla Foreign Key ilişkili **3NF** normalize şema hazırladık. Ancak canlı IoT akışında hızlı yazma ve esnek sensör/olay verisi için olay ve telemetriyi ayırıp `ISJSON` doğrulamalı, indeksli ve tekrar-korumalı (idempotent) iki aktif tablo kullandık."*

### 3. Modeli nasıl eğittiniz, verileri nereden çektiniz?
- **Veri Kaynakları:** `TrashNet`, `RealWaste`, `Garbage Dataset` ve `WaRP-C` açık veri setleri birleştirilip 5 ortak sınıfa (`Kağıt, Plastik, Cam, Metal, Diğer`) indirgendi. Tekrar görüntüler temizlendi (`12.955` eğitim, `3.089` doğrulama, `3.104` test).
- **Eğitim:** `MobileNetV1` (`192×192 RGB`, `alpha=1.0`, `256 ReLU6` başlık, `label smoothing 0.05`, `CosineDecay`) ile son 65 katmana kadar transfer öğrenme + fine-tuning yapıldı (`BatchNorm` sabit). Veri artırma yalnız eğitim kümesine uygulandı.
- **Sonuç:** `INT8 TFLite` (`~3,78 MB`) modelimiz `3.104` test görüntüsünde **%90,01 doğruluk** ve **0,889 Makro F1** aldı (`≥0,80` güvende **%97,42** doğruluk).

### 4. Yapay zekâ modeli nerede çalışıyor, ESP32-CAM'in içinde mi?
- Hayır, `3,78 MB` model bilgisayarda (`Python TFLite`) çalışıyor. `ESP32-CAM` hazneden flaşlı `640×480` JPEG fotoğrafı çekip Wi-Fi ile bilgisayara gönderiyor; bilgisayar `~1,4–4,1 ms` içinde sınıflandırıyor.

### 5. Hangi dil ve programları nerede kullandık?
- **C++ (PlatformIO / Arduino):** `ESP32-CAM` ve `Kontrol ESP32` yazılımları.
- **Python 3.12:** Yapay zekâ (`TensorFlow Lite`), `8899` otomasyon orkestratörü, `8870` `FastAPI` REST API (`pyodbc`).
- **HTML / CSS / JS:** `8899` canlı kontrol paneli ve `8870` sunum ekranı (telefondan da responsive erişim).
- **Flutter (Dart):** `mobile/` dizinindeki mobil izleme uygulaması.
- **Microsoft SQL Server (MSSQL / SSMS):** Kalıcı veritabanı (`BTU_Preparation_20261005`).

### 6. Neden 6. sensör var ve boşken neden 35 cm seçtiniz?
- `6. sensör (P13/P34)` giriş haznesine atık bırakıldığını el değmeden algılayıp kamerayı otomatik tetikler. Küçük kâğıt/şişelerde bile kaçırmaması için tetik eşiği `≤ 35 cm` olarak kalibre edildi (5 saniyede bir kontrol edilir).

### 7. Kutu dolduğunda ne oluyor, kullanıcıya nasıl haber veriliyor?
- Kutu sensörü `24 cm` boş yüksekliğe göre ardışık 3 okumada `≤ 4,0 cm` (`≥ %83,3`) görürse sistem motorları kilitler (`bin_full`), kapağı açmaz ve taşmayı önler. Eşzamanlı olarak `MSSQL`'e `Engellendi` kaydı düşer; `8899`, `8870` (PC + telefon) ve mobil izleme arayüzünde kırmızı uyarı gösterilir.

### 8. Çoklu platform ve BM Sürdürülebilir Kalkınma Amaçları (SKA) nasıl karşılandı?
- **Çoklu Platform:** Masaüstü tarayıcı (`8899/8870`), mobil tarayıcı (`172.20.10.4:8899/8870`) ve `Flutter` mobil uygulama.
- **BM SKA:** **SKA 12** (kaynağında geri dönüşüm), **SKA 11** (akıllı doluluk takibi), **SKA 9 & 13** (IoT/YZ altyapısı ve iklim katkısı) — etkisi MSSQL'deki gerçek ayırma sayılarıyla ölçülebilir.
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Build presentation slides and Q&A notes")
    parser.add_argument("--university", default="Üniversite Adı")
    parser.add_argument("--department", default="Bilgisayar Mühendisliği")
    parser.add_argument("--course", default="Bilgisayar Tasarım ve Uygulamaları")
    parser.add_argument("--student-name", default="Öğrenci Adı Soyadı")
    parser.add_argument("--student-id", default="Öğrenci No")
    parser.add_argument("--advisor", default="Danışman Öğretim Üyesi")
    parser.add_argument("--date", default="Aralık 2026")
    args = parser.parse_args()

    meta = {
        "university": args.university,
        "department": args.department,
        "course": args.course,
        "student_name": args.student_name,
        "student_id": args.student_id,
        "advisor": args.advisor,
        "date": args.date,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    html_path = OUT_DIR / "BTU_Akilli_Geri_Donusum_Sunumu.html"
    qa_path = OUT_DIR / "BTU_Sunum_Soru_Cevap_Notu.md"
    html_path.write_text(build_deck_html(meta), encoding="utf-8")
    qa_path.write_text(build_qa_markdown(meta), encoding="utf-8")
    print(f"SLIDES: {html_path}")
    print(f"QA    : {qa_path}")


if __name__ == "__main__":
    main()
