"""Hopper-specific vision engine: empty-hopper gate, background-subtracted ROI crop, and 15s hybrid trainer."""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sqlite3
import threading
import time
import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("KERAS_HOME", str(ROOT / "data" / "keras-cache"))
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

LABELS = ["glass", "metal", "plastic", "paper", "other"]
LABELS_TR = {"glass": "Cam", "metal": "Metal", "plastic": "Plastik", "paper": "Kağıt", "other": "Diğer"}
SIZE = 192

PROFILE_DIR = ROOT / "data" / "hopper_profile"
EMPTY_REF_PATH = PROFILE_DIR / "empty_ref.jpg"
EMPTY_META_PATH = PROFILE_DIR / "empty_meta.json"
HEAD_NPZ_PATH = PROFILE_DIR / "hopper_head.npz"
HEAD_META_PATH = PROFILE_DIR / "hopper_meta.json"

BACKBONE_TFLITE_PATH = ROOT / "ml" / "artifacts" / "btu_backbone_float32.tflite"
V5_KERAS_PATH = ROOT / "ml" / "artifacts_retrained_v5" / "best.keras"
MANIFEST_PATH = ROOT / "ml" / "retraining_manifest.csv"
TRIALS_DB_PATH = ROOT / "data" / "camera_trials" / "trials.sqlite3"
TRIALS_DIR = ROOT / "data" / "camera_trials"
USER_SAMPLES_DIR = ROOT / "data" / "real_user_samples"

EMPTY_FG_THRESHOLD = 0.042  # < 4.2% foreground change => hopper is empty
UNCERTAIN_MIN_SCORE = 0.28  # only hold motors on near-random (<28%) predictions
UNCERTAIN_MARGIN = 0.03     # margin guard only when confidence is also very low (<34%)


def ensure_backbone_tflite(target_path: Path = BACKBONE_TFLITE_PATH) -> Path:
    """Export 1285-D MobileNetV1 backbone+prior TFLite once from v5 best.keras."""
    if target_path.is_file() and target_path.stat().st_size > 1_000_000:
        return target_path
    import tensorflow as tf

    keras_src = V5_KERAS_PATH if V5_KERAS_PATH.is_file() else (ROOT / "ml" / "artifacts" / "best.keras")
    if not keras_src.is_file():
        raise FileNotFoundError(f"Base Keras model not found: {keras_src}")

    base_model = tf.keras.models.load_model(keras_src)
    gap_out = base_model.get_layer("global_average_pooling2d").output
    relu6_out = base_model.get_layer("head_relu6").output
    probs_out = base_model.get_layer("waste_probs").output
    combined = tf.keras.layers.Concatenate(name="hopper_backbone_out")([gap_out, relu6_out, probs_out])
    extractor = tf.keras.Model(inputs=base_model.input, outputs=combined, name="btu_hopper_backbone")

    tmp_export = PROFILE_DIR / "_tmp_backbone_saved_model"
    if tmp_export.exists():
        shutil.rmtree(tmp_export, ignore_errors=True)
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    extractor.export(str(tmp_export), verbose=False)
    converter = tf.lite.TFLiteConverter.from_saved_model(str(tmp_export))
    blob = converter.convert()
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_bytes(blob)
    shutil.rmtree(tmp_export, ignore_errors=True)
    return target_path


def _compute_hp_and_grad(pil_rgb: Image.Image):
    sm = np.asarray(pil_rgb.filter(ImageFilter.GaussianBlur(2.5)), dtype=np.float32)
    bg = np.asarray(pil_rgb.filter(ImageFilter.GaussianBlur(36.0)), dtype=np.float32)
    hp = sm / np.maximum(bg, 12.0)
    gx = np.abs(sm[:, 2:] - sm[:, :-2]).max(axis=2)[1:-1, :]
    gy = np.abs(sm[2:, :] - sm[:-2, :]).max(axis=2)[:, 1:-1]
    grad_u8 = Image.fromarray(np.clip(np.hypot(gx, gy), 0, 255).astype(np.uint8))
    return sm, hp, np.asarray(grad_u8, dtype=np.float32), grad_u8


def _l2(vec: np.ndarray, eps: float = 1e-8) -> np.ndarray:
    norm = float(np.linalg.norm(vec))
    return vec / max(norm, eps)


