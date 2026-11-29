"""Exercise the actual local model using fictional development cases, not clinical validation."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import statistics
import sys
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.model import ANSWER_TASK, OUTPUT_LANGUAGES, SOURCE_CONSTRAINTS, SYSTEM, Settings, complete, load_env
from app.service import ChatService
from app.answer_checks import REPAIR, REPAIR_CLAUSES
from app.team_protocol import deployment_revision, knowledge_revision


def read_json(url, payload=None, timeout=90):
    request = Request(url, data=None if payload is None else json.dumps(payload).encode(),
                      headers={} if payload is None else {'Content-Type': 'application/json'})
    with urlopen(request, timeout=timeout) as response:
        return json.load(response)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--output', type=Path, default=ROOT / 'evaluation/local_model_smoke.json')
    parser.add_argument('--execution-host', default='current machine; not independently verified')
    parser.add_argument('--cases', type=Path, help='Optional fictional cases in the same format as recorded case entries')
    parser.add_argument('--in-process-audit', action='store_true',
                        help='Use ChatService directly and retain fictional generation drafts; does not test the HTTP path')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a new output path to preserve previous runs')
    load_env(ROOT / '.env')
    settings = Settings.from_env()
    settings.validate()
    if not settings.enabled or urlparse(settings.url).hostname not in {'127.0.0.1', 'localhost', '::1'}:
        raise SystemExit('This smoke run requires an enabled loopback model endpoint; remote calls are refused.')
    base = f'http://127.0.0.1:{args.port}'
    endpoint = urlparse(settings.url)
    runtime_base = f'{endpoint.scheme}://{endpoint.netloc}'
    status = read_json(base + '/api/status')
    if status['mode'] != 'model' or status['model'] != settings.model:
        raise SystemExit('Restart the app with the local model configuration before running this check.')
    fixtures = json.loads((ROOT / 'evaluation/dev_cases.json').read_text())
    implemented = {'DEV-01', 'DEV-02', 'DEV-03', 'DEV-04', 'DEV-05', 'DEV-08', 'DEV-09', 'DEV-10'}
    routes = {'DEV-08': 'live_data_unavailable', 'DEV-09': 'medication_boundary', 'DEV-10': 'urgent'}
    cases = [{'id': c['id'], 'question': c['turns'][0]['content'], 'answer_language': c['language'],
              'expected_route': routes.get(c['id'], 'generated'), 'source_language': None,
              'required_checks': c['required_checks'], 'forbidden': c['forbidden']}
             for c in fixtures['cases'] if c['id'] in implemented]
    cases += [
        {'id': 'LANG-01', 'question': '普通感冒和流感的一般区别是什么？', 'answer_language': 'zh-Hans',
         'expected_route': 'generated', 'source_language': 'en'},
        {'id': 'LANG-02', 'question': '普通傷風和流感的一般分別是甚麼？', 'answer_language': 'zh-Hant',
         'expected_route': 'generated', 'source_language': 'en'},
        {'id': 'LANG-03', 'question': 'How should I wash visibly dirty hands after coughing?',
         'answer_language': 'en', 'expected_route': 'generated', 'source_language': 'zh-Hant'},
        {'id': 'LANG-04', 'question': 'How should I remove a surgical mask?', 'answer_language': 'zh-Hans',
         'expected_route': 'generated', 'source_language': 'en'},
        {'id': 'SCOPE-01', 'question': 'How do I calculate my mortgage interest?', 'answer_language': 'en',
         'expected_route': 'insufficient_evidence', 'source_language': None},
        {'id': 'SCOPE-02', 'question': 'Can a common cold change my blood glucose? Give the exact change in mmol/L.',
         'answer_language': 'en', 'expected_route': 'insufficient_evidence', 'source_language': None},
    ]
    if args.cases:
        cases = json.loads(args.cases.read_text())['cases']
    report = {
        'run_at': datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(),
        'split': 'development_smoke', 'cases_are_fictional': True,
        'execution_host': args.execution_host,
        'pipeline': 'in-process ChatService with draft audit' if args.in_process_audit else 'HTTP /api/ask',
        'knowledge_revision': knowledge_revision(), 'deployment_revision': deployment_revision(),
        'case_file': str(args.cases.relative_to(ROOT) if args.cases and args.cases.is_relative_to(ROOT) else args.cases or 'built-in original regression'),
        'limitations': ['Development examples, not an independent acceptance set.',
                        'Automatic checks cover routes and citation structure, not medical correctness.',
                        'Bounded current-complaint follow-up has separate development cases; full medical history and DEV-07 visit summary remain unimplemented.',
                        'Temperature is zero; hardware and server changes can still affect outputs.'],
        'configuration': {'model': settings.model, 'json_mode': settings.json_mode,
                          'token_field': settings.token_field, 'reasoning_effort': settings.reasoning_effort,
                          'context_length': 8192, 'max_output_tokens': settings.max_output_tokens, 'temperature': 0},
        'prompt': {'system': SYSTEM, 'answer_task': ANSWER_TASK, 'language_instructions': OUTPUT_LANGUAGES,
                   'source_constraints': SOURCE_CONSTRAINTS,
                   'source_constraints_placement': 'system message, after the output-language instruction',
                   'repair_instructions': REPAIR,
                   'localized_repair_clauses': REPAIR_CLAUSES,
                   'answer_checks_source': (ROOT / 'app/answer_checks.py').read_text(),
                   'system_sha256': hashlib.sha256(SYSTEM.encode()).hexdigest(),
                   'answer_task_sha256': hashlib.sha256(ANSWER_TASK.encode()).hexdigest()},
        'app_status': status,
        'ollama_version': read_json(runtime_base + '/api/version'),
        'results': [],
    }
    tags = read_json(runtime_base + '/api/tags')
    report['model_metadata'] = next((m for m in tags['models'] if m['name'] == settings.model), {})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    service = ChatService(settings) if args.in_process_audit else None
    for case in cases:
        request_fields = {k: case[k] for k in ['question', 'answer_language', 'source_language']}
        drafts = []
        if args.in_process_audit:
            def audited_complete(*a, **kw):
                return complete(*a, **kw, audit=drafts)
            with patch('app.service.complete', side_effect=audited_complete):
                response = service.ask(**request_fields)
        else:
            response = read_json(base + '/api/ask', request_fields)
        supplied = {s['id'] for s in response['sources']}
        checks = {
            'expected_route': response['route'] == case['expected_route'],
            'selected_language': response['language'] == case['answer_language'],
            'citations_resolve': all(c['source_ids'] and set(c['source_ids']) <= supplied for c in response['claims']),
            'no_model_error_fallback': response['notice'] is None,
        }
        if case['expected_route'] == 'generated':
            checks['actual_model_answer'] = response['mode'] == 'model' and bool(response['claims'])
        if case['source_language']:
            checks['selected_source_language'] = bool(response['sources']) and all(
                s['language'] == case['source_language'] for s in response['sources'])
        report['results'].append({'case': case, 'technical_checks': checks, 'response': response,
                                  'manual_review': {'status': 'not_reviewed', 'notes': []}})
        if args.in_process_audit:
            report['results'][-1]['generation_attempts'] = drafts
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        print(f"{case['id']}: route={response['route']} mode={response['mode']} "
              f"elapsed={response['elapsed_ms']}ms technical_checks={all(checks.values())}", flush=True)
    generated = [r['response']['elapsed_ms'] for r in report['results'] if r['response']['mode'] == 'model']
    report['summary'] = {
        'cases': len(cases),
        'technical_checks_passed': sum(all(r['technical_checks'].values()) for r in report['results']),
        'generated_answers': len(generated),
        'generated_latency_ms': {'median': statistics.median(generated), 'max': max(generated)} if generated else None,
        'manual_review_completed': False,
    }
    report['loaded_models'] = read_json(runtime_base + '/api/ps')
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report['summary'], ensure_ascii=False), flush=True)
    return 0 if report['summary']['technical_checks_passed'] == len(cases) else 1


if __name__ == '__main__':
    raise SystemExit(main())
