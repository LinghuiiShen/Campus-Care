"""Exercise fictional current-complaint conversations through the local HTTP app."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import sys
from zoneinfo import ZoneInfo
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.team_protocol import deployment_revision, knowledge_revision
from scripts.evaluate_local_model import read_json
from app.model import Settings, load_env, SYSTEM, ANSWER_TASK, SOURCE_CONSTRAINTS
from app.intake_review import SYSTEM as INTAKE_SYSTEM
from app.intake_review import PATCH_FIELDS
from app.dialogue import INSTRUCTION as DIALOGUE_INSTRUCTION


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cases', type=Path, default=ROOT / 'evaluation/followup_dev_cases.json')
    parser.add_argument('--execution-host', default='current machine; no independent verification')
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a new path to preserve previous attempts')
    base = f'http://127.0.0.1:{args.port}'
    status = read_json(base + '/api/status')
    if not status['features'].get('symptom_followup'):
        parser.error('Start the matching backend with follow-up support')
    fixture = json.loads(args.cases.read_text())
    if any(not status['features'].get(name) for name in fixture.get('required_features', [])):
        parser.error('The selected cases require their configured model-dialogue features')
    report = {'run_at': datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(),
              'scope': 'Fictional development conversations, not held-out/clinical validation',
              'execution_host': args.execution_host, 'app_status': status,
              'deployment_revision': deployment_revision(), 'knowledge_revision': knowledge_revision(), 'results': []}
    if status['mode'] == 'model':
        load_env(ROOT / '.env')
        settings = Settings.from_env()
        if not settings.enabled or not settings.is_local or settings.model != status['model']:
            parser.error('Real-model evaluation requires the matching enabled loopback model configuration')
        endpoint = urlparse(settings.url)
        runtime = f'{endpoint.scheme}://{endpoint.netloc}'
        report['runtime_version'] = read_json(runtime + '/api/version')
        report['model_metadata'] = next((m for m in read_json(runtime + '/api/tags')['models'] if m['name'] == settings.model), {})
        report['configuration'] = {'model': settings.model, 'reasoning_effort': settings.reasoning_effort,
                                   'temperature': 0, 'max_output_tokens': settings.max_output_tokens,
                                   'intake_review_enabled': settings.intake_review_enabled,
                                   'dialogue_policy_enabled': settings.dialogue_policy_enabled}
        report['prompt'] = {'system': SYSTEM, 'answer_task': ANSWER_TASK,
                            'intake_system': INTAKE_SYSTEM, 'intake_patch_fields': PATCH_FIELDS,
                            'dialogue_instruction': DIALOGUE_INSTRUCTION,
                            'source_constraints': SOURCE_CONSTRAINTS,
                            'answer_checks_source': (ROOT / 'app/answer_checks.py').read_text()}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    for case in fixture['cases']:
        context = []
        context_questions = []
        reviewed_facts = []
        record = {'case': case, 'turns': [], 'manual_review': {'status': 'not_reviewed', 'notes': []}}
        report['results'].append(record)
        for question, expected in zip(case['turns'], case['expected_routes']):
            payload = {'question': question, 'context': context, 'context_questions': context_questions,
                       'answer_language': case['language'], 'source_language': case.get('source_language'),
                       'reviewed_facts': reviewed_facts}
            response = read_json(base + '/api/ask', payload)
            expected = expected if isinstance(expected, list) else [expected]
            allowed = [('generated' if status['mode'] == 'model' else 'extractive') if r == 'answer' else r for r in expected]
            route = response['route']
            f = response.get('follow_up', {})
            supplied = {s['id'] for s in response['sources']}
            checks = {'expected_route': route in allowed,
                      'language': response['language'] == case['language'],
                      'at_most_two_questions': len(f.get('questions', [])) <= 2,
                      'per_field_retry_budget': all(s['asked'] <= 2 for s in f.get('collection_state', [])),
                      'question_history_aligned': len(f.get('question_history', [])) == len(f.get('turns', [])),
                      'no_model_error': response['notice'] is None,
                      'citations_resolve': all(c['source_ids'] and set(c['source_ids']) <= supplied for c in response['claims'])}
            if route == 'generated':
                checks['actual_generation'] = response['mode'] == 'model' and bool(response['claims'])
            if route in {'clarification', 'urgent', 'seek_care', 'insufficient_evidence'}:
                checks['no_generated_claims'] = not response['claims']
            if route == 'guided_support':
                checks['bounded_source_support'] = (response['mode'] == 'rule' and bool(response['claims'])
                    and supplied == {'niams-sports-en:painful-activity', 'niams-sports-en:persistent-symptoms'})
            record['turns'].append({'request': payload, 'response': response, 'technical_checks': checks})
            context = f.get('turns', []) if f.get('active') else []
            context_questions = f.get('question_history', []) if f.get('active') else []
            reviewed_facts = f.get('reviewed_facts', []) if f.get('active') else []
            args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        print(case['id'] + ': checks=' + str(all(all(t['technical_checks'].values()) for t in record['turns'])), flush=True)
    turns = [t for r in report['results'] for t in r['turns']]
    report['summary'] = {'conversations': len(report['results']), 'turns': len(turns),
                         'technical_checks_passed': sum(all(t['technical_checks'].values()) for t in turns),
                         'actual_generations': sum(t['response']['mode'] == 'model' for t in turns),
                         'manual_review_completed': False, 'clinical_validation': False}
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report['summary']))
    return 0 if report['summary']['technical_checks_passed'] == len(turns) else 1


if __name__ == '__main__':
    raise SystemExit(main())
