"""Finish an isolated long-running training job with diagnostics, never deployment."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
STATE=ROOT/'data/training_v7/job_state.json'
LOG=ROOT/'data/training_v7/train.log'
CANDIDATE=ROOT/'ml/artifacts_retrained_v7'


def state(phase,**details):
    payload={'phase':phase,'updated_at':datetime.now(timezone.utc).isoformat(),
             'candidate':'ml/artifacts_retrained_v7','activated':False,**details}
    temp=STATE.with_suffix('.partial')
    temp.write_text(json.dumps(payload,indent=2),encoding='utf8');temp.replace(STATE)


def main():
    state('training')
    deadline=time.monotonic()+3*3600
    while time.monotonic()<deadline:
        log=LOG.read_text(encoding='utf8',errors='replace') if LOG.exists() else ''
        if 'Traceback (most recent call last)' in log:
            state('failed',reason='Training traceback; inspect train.log')
            return 1
        if '\nRESULT ' in log and (CANDIDATE/'evaluation.json').is_file():break
        time.sleep(10)
    else:
        state('failed',reason='Training not complete within monitoring window')
        return 1
    state('evaluating')
    result=subprocess.run([sys.executable,'-m','scripts.evaluate_hopper_candidate',
                           '--candidate',str(CANDIDATE)],cwd=ROOT,capture_output=True,text=True,
                          encoding='utf8',errors='replace',timeout=300)
    (STATE.parent/'hopper_evaluation.log').write_text(result.stdout+result.stderr,encoding='utf8')
    if result.returncode:
        state('failed',reason='Diagnostic evaluation failed; inspect hopper_evaluation.log')
        return result.returncode
    trained=json.loads((CANDIDATE/'evaluation.json').read_text())
    diag=json.loads((STATE.parent/'hopper_comparison.json').read_text())
    state('complete',public_test=trained['test_int8'],public_validation=trained['validation_int8'],
          hopper_diagnostic=diag['summary'],requires_review=True)
    print(json.dumps({'phase':'complete','activated':False,'hopper':diag['summary']},indent=2))
    return 0


if __name__=='__main__':raise SystemExit(main())
