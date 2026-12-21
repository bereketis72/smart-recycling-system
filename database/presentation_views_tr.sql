-- Sunum ve SSMS izleme için Türkçe görünümler (mevcut API tablolarını bozmaz)
CREATE OR ALTER VIEW dbo.AtikAyirmaKayitlari AS
SELECT
    e.seq AS [Sıra No],
    e.id AS [Kayıt Kimliği],
    e.device AS [Cihaz],
    e.received AS [Alınma Zamanı],
    CASE JSON_VALUE(e.payload, '$.source')
        WHEN 'hardware' THEN N'Donanım'
        WHEN 'simulation' THEN N'Simülasyon'
        ELSE JSON_VALUE(e.payload, '$.source')
    END AS [Kaynak],
    CASE JSON_VALUE(e.payload, '$.category')
        WHEN 'paper' THEN N'Kağıt'
        WHEN 'plastic' THEN N'Plastik'
        WHEN 'glass' THEN N'Cam'
        WHEN 'metal' THEN N'Metal'
        WHEN 'other' THEN N'Diğer'
        ELSE N'Belirsiz'
    END AS [Atık Kategorisi],
    CAST(TRY_CAST(JSON_VALUE(e.payload, '$.score') AS FLOAT) * 100.0 AS DECIMAL(5, 1)) AS [Güven (%)],
    CASE JSON_VALUE(e.payload, '$.status')
        WHEN 'sorted' THEN N'Ayrıldı'
        WHEN 'blocked' THEN N'Engellendi'
        WHEN 'error' THEN N'Hata'
        ELSE JSON_VALUE(e.payload, '$.status')
    END AS [Durum],
    JSON_VALUE(e.payload, '$.reason') AS [Sebep],
    CASE JSON_VALUE(e.payload, '$.target_bin')
        WHEN 'paper' THEN N'Kutu 1 (Kağıt)'
        WHEN 'plastic' THEN N'Kutu 2 (Plastik)'
        WHEN 'glass' THEN N'Kutu 3 (Cam)'
        WHEN 'metal' THEN N'Kutu 4 (Metal)'
        WHEN 'other' THEN N'Kutu 5 (Diğer)'
        ELSE N'Yok'
    END AS [Hedef Kutu],
    JSON_VALUE(e.payload, '$.model_version') AS [Model Sürümü],
    e.payload AS [Ham JSON Veri]
FROM dbo.BtuApiEvents AS e;
GO

CREATE OR ALTER VIEW dbo.KutuDolulukOlcumleri AS
SELECT
    t.seq AS [Sıra No],
    t.id AS [Ölçüm Kimliği],
    t.device AS [Cihaz],
    t.received AS [Alınma Zamanı],
    CASE JSON_VALUE(t.payload, '$.source')
        WHEN 'hardware' THEN N'Donanım'
        WHEN 'simulation' THEN N'Simülasyon'
        ELSE JSON_VALUE(t.payload, '$.source')
    END AS [Kaynak],
    CASE JSON_VALUE(t.payload, '$.category')
        WHEN 'paper' THEN N'Kutu 1 (Kağıt)'
        WHEN 'plastic' THEN N'Kutu 2 (Plastik)'
        WHEN 'glass' THEN N'Kutu 3 (Cam)'
        WHEN 'metal' THEN N'Kutu 4 (Metal)'
        WHEN 'other' THEN N'Kutu 5 (Diğer)'
        ELSE JSON_VALUE(t.payload, '$.category')
    END AS [Kutu],
    CASE JSON_VALUE(t.payload, '$.sensor_ok')
        WHEN 'true' THEN N'Geçerli'
        WHEN 'false' THEN N'Yankı Yok / Hata'
        ELSE JSON_VALUE(t.payload, '$.sensor_ok')
    END AS [Sensör Durumu],
    TRY_CAST(JSON_VALUE(t.payload, '$.distance_cm') AS DECIMAL(6, 1)) AS [Mesafe (cm)],
    TRY_CAST(JSON_VALUE(t.payload, '$.fill_pct') AS DECIMAL(5, 1)) AS [Doluluk (%)],
    t.payload AS [Ham JSON Veri]
FROM dbo.BtuApiTelemetry AS t;
GO
