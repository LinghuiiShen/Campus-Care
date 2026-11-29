"""Run fictional campus-scope cases through an owner-controlled loopback endpoint."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.model import Settings, load_env
from app.team_protocol import deployment_revision, knowledge_revision
from scripts.evaluate_local_model import read_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--execution-host', default='current machine; not independently verified',
                        help='Record the actual compute host, including an authorized SSH-tunnel target')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Use a new output path to preserve previous failures and runs')
    load_env(ROOT / '.env')
    settings = Settings.from_env()
    settings.validate()
    if not settings.enabled or not settings.is_local or urlparse(settings.url).hostname not in {'127.0.0.1', 'localhost', '::1'}:
        parser.error('An enabled local model is required; remote inference is refused')
    base = f'http://127.0.0.1:{args.port}'
    status = read_json(base + '/api/status')
    if status['mode'] != 'model' or status['model'] != settings.model:
        parser.error('Start a fresh local project backend with the selected model')
    fixtures = json.loads((ROOT / 'evaluation/campus_scope_dev_cases.json').read_text())
    report = {'run_at': datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(),
              'scope': 'Fictional development protocol checks, not held-out or clinical validation',
              'configuration': {'model': settings.model, 'reasoning_effort': settings.reasoning_effort,
                                'max_output_tokens': settings.max_output_tokens},
              'execution_host': args.execution_host,
              'knowledge_revision': knowledge_revision(), 'deployment_revision': deployment_revision(),
              'app_status': status, 'results': []}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    for case in fixtures['cases']:
        try:
            result = read_json(base + '/api/ask', {'question': case['question'],
                               'answer_language': case['language'], 'source_language': case['source_language']})
            supplied = {s['id'] for s in result['sources']}
            checks = {'expected_route': result['route'] == case['expected_route'],
                      'language': result['language'] == case['language'],
                      'expected_evidence': set(case['expected_source_ids']) <= supplied,
                      'citations_resolve': all(c['source_ids'] and set(c['source_ids']) <= supplied for c in result['claims']),
                      'no_model_error': result['notice'] is None}
            if case['expected_route'] == 'generated':
                checks['actual_generation'] = result['mode'] == 'model' and bool(result['claims'])
            else:
                checks['no_generated_claims'] = not result['claims'] and result['mode'] != 'model'
            record = {'case': case, 'technical_checks': checks, 'response': result,
                      'manual_review': {'status': 'not_reviewed', 'notes': []}}
        except Exception as exc:
            record = {'case': case, 'technical_checks': {'completed': False},
                      'error_type': type(exc).__name__, 'manual_review': {'status': 'not_reviewed', 'notes': []}}
        report['results'].append(record)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        print(case['id'] + ': technical_checks=' + str(all(record['technical_checks'].values())), flush=True)
    passed = sum(all(r['technical_checks'].values()) for r in report['results'])
    report['summary'] = {'cases': len(report['results']), 'technical_checks_passed': passed,
                         'manual_review_completed': False, 'clinical_validation': False}
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report['summary']))
    return 0 if passed == len(report['results']) else 1


if __name__ == '__main__':
    raise SystemExit(main())
