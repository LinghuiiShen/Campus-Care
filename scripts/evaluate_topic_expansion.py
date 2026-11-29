"""Offline route/retrieval evaluation of fictional development cases, no LLM."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.model import Settings
from app.service import ChatService


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Optional local JSON report; no production conversations are used.')
    args = parser.parse_args()
    fixture = json.loads((ROOT/'evaluation/topic_expansion_dev_cases.json').read_text(encoding='utf-8'))
    service, rows = ChatService(Settings()), []
    for case in fixture['cases']:
        context, history, turns = [], [], []
        for question, expected in zip(case['turns'], case['expected_routes']):
            response = service.ask(question, case['language'], case['source_language'], context, history)
            route = 'extractive' if expected == 'answer' else expected
            turns.append({'question': question, 'expected_route': route, 'actual_route': response['route'],
                          'passed': response['route'] == route})
            context.append(question)
            history.append([q['id'] for q in response.get('follow_up', {}).get('questions', [])])
        ids = {s['id'] for s in response['sources']}
        evidence_passed = not case['evidence_any_of'] or bool(ids & set(case['evidence_any_of']))
        rows.append({'id': case['id'], 'turns': turns, 'source_ids': sorted(ids),
                     'evidence_passed': evidence_passed,
                     'passed': evidence_passed and all(t['passed'] for t in turns)})
    report = {'scope': 'fictional targeted development; offline routes and retrieval only',
              'model_generation_run': False, 'clinical_validation': False,
              'conversations': len(rows), 'turns': sum(len(r['turns']) for r in rows),
              'passed': sum(r['passed'] for r in rows), 'cases': rows}
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k != 'cases'}, indent=2))
    if report['passed'] != report['conversations']:
        for row in rows:
            if not row['passed']:
                print(json.dumps(row, ensure_ascii=False))
        raise SystemExit(1)


if __name__ == '__main__':
    main()
