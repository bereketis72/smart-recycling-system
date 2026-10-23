-- Backend storage adapter schema. Apply deliberately to the selected SQL Server database.
-- Legacy schema.sql remains a design draft; the active adapter uses the tables below.
IF OBJECT_ID('dbo.BtuApiEvents','U') IS NULL
BEGIN
 CREATE TABLE dbo.BtuApiEvents (
  id VARCHAR(36) NOT NULL PRIMARY KEY,
  device VARCHAR(64) NOT NULL,
  received VARCHAR(40) NOT NULL,
  payload NVARCHAR(MAX) NOT NULL CHECK (ISJSON(payload)=1)
  ,seq BIGINT IDENTITY(1,1) NOT NULL
 );
 CREATE INDEX IX_BtuApiEvents_Device ON dbo.BtuApiEvents(device,received DESC);
END;
IF OBJECT_ID('dbo.BtuApiTelemetry','U') IS NULL
BEGIN
 CREATE TABLE dbo.BtuApiTelemetry (
  id VARCHAR(36) NOT NULL PRIMARY KEY,
  device VARCHAR(64) NOT NULL,
  received VARCHAR(40) NOT NULL,
  payload NVARCHAR(MAX) NOT NULL CHECK (ISJSON(payload)=1)
  ,seq BIGINT IDENTITY(1,1) NOT NULL
 );
 CREATE INDEX IX_BtuApiTelemetry_Device ON dbo.BtuApiTelemetry(device,received DESC);
END;
