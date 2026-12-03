-- Run in the configured BTU project database. Read-only presentation queries.
SELECT id, received,
 JSON_VALUE(payload,'$.timestamp') AS event_time,
 JSON_VALUE(payload,'$.category') AS category,
 JSON_VALUE(payload,'$.status') AS result,
 JSON_VALUE(payload,'$.reason') AS reason,
 JSON_VALUE(payload,'$.source') AS source,
 JSON_VALUE(payload,'$.score') AS model_score
FROM dbo.BtuApiEvents
WHERE device='btu-presentation'
ORDER BY seq DESC;

SELECT id, received,
 JSON_VALUE(payload,'$.category') AS category,
 JSON_VALUE(payload,'$.sensor_ok') AS sensor_ok,
 JSON_VALUE(payload,'$.distance_cm') AS distance_cm,
 JSON_VALUE(payload,'$.fill_pct') AS fill_pct,
 JSON_VALUE(payload,'$.source') AS source
FROM dbo.BtuApiTelemetry
WHERE device='btu-presentation'
ORDER BY seq DESC;