def _fg_color_stats(rgb_u8: np.ndarray, fg_mask: np.ndarray | None = None) -> np.ndarray:
    arr = rgb_u8.astype(np.float32) / 255.0
    if fg_mask is not None and fg_mask.shape == arr.shape[:2] and int(fg_mask.sum()) >= 64:
        pix = arr[fg_mask]
    else:
        h, w = arr.shape[:2]
        pix = arr[h // 5 : 4 * h // 5, w // 5 : 4 * w // 5].reshape(-1, 3)
    mean_rgb = pix.mean(axis=0)
    std_rgb = pix.std(axis=0)
    s = np.maximum(pix.sum(axis=1, keepdims=True), 1e-4)
    chroma = (pix / s).mean(axis=0)
    cmax = pix.max(axis=1)
    cmin = pix.min(axis=1)
    sat = (cmax - cmin) / np.maximum(cmax, 1e-4)
    sat_mean = float(sat.mean())
    sat_p90 = float(np.percentile(sat, 90))
    spec_ratio = float(((cmax > 0.88) & (sat < 0.18)).mean())
    feats = np.concatenate([mean_rgb, std_rgb, chroma, [sat_mean, sat_p90, spec_ratio]]).astype(np.float32)
    return _l2(feats)


def save_empty_reference(source_image: Path | Image.Image) -> dict:
    """Save an empty hopper capture as the background reference and compute white-balance gains."""
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    if isinstance(source_image, Image.Image):
        img = ImageOps.exif_transpose(source_image).convert("RGB")
    else:
        with Image.open(source_image) as raw:
            img = ImageOps.exif_transpose(raw).convert("RGB")
    img.save(EMPTY_REF_PATH, format="JPEG", quality=94)

    arr = np.asarray(img, dtype=np.float32)
    h, w = arr.shape[:2]
    center = arr[int(h * 0.28) : int(h * 0.72), int(w * 0.28) : int(w * 0.72)]
    means = np.maximum(center.mean(axis=(0, 1)), 10.0)
    wb_gains = np.clip(means.mean() / means, 0.78, 1.30).tolist()
    meta = {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "width": w,
        "height": h,
        "wb_gains": [round(float(g), 4) for g in wb_gains],
    }
    EMPTY_META_PATH.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return meta


class EmptyReferenceCache:
    """Caches precomputed jitter-tolerant bands for empty_ref.jpg with automatic mtime reload."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._mtime: float = -1.0
        self.ready: bool = False
        self.width: int = 0
        self.height: int = 0
        self.wb_gains: np.ndarray = np.ones((1, 1, 3), dtype=np.float32)
        self.ref_hp_min: np.ndarray | None = None
        self.ref_hp_max: np.ndarray | None = None
        self.ref_grad_dil: np.ndarray | None = None

    def refresh_if_needed(self) -> bool:
        if not EMPTY_REF_PATH.is_file():
            self.ready = False
            return False
        mtime = EMPTY_REF_PATH.stat().st_mtime
        if self.ready and mtime == self._mtime:
            return True
        with self._lock:
            if self.ready and mtime == self._mtime:
                return True
            with Image.open(EMPTY_REF_PATH) as raw:
                pil = ImageOps.exif_transpose(raw).convert("RGB")
            w, h = pil.size
            _, ref_hp, _, ref_grad_u8 = _compute_hp_and_grad(pil)
            ref_grad_dil = np.asarray(ref_grad_u8.filter(ImageFilter.MaxFilter(11)), dtype=np.float32)
            hp_u8 = Image.fromarray(np.clip(ref_hp * 128.0, 0, 255).astype(np.uint8))
            hp_min = np.asarray(hp_u8.filter(ImageFilter.MinFilter(9)), dtype=np.float32) / 128.0
            hp_max = np.asarray(hp_u8.filter(ImageFilter.MaxFilter(9)), dtype=np.float32) / 128.0

            arr = np.asarray(pil, dtype=np.float32)
            center = arr[int(h * 0.28) : int(h * 0.72), int(w * 0.28) : int(w * 0.72)]
            means = np.maximum(center.mean(axis=(0, 1)), 10.0)
            gains = np.clip(means.mean() / means, 0.78, 1.30).astype(np.float32).reshape((1, 1, 3))

            self.width = w
            self.height = h
            self.wb_gains = gains
            self.ref_hp_min = hp_min
            self.ref_hp_max = hp_max
            self.ref_grad_dil = ref_grad_dil
            self._mtime = mtime
            self.ready = True
            return True

    def analyze(self, pil_rgb: Image.Image) -> dict:
        """Detect empty hopper vs foreground object, apply white-balance, and extract square-padded ROI."""
        w, h = pil_rgb.size
        if not self.refresh_if_needed() or w < 320 or h < 240:
            return {
                "active": False,
                "empty": False,
                "fg_ratio": 1.0,
                "roi_box": None,
                "full_wb": pil_rgb,
                "roi_wb": pil_rgb,
                "fg_mask": None,
            }
        if abs((w / h) - (self.width / self.height)) > 0.15:
            return {
                "active": False,
                "empty": False,
                "fg_ratio": 1.0,
                "roi_box": None,
                "full_wb": pil_rgb,
                "roi_wb": pil_rgb,
                "fg_mask": None,
            }

        work = pil_rgb.resize((self.width, self.height), Image.Resampling.BILINEAR) if (w, h) != (self.width, self.height) else pil_rgb
        _, hp, grad, _ = _compute_hp_and_grad(work)
        over = np.maximum(0.0, hp - (self.ref_hp_max + 0.09))
        under = np.maximum(0.0, (self.ref_hp_min - 0.09) - hp)
        hp_diff = np.max(over + under, axis=2)[1:-1, 1:-1]
        new_edge = np.maximum(0.0, grad - self.ref_grad_dil)
        fg = (hp_diff > 0.0) | (new_edge > 12.0)
        fg_ratio = float(fg.mean())

        arr_wb = np.clip(np.asarray(work, dtype=np.float32) * self.wb_gains, 0, 255).astype(np.uint8)
        full_wb = Image.fromarray(arr_wb)

        if fg_ratio < EMPTY_FG_THRESHOLD:
            return {
                "active": True,
                "empty": True,
                "fg_ratio": round(fg_ratio, 4),
                "roi_box": None,
                "full_wb": full_wb,
                "roi_wb": full_wb,
                "fg_mask": None,
            }

        ys, xs = np.where(fg)
        x0 = int(np.percentile(xs, 3)) + 1
        x1 = int(np.percentile(xs, 97)) + 1
        y0 = int(np.percentile(ys, 3)) + 1
        y1 = int(np.percentile(ys, 97)) + 1

        # Pad by 16% and expand toward square aspect ratio (min 160px side)
        bw = max(160, int((x1 - x0) * 1.32))
        bh = max(160, int((y1 - y0) * 1.32))
        side = min(max(bw, bh), min(self.width, self.height))
        cx = (x0 + x1) // 2
        cy = (y0 + y1) // 2
        rx0 = max(0, min(self.width - side, cx - side // 2))
        ry0 = max(0, min(self.height - side, cy - side // 2))
        rx1 = min(self.width, rx0 + side)
        ry1 = min(self.height, ry0 + side)

        roi_wb = full_wb.crop((rx0, ry0, rx1, ry1))
        full_fg = np.pad(fg, ((1, 1), (1, 1)), mode="edge")
        return {
            "active": True,
            "empty": False,
            "fg_ratio": round(fg_ratio, 4),
            "roi_box": [int(rx0), int(ry0), int(rx1), int(ry1)],
            "full_wb": full_wb,
            "roi_wb": roi_wb,
            "fg_mask": full_fg,
        }


class BackboneEmbedder:
    """Fast TFLite feature extractor (1024 GAP + 256 ReLU6 + 5 base probabilities)."""

    def __init__(self, tflite_path: Path = BACKBONE_TFLITE_PATH) -> None:
        import tensorflow as tf

        path = ensure_backbone_tflite(tflite_path)
        self._lock = threading.Lock()
        self.interpreter = tf.lite.Interpreter(model_path=str(path), num_threads=4)
        self.interpreter.allocate_tensors()
        self.inp = self.interpreter.get_input_details()[0]
        self.out = self.interpreter.get_output_details()[0]

    def _run_192(self, pil_rgb: Image.Image) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        arr = np.asarray(pil_rgb.resize((SIZE, SIZE), Image.Resampling.BILINEAR), dtype=np.float32)
        tensor = (arr / 127.5 - 1.0)[None]
        with self._lock:
            self.interpreter.set_tensor(self.inp["index"], tensor)
            self.interpreter.invoke()
            vec = self.interpreter.get_tensor(self.out["index"])[0].astype(np.float32).copy()
        return vec[:1024], vec[1024:1280], vec[1280:1285]

    def embed_pair(
        self,
        full_wb: Image.Image,
        roi_wb: Image.Image,
        fg_mask: np.ndarray | None = None,
    ) -> tuple[np.ndarray, np.ndarray]:
        gap_roi, relu_roi, prob_roi = self._run_192(roi_wb)
        if roi_wb is full_wb:
            gap_full, relu_full, prob_full = gap_roi, relu_roi, prob_roi
        else:
            gap_full, relu_full, prob_full = self._run_192(full_wb)

        gap_mix = _l2(0.65 * _l2(gap_roi) + 0.35 * _l2(gap_full))
        relu_mix = _l2(0.65 * _l2(relu_roi) + 0.35 * _l2(relu_full))
        cstats = _fg_color_stats(np.asarray(full_wb, dtype=np.uint8), fg_mask)
        feat = _l2(np.concatenate([gap_mix, 0.50 * relu_mix, 0.25 * cstats]).astype(np.float32))
        base_probs = 0.60 * prob_roi + 0.40 * prob_full
        base_probs = np.maximum(base_probs, 1e-6)
        base_probs = base_probs / base_probs.sum()
        return feat, base_probs


def _augment_real_pil(img: Image.Image) -> list[Image.Image]:
    """Deterministic real-image views (no synthetic rendering)."""
    w, h = img.size
    views = [
        img,
        ImageOps.mirror(img),
        img.rotate(8, resample=Image.Resampling.BILINEAR, fillcolor=(225, 215, 215)),
        img.rotate(-8, resample=Image.Resampling.BILINEAR, fillcolor=(225, 215, 215)),
        img.crop((int(w * 0.06), int(h * 0.06), int(w * 0.94), int(h * 0.94))).resize((w, h), Image.Resampling.BILINEAR),
    ]
    bright = Image.fromarray(np.clip(np.asarray(img, dtype=np.float32) * 1.07, 0, 255).astype(np.uint8))
    views.append(bright)
    return views


def collect_hopper_labeled_samples(since_date: str = "2026-12-13") -> list[tuple[Path, str, str]]:
    """Collect labeled real hopper photos (excludes old Oct/Dec-02 desk photos)."""
    samples: list[tuple[Path, str, str]] = []
    if TRIALS_DB_PATH.is_file():
        conn = sqlite3.connect(str(TRIALS_DB_PATH))
        rows = conn.execute(
            "SELECT id, expected, recorded_at FROM trials "
            "WHERE expected IN ('glass','metal','plastic','paper','other') AND recorded_at >= ? "
            "ORDER BY recorded_at ASC",
            (since_date,),
        ).fetchall()
        conn.close()
        for tid, exp, _ in rows:
            p = TRIALS_DIR / f"{tid}.jpg"
            if p.is_file():
                samples.append((p, exp, "hopper"))
    if USER_SAMPLES_DIR.is_dir():
        for cat in LABELS:
            cdir = USER_SAMPLES_DIR / cat
            if not cdir.is_dir():
                continue
            for p in sorted(cdir.iterdir()):
                if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"):
                    samples.append((p, cat, "user_photo"))
    return samples


def train_hopper_model(since_date: str = "2026-12-13", anchors_per_class: int = 25) -> dict:
    """Train the fast 15-second hybrid hopper head on real hopper photos + light real anchors."""
    from sklearn.linear_model import LogisticRegression

    t0 = time.perf_counter()
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    embedder = BackboneEmbedder()
    empty_cache = EmptyReferenceCache()
    empty_cache.refresh_if_needed()

    hopper_samples = collect_hopper_labeled_samples(since_date=since_date)
    hopper_counts = {c: sum(1 for _, cat, src in hopper_samples if cat == c and src == "hopper") for c in LABELS}
    user_counts = {c: sum(1 for _, cat, src in hopper_samples if cat == c and src == "user_photo") for c in LABELS}

    X_list: list[np.ndarray] = []
    y_list: list[int] = []
    w_list: list[float] = []
    proto_X: list[np.ndarray] = []
    proto_y: list[int] = []

    for img_path, cat, src in hopper_samples:
        cls_idx = LABELS.index(cat)
        with Image.open(img_path) as raw:
            pil = ImageOps.exif_transpose(raw).convert("RGB")
        if src == "hopper":
            info = empty_cache.analyze(pil)
            base_full, base_roi, fg_mask = info["full_wb"], info["roi_wb"], info["fg_mask"]
            feat0, _ = embedder.embed_pair(base_full, base_roi, fg_mask)
            proto_X.append(feat0)
            proto_y.append(cls_idx)
            X_list.append(feat0)
            y_list.append(cls_idx)
            w_list.append(1.25)
            for aug_full, aug_roi in zip(_augment_real_pil(base_full)[1:], _augment_real_pil(base_roi)[1:]):
                f_aug, _ = embedder.embed_pair(aug_full, aug_roi, None)
                X_list.append(f_aug)
                y_list.append(cls_idx)
                w_list.append(1.0)
        else:
            feat0, _ = embedder.embed_pair(pil, pil, None)
            proto_X.append(feat0)
            proto_y.append(cls_idx)
            for aug in _augment_real_pil(pil)[:4]:
                f_aug, _ = embedder.embed_pair(aug, aug, None)
                X_list.append(f_aug)
                y_list.append(cls_idx)
                w_list.append(0.55)

    # Real public anchor images keep classes with 0 hopper photos functional without crushing hopper labels
    rng = np.random.default_rng(42)
    anchor_total = 0
    if MANIFEST_PATH.is_file() and anchors_per_class > 0:
        with MANIFEST_PATH.open(encoding="utf-8-sig") as f:
            by_cat: dict[str, list[str]] = {c: [] for c in LABELS}
            for r in csv.DictReader(f):
                if r["split"] == "train" and r["category"] in by_cat:
                    by_cat[r["category"]].append(r["image_path"])
        for cat in LABELS:
            cls_idx = LABELS.index(cat)
            paths = by_cat[cat]
            if not paths:
                continue
            chosen = rng.choice(len(paths), min(anchors_per_class, len(paths)), replace=False)
            # Lower anchor weight when a class already has real hopper photos; keep modest weight if 0 hopper photos
            has_hopper = (hopper_counts[cat] + user_counts[cat]) >= 2
            anchor_w = 0.12 if has_hopper else 0.45
            for idx in chosen:
                ap = ROOT / paths[int(idx)]
                if not ap.is_file():
                    continue
                with Image.open(ap) as raw:
                    pil = ImageOps.exif_transpose(raw).convert("RGB")
                feat, _ = embedder.embed_pair(pil, pil, None)
                X_list.append(feat)
                y_list.append(cls_idx)
                w_list.append(anchor_w)
                anchor_total += 1

    if len(set(y_list)) < 5:
        raise RuntimeError(f"Eğitim için 5 sınıfın tamamında en az 1 örnek gereklidir (bulunan: {set(y_list)}).")

    X = np.stack(X_list).astype(np.float32)
    y = np.array(y_list, dtype=np.int32)
    sample_w = np.array(w_list, dtype=np.float32)

    clf = LogisticRegression(C=4.5, max_iter=500, class_weight="balanced", random_state=42)
    clf.fit(X, y, sample_weight=sample_w)

    proto_X_arr = np.stack(proto_X).astype(np.float32) if proto_X else np.zeros((0, X.shape[1]), dtype=np.float32)
    proto_y_arr = np.array(proto_y, dtype=np.int32)

    hopper_eval_acc = None
    if len(proto_y_arr) > 0:
        logits = proto_X_arr @ clf.coef_.T + clf.intercept_
        hopper_eval_acc = round(float((logits.argmax(axis=1) == proto_y_arr).mean()), 4)

    np.savez_compressed(
        HEAD_NPZ_PATH,
        coef=clf.coef_.astype(np.float32),
        intercept=clf.intercept_.astype(np.float32),
        proto_X=proto_X_arr,
        proto_y=proto_y_arr,
    )

    elapsed = round(time.perf_counter() - t0, 2)
    meta = {
        "model_version": "btu-hopper-hybrid-v7",
        "trained_at": datetime.now(timezone.utc).isoformat(),
        "since_date": since_date,
        "hopper_counts": hopper_counts,
        "user_photo_counts": user_counts,
        "total_hopper_photos": int(sum(hopper_counts.values()) + sum(user_counts.values())),
        "anchor_images": anchor_total,
        "hopper_fit_accuracy": hopper_eval_acc,
        "training_seconds": elapsed,
        "empty_reference_ready": EMPTY_REF_PATH.is_file(),
    }
    HEAD_META_PATH.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return meta


def get_hopper_status(since_date: str = "2026-12-13") -> dict:
    samples = collect_hopper_labeled_samples(since_date=since_date)
    counts = {c: sum(1 for _, cat, _ in samples if cat == c) for c in LABELS}
    head_meta = json.loads(HEAD_META_PATH.read_text(encoding="utf-8")) if HEAD_META_PATH.is_file() else None
    empty_meta = json.loads(EMPTY_META_PATH.read_text(encoding="utf-8")) if EMPTY_META_PATH.is_file() else None
    return {
        "ready": HEAD_NPZ_PATH.is_file(),
        "empty_ref_ready": EMPTY_REF_PATH.is_file(),
        "empty_meta": empty_meta,
        "head_meta": head_meta,
        "available_hopper_counts": counts,
        "available_hopper_total": sum(counts.values()),
    }


class HopperEngine:
    """Hot-reloading runtime engine for empty-hopper gating, ROI focus, and hybrid classification."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.empty_cache = EmptyReferenceCache()
        self._embedder: BackboneEmbedder | None = None
        self._head_mtime: float = -1.0
        self._coef: np.ndarray | None = None
        self._intercept: np.ndarray | None = None
        self._proto_X: np.ndarray | None = None
        self._proto_y: np.ndarray | None = None
        self._model_version: str = "btu-hopper-hybrid-v7"

    def _ensure_loaded(self) -> bool:
        self.empty_cache.refresh_if_needed()
        if not HEAD_NPZ_PATH.is_file():
            return False
        mtime = HEAD_NPZ_PATH.stat().st_mtime
        if self._coef is not None and mtime == self._head_mtime:
            return True
        with self._lock:
            if self._embedder is None:
                self._embedder = BackboneEmbedder()
            data = np.load(HEAD_NPZ_PATH)
            self._coef = data["coef"].astype(np.float32)
            self._intercept = data["intercept"].astype(np.float32)
            self._proto_X = data["proto_X"].astype(np.float32)
            self._proto_y = data["proto_y"].astype(np.int32)
            if HEAD_META_PATH.is_file():
                try:
                    self._model_version = json.loads(HEAD_META_PATH.read_text(encoding="utf-8")).get(
                        "model_version", "btu-hopper-hybrid-v7"
                    )
                except Exception:
                    pass
            self._head_mtime = mtime
            return True

    def predict(self, path_or_file) -> dict | None:
        t0 = time.perf_counter()
        head_ready = self._ensure_loaded()
        if not head_ready and not self.empty_cache.ready:
            return None

        with Image.open(path_or_file) as raw:
            pil = ImageOps.exif_transpose(raw).convert("RGB")

        frame_info = self.empty_cache.analyze(pil)
        if frame_info["active"] and frame_info["empty"]:
            dur = (time.perf_counter() - t0) * 1000.0
            # Keep category valid for legacy callers, mark hopper_empty=True & decision='empty'
            return {
                "source": "hopper_hybrid_engine",
                "model_version": self._model_version,
                "category": "other",
                "label": "Hazne Boş",
                "score": 0.0,
                "decision": "empty",
                "hopper_engine": True,
                "hopper_empty": True,
                "hopper_uncertain": False,
                "hopper_fg_ratio": frame_info["fg_ratio"],
                "hopper_roi_box": None,
                "scores": {lbl: 0.0 for lbl in LABELS},
                "inference_ms_pc": round(dur, 2),
                "inference_variant": "hybrid_roi_float32",
                "device_validated": False,
            }

        if not head_ready or self._embedder is None or self._coef is None or self._intercept is None:
            return None

        feat, base_probs = self._embedder.embed_pair(
            frame_info["full_wb"], frame_info["roi_wb"], frame_info["fg_mask"]
        )
        logits = feat @ self._coef.T + self._intercept
        logits = logits - logits.max()
        p_lr = np.exp(logits)
        p_lr = p_lr / p_lr.sum()

        # Blend cosine-prototype similarity for classes that have real hopper prototypes
        if self._proto_X is not None and len(self._proto_X) > 0:
            sims = self._proto_X @ feat
            proto_logits = np.zeros(5, dtype=np.float32)
            has_proto = np.zeros(5, dtype=bool)
            for cls_idx in range(5):
                c_sims = sims[self._proto_y == cls_idx]
                if len(c_sims) > 0:
                    top_k = np.sort(c_sims)[-min(3, len(c_sims)) :]
                    proto_logits[cls_idx] = float(top_k.mean())
                    has_proto[cls_idx] = True
            # Fill classes without hopper prototypes with neutral median similarity so softmax stays balanced
            if has_proto.any():
                neutral = float(np.median(proto_logits[has_proto])) - 0.04
                proto_logits[~has_proto] = neutral
                scaled = 14.0 * (proto_logits - proto_logits.max())
                p_knn = np.exp(scaled)
                p_knn = p_knn / p_knn.sum()
                probs = 0.65 * p_lr + 0.25 * p_knn + 0.10 * base_probs
            else:
                probs = 0.80 * p_lr + 0.20 * base_probs
        else:
            probs = 0.80 * p_lr + 0.20 * base_probs

        probs = probs / probs.sum()
        order = np.argsort(probs)[::-1]
        top_idx = int(order[0])
        second_idx = int(order[1])
        top_score = float(probs[top_idx])
        margin = top_score - float(probs[second_idx])
        uncertain = (top_score < UNCERTAIN_MIN_SCORE) or (margin < UNCERTAIN_MARGIN and top_score < 0.34)
        cat = LABELS[top_idx]
        dur = (time.perf_counter() - t0) * 1000.0

        return {
            "source": "hopper_hybrid_engine",
            "model_version": self._model_version,
            "category": cat,
            "label": LABELS_TR[cat],
            "score": top_score,
            "decision": "uncertain" if uncertain else "candidate",
            "hopper_engine": True,
            "hopper_empty": False,
            "hopper_uncertain": bool(uncertain),
            "hopper_fg_ratio": frame_info["fg_ratio"],
            "hopper_roi_box": frame_info["roi_box"],
            "scores": {lbl: float(probs[i]) for i, lbl in enumerate(LABELS)},
            "inference_ms_pc": round(dur, 2),
            "inference_variant": "hybrid_roi_float32",
            "device_validated": False,
        }


_GLOBAL_ENGINE: HopperEngine | None = None
_GLOBAL_LOCK = threading.Lock()


def get_global_hopper_engine() -> HopperEngine:
    global _GLOBAL_ENGINE
    if _GLOBAL_ENGINE is None:
        with _GLOBAL_LOCK:
            if _GLOBAL_ENGINE is None:
                _GLOBAL_ENGINE = HopperEngine()
    return _GLOBAL_ENGINE


def main() -> None:
    parser = argparse.ArgumentParser(description="BTU Hopper Vision Engine CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ref = sub.add_parser("set-empty", help="Save an empty hopper image as background reference")
    p_ref.add_argument("image", type=Path)

    p_tr = sub.add_parser("train", help="Train 15-second hybrid hopper model")
    p_tr.add_argument("--since", default="2026-12-13")
    p_tr.add_argument("--anchors", type=int, default=25)

    sub.add_parser("status", help="Show hopper engine status")

    p_pr = sub.add_parser("predict", help="Run hopper prediction on an image")
    p_pr.add_argument("image", type=Path)

    args = parser.parse_args()
    if args.cmd == "set-empty":
        print(json.dumps(save_empty_reference(args.image), ensure_ascii=False, indent=2))
    elif args.cmd == "train":
        print(json.dumps(train_hopper_model(since_date=args.since, anchors_per_class=args.anchors), ensure_ascii=False, indent=2))
    elif args.cmd == "status":
        print(json.dumps(get_hopper_status(), ensure_ascii=False, indent=2))
    elif args.cmd == "predict":
        print(json.dumps(get_global_hopper_engine().predict(args.image), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
