-- MSSQL taslağı. Henüz çalıştırılmadı. Simülasyon bu veritabanını kullanmaz.
-- Mevcut veritabanında uygulamadan önce tablo adları/izinler doğrulanacak.
CREATE TABLE dbo.BtuDevices (
    device_id NVARCHAR(64) NOT NULL PRIMARY KEY,
    display_name NVARCHAR(120) NOT NULL,
    created_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME()
);

CREATE TABLE dbo.BtuEvents (
    event_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY,
    schema_version INT NOT NULL DEFAULT 1,
    device_id NVARCHAR(64) NOT NULL REFERENCES dbo.BtuDevices(device_id),
    device_timestamp DATETIMEOFFSET NULL,
    received_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    source VARCHAR(16) NOT NULL CHECK (source IN ('hardware','simulation')),
    category VARCHAR(16) NULL CHECK (category IN ('glass','metal','plastic','paper','other')),
    score FLOAT NULL CHECK (score >= 0 AND score <= 1),
    model_version NVARCHAR(100) NULL,
    status VARCHAR(16) NOT NULL CHECK (status IN ('sorted','blocked','error')),
    reason VARCHAR(40) NOT NULL,
    target_bin VARCHAR(16) NULL CHECK (target_bin IN ('glass','metal','plastic','paper','other')),
    CONSTRAINT CK_BtuEvents_Route CHECK (
        (status = 'sorted' AND target_bin IS NOT NULL AND category IS NOT NULL AND target_bin = category)
        OR (status IN ('blocked','error') AND target_bin IS NULL)
    )
);
CREATE INDEX IX_BtuEvents_DeviceTime ON dbo.BtuEvents(device_id, received_at DESC);

CREATE TABLE dbo.BtuTelemetry (
    measurement_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY,
    device_id NVARCHAR(64) NOT NULL REFERENCES dbo.BtuDevices(device_id),
    device_timestamp DATETIMEOFFSET NULL,
    received_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    source VARCHAR(16) NOT NULL CHECK (source IN ('hardware','simulation')),
    category VARCHAR(16) NOT NULL CHECK (category IN ('glass','metal','plastic','paper','other')),
    sensor_ok BIT NOT NULL,
    distance_cm FLOAT NULL,
    fill_pct FLOAT NULL,
    CONSTRAINT CK_BtuTelemetry_Validity CHECK (
        (sensor_ok = 1 AND distance_cm IS NOT NULL AND distance_cm > 0
         AND fill_pct IS NOT NULL AND fill_pct >= 0 AND fill_pct <= 100)
        OR (sensor_ok = 0 AND distance_cm IS NULL AND fill_pct IS NULL)
    )
);
CREATE INDEX IX_BtuTelemetry_DeviceTime ON dbo.BtuTelemetry(device_id, received_at DESC);

-- Tekrar gelen event_id/measurement_id yeni kayıt üretmez.
-- Backend aynı ID'nin aynı içerikle tekrarını başarılı kabul edecek;
-- aynı ID farklı içerikle geldiyse 409 conflict dönecek.
-- Boşaltma olayları ve kalibrasyon tablosu üretim backend aşamasında eklenecek.
