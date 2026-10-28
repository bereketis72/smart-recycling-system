# Donanımsız kontrol akışı incelemesi

## İstek ve kapsam

28 Ekim 2026 kullanıcı, tahta ve montaj beklenirken kontrol akışının eksiklerini tamamlamamızı istedi. Düşük model skoru, dolu hedef, geçersiz sensör ve aynı nesnenin tekrar bırakılmaması incelendi. Mevcut temel kurallar yeniden yazılmadı. Gerçek kamera/USB, servo, firmware yüklemesi veya MSSQL işlemi yapılmadı; kalıcı çalışan hizmet başlatılmadı.

## Bulunan açık ve düzeltme

`ml/decision_bridge.py` yalnız sınıf ve skoru `Controller`a iletiyordu. Kamera panelinin filtreli/ham tahmin uyuşmazlığında üretebildiği `decision=uncertain` ve `filter_disagreement=true` bayrakları dikkate alınmıyordu. Dolayısıyla bu tür yüksek skorlu bir sonuç köprüye verilirse kabul edilebiliyordu. Bu bir kod yolu açığıdır; gerçek motorun bu nedenle açıldığı gözlenmedi. Kamera paneli zaten motor çalıştırmaz.

Karar köprüsü artık açık belirsizlik veya filtre uyuşmazlığında `prediction_ok=false` iletir. Kontrol simülasyonu yüksek skoru belirsizlikten üstün tutmaz; `uncertain_prediction`, boş hedef ve kapalı kapak izi üretir. Skor eşik altındaysa mevcut `low_score`, kamera başarısızsa `camera_timeout` önceliği korunur. Belirsiz sonuç da diğer retler gibi giriş boşalana kadar kilitlenir. Model sürümü, karar alanı, uyuşmazlık boolean değeri ve başlangıç skor eşiği durum değiştirilmeden önce doğrulanır. Eksik karar bayrağı eski sunucu tahminleriyle uyumluluk için skor üzerinden değerlendirilir; skor/kategori doğrulaması yine yapılır.

Simülasyon HTTP isteği `prediction_ok` boolean alanını kabul eder; panelde “Model kararı belirsiz değil” seçeneği eklendi. İşaret kaldırıldığında yüksek skorla da ret senaryosu denenebilir. Ekran metni `uncertain_prediction` nedenini açıklar. Yeni UI tarayıcıda görsel olarak denenmedi; JavaScript sözdizimi kontrolü geçti.

## Doğrulanan senaryolar

| Durum | Donanımsız beklenen ve gözlenen sonuç |
|---|---|
| Beş sınıfta geçerli sonuç | Hedef seçilir; yönlendirme açmadan, kapatma eve dönüşten önce gelir |
| Skor eşik altı | Kapak açma izi yok; hedef yok |
| Skor yüksek fakat belirsiz veya filtre uyuşmaz | `uncertain_prediction`; yönlendirme ve açma izi yok |
| Kamera zaman aşımı | Kapak kapalı; girişin boşalması beklenir |
| Hedef dolu veya sensörü geçersiz | Kapak kapalı ve hedef yok |
| Başarı veya ret sonrası tekrar istek | Yeni sınıf/skor gönderilse de `input_not_clear`; ikinci açma yok |
| Girişin boşalması bildirildi | Yeni nesne için tekrar işleme izin verilir |
| Bozuk bayrak/model sürümü/skor | İstek reddedilir; giriş durumu değiştirilmez |
| Kanal dönerken sensör eski veya geçersiz oldu | C++ çekirdeğinde kapatma ve eve dönüş; açma eylemi yok |
| Hareket sürerken erken boş sinyali veya tekrar istek | C++ çekirdeği çevrimi yeniden başlatmaz; kapanma/eve dönüş sonrasında boşalma bekler |

Python testleri: `tests.test_controller`, `tests.test_decision_bridge`, `tests.test_protocol`, `tests.test_control_simulation_http`; son çalışmada **21 test, 1,054 saniye, başarılı**. HTTP testleri rastgele loopback port ve geçici olay dosyası kullanır; normal `data/events.jsonl` değiştirilmedi. Başarısız boolean isteğinde olay kaydı ve giriş kilidi oluşmadığı kontrol edildi.

C++ testi: `scripts.check_native` ile ortak kontrol çekirdeği bilgisayarda `-Wall -Wextra -Werror` ile derlendi ve `C++ control safety scenarios passed` verdi. Yeni senaryolar yalnız `firmware/tests/control_test.cpp` içindedir; `control_core.h` davranışı değiştirilmedi, karta yeni ikili yüklenmedi. İlk derleme sandbox geçici nesne dosyası taşıma izni nedeniyle başarısızdı; izinli yerel derleme başarılı oldu. Python testleri ilk çalışmada19, HTTP eklenmesinden sonra21 olarak geçti. Eski başarısız derleme başarılı sayılmadı.

## Sınırlar ve sonraki iş

Bu çalışma karar simülasyonunu iyileştirir; gerçek kapağın kapandığı, servo açısına ulaşıldığı veya atığın doğru kutuya düştüğü kanıtı değildir. Python demo bölme değerleri elle ayarlanır ve fiziksel veri akışı değildir. Eski veri denetimi burada ortak C++ çekirdeğinin zaman damgalı okumasında sınandı; gerçek UART/telemetri ve sensör yaşı kabulü donanımda açık kalır. Demo yüzde90 dolu ve0,80 skor eşikleri değiştirilmedi; bunlar gerçek kutu24/4cm uyarısı veya son mekanik kalibrasyonun yerine geçmez.

Bir sonraki donanımsız çalışma takip ekranı/veri akışında geçersiz ve eski ölçümlerin doğru gösterilmesini incelemek olabilir. Kanal, tahta ve motor montajı bekliyor.30cm kanal kesim önerisi geri çekilmiş kalır; bu yazılım adımı mekanik ölçüleri onaylamaz.
