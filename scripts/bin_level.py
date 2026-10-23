"""Common bin rule; create a separate tracker for each physical bin."""
import math

EMPTY_CM = 24.0
WARNING_CM = 4.0
CONFIRM_SAMPLES = 3
STALE_SECONDS = 3.0


class BinLevel:
    def __init__(self):
        self.reset()

    def reset(self):
        self.last_at = None
        self.near_count = self.clear_count = 0
        self.warning = False

    def update(self, cm, now):
        if self.last_at is None or now - self.last_at > STALE_SECONDS:
            self.reset()
        self.last_at = now
        if cm is None or not math.isfinite(cm) or not 2 <= cm <= 400:
            self.reset()
            return
        if cm <= WARNING_CM:
            self.near_count = min(CONFIRM_SAMPLES, self.near_count + 1)
            self.clear_count = 0
            if self.near_count == CONFIRM_SAMPLES:
                self.warning = True
        else:
            self.near_count = 0
            self.clear_count = min(CONFIRM_SAMPLES, self.clear_count + 1)
            if self.clear_count == CONFIRM_SAMPLES:
                self.warning = False

    def snapshot(self, cm, now):
        valid = (self.last_at is not None and now - self.last_at <= STALE_SECONDS
                 and cm is not None and math.isfinite(cm) and 2 <= cm <= 400)
        return {
            "empty_cm": EMPTY_CM, "warning_cm": WARNING_CM,
            "confirm_samples": CONFIRM_SAMPLES,
            "fill_pct": round(max(0.0, min(100.0, (EMPTY_CM-cm)/EMPTY_CM*100)), 1) if valid else None,
            "level_status": ("warning" if self.warning else
                             "confirming" if self.near_count else "normal") if valid else "unknown",
            "warning": self.warning if valid else None,
            "near_count": self.near_count if valid else 0,
        }
