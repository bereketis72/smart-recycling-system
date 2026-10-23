"""Summarise existing labelled camera trials without USB, inference or training.

Counts describe saved trials, not independent objects or deployment accuracy.
No photos, identifiers, labels or predictions are changed.
"""
import argparse
import json
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLASSES = ('glass', 'metal', 'plastic', 'paper', 'other')


def review(database):
    counts = Counter()
    matrix = {label: {predicted: 0 for predicted in CLASSES} for label in CLASSES}
    high_score_errors = Counter()
    groups = {}
    label_coverage = Counter()
    with closing(sqlite3.connect(database.resolve().as_uri() + '?mode=ro', uri=True)) as connection:
        for expected, source, encoded in connection.execute('SELECT expected, source, prediction FROM trials'):
            counts['all_saved_trials'] += 1
            if source != 'usb_camera':
                counts['excluded_non_usb'] += 1
                continue
            counts['usb_trials'] += 1
            if expected not in CLASSES:
                counts['usb_without_known_label'] += 1
                continue
            try:
                result = json.loads(encoded)
                category = result['category']
                score = float(result['score'])
                if category not in CLASSES or not 0 <= score <= 1:
                    raise ValueError('Invalid prediction')
            except (ValueError, TypeError, KeyError):
                counts['invalid_labelled_predictions'] += 1
                continue
            counts['labelled_usb_trials'] += 1
            label_coverage[expected] += 1
            group_key = (str(result.get('model_version','unknown')),str(result.get('capture_flash','unknown')))
            group = groups.setdefault(group_key,Counter())
            group['trials'] += 1
            group['label_matches' if category==expected else 'label_mismatches'] += 1
            matrix[expected][category] += 1
            if category == expected:
                counts['label_matches'] += 1
            else:
                counts['label_mismatches'] += 1
                if score >= 0.8:
                    counts['mismatches_score_at_least_0_8'] += 1
                    high_score_errors[f'{expected}->{category}'] += 1
    return {
        'scope': 'historical_saved_camera_trials_only',
        'independent_objects_verified': False,
        'hardware_used': False,
        'source': 'usb_camera only; non-USB fixtures excluded',
        'limitations': [
            'Repeated frames of the same object are not independent samples.',
            'Camera firmware, lighting, flash and model versions may differ between trials.',
            'Expected labels are user entries and have not all been independently reviewed.',
            'The table is a diagnostic count, not a validated material accuracy estimate.',
        ],
        'counts': dict(counts),
        'labelled_trial_matrix': matrix,
        'high_score_error_pairs': dict(high_score_errors),
        'label_coverage': {label:label_coverage[label] for label in CLASSES},
        'labelled_groups': [dict(model_version=model,flash=flash,counts=dict(totals)) for (model,flash),totals in sorted(groups.items())],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--database', type=Path, default=ROOT/'data/camera_trials/trials.sqlite3')
    parser.add_argument('--output', type=Path, default=ROOT/'data/camera_review/summary.json')
    args = parser.parse_args()
    result = review(args.database)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'counts': result['counts'], 'high_score_error_pairs': result['high_score_error_pairs']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
