"""Public, non-secret local service identity for launcher compatibility checks."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def identity(service):
    return {'service': service, 'launcher_protocol': 1, 'project_root': str(ROOT)}
