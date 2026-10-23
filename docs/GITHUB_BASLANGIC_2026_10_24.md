# Private GitHub deposunun açılması

## İlk sürüm gönderildi

İlkcommit `dcfea6c`285dosya/60.617satırla oluşturuldu ve `origin/main` dalına gönderim başarılı oldu. İlk dosya kapsamı13.989.004bayt; en büyük tekdosya yaklaşık2MB. GitHubAPIoluşturma sonrası PRIVATE/isEmpty=true durumunu, gönderim ise main dalının oluşmasını doğruladı. Noreply commit e-postası yalnız bu depoya ayarlandı; globalGitayarları değiştirilmedi. Gerçek e-posta/parola veya token bu belgeye yazılmadı.

Denetimler: adaymetinlerde privatekey/GitHubtoken/AWSanahtar ve sabitparola/anahtar ataması taramalarında bulgu yok; bu tarama tümolası gizli veri türlerini kapsadığı iddiası değildir. İndekste data/tmp/output/references/firmware/releases/gerçeksecrets/.env bulunmadığı doğrulandı.7özel/üretilmiş yolun dışlanması ve3gerekli kaynağın dahilolması ayrıca kontrol edildi. GitHubCLI kimlik bilgileri anahtarlıktan kullanıldı; dosyaya token yazılmadı. Uygulama testleri yalnızdepo aktarımı için yeniden çalıştırılmadı; önceki29kamera testi kaydı geçerli tarihiyledurur. Bu commit güncel proje anlık görüntüsüdür, geçmişadımların herbirine sahtecommit eklenmedi.

Bundan sonraki değişiklikler anlamlıgruplar halinde incelenip commitedilecek ve bu private depoya gönderilebilecek. Hamdeneylerin yerelyedeği Gitkapsamında değildir. Public görünürlük kullanıcı yeniden istediğinde ayrıca lisans/özelveri/kurulum kontrolüyle ele alınacak; bugünPrivate korunur.

24 Ekim2026 kullanıcı mevcut değişiklikleri saklamak için şimdiGitHubdeposu açılmasını istedi. Depo şimdilikprivate; proje tamamlanınca publicyapma bir gelecek niyetidir, bugün görünürlük değiştirilmedi. Bu istek, önceki “yalnızyerelhazırlık” aşamasını günceller.

GitHub yanpanelde açıldı;bereketis72oturumu zaten açıktı, parola alınmadı. `bereketis72/btu-projesi` private olarak oluşturuldu; depo adının yanındaki kilit ve oluşturma formundaPrivate seçimi doğrulandı. Yerelklasör daha önceGitdeposu değildi;main dalıyla başlatıldı. Bu ilk anlık görüntü, eski çalışmalara ait geriye dönük commitgeçmişi üretmez.

İlk yükleme kapsamı: kaynak kodları, bağımlılıktanımları, örnekayarlar, testler, kişisel hamgörüntü içermeyen tarihli teknikraporlar, modelkimliği/lisansları ve aktifINT8model. Hamfotoğraf/JSONL/SQLite/gerçekayarlar data/altında kalır;output/,references/,firmware/releases/,saved_model/,eski modelikili ve eğitimaraçıktıları ayrıca dışlandı. Aktif `ml/artifacts/btu_int8.tflite` korunur. Dosyalar yerelden silinmedi.

İlkcommit/push ve uzakHEADdoğrulaması tamamlandığında sonuç ayrıca kaydedilecek. Yalnız deponun açılması dosyaların yüklendiği anlamına gelmez.
