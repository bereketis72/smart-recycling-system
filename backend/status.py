"""Derive measurement freshness without promoting delayed samples to fresh ones."""
from datetime import datetime

MAX_AGE_SECONDS = 15


def bin_status(category, reading, now):
    base = dict(category=category, sensor_ok=False, stale=True, fill_pct=None,
                distance_cm=None, received_at=None, sampled_at=None, source=None,
                measurement_state='missing', valid_for_ms=0, freshness_basis=None)
    if reading is None:
        return base
    received = datetime.fromisoformat(reading['received_at'])
    sampled = datetime.fromisoformat(reading['timestamp']) if reading.get('timestamp') else None
    base.update(sensor_ok=reading['sensor_ok'], received_at=reading['received_at'],
                sampled_at=reading.get('timestamp'), source=reading['source'],
                freshness_basis='sample_and_receipt' if sampled else 'receipt_only')
    # Unknown device clock uses receipt time for compatibility; this does not
    # establish how long a timestamp-less measurement spent in a device queue.
    ages = [(now-received).total_seconds()]
    if sampled is not None:
        ages.append((now-sampled).total_seconds())
    # A device timestamp after its receipt indicates an inconsistent clock.
    if ages[0] < 0 or (sampled is not None and sampled > received):
        base['measurement_state'] = 'clock_error'
        return base
    age = max(ages)
    fresh = age <= MAX_AGE_SECONDS
    base.update(stale=not fresh, measurement_state='stale' if not fresh else 'invalid')
    if fresh and reading['sensor_ok']:
        base.update(fill_pct=reading['fill_pct'], distance_cm=reading['distance_cm'],
                    measurement_state='valid', valid_for_ms=max(0, int((MAX_AGE_SECONDS-age)*1000)))
    return base
