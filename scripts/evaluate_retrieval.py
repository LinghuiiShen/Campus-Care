#!/usr/bin/env python3
"""Record development-only retrieval checks; never reports medical answer accuracy."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.retrieval import Retriever


def main():
    retriever = Retriever()
    fixtures = json.loads((ROOT / 'evaluation/dev_cases.json').read_text())
    records = []
    for case in fixtures['cases'][:5]:
        query = case['turns'][0]['content']
        found = retriever.search(query)
        records.append({'id': case['id'], 'query': query, 'source_language_filter': None,
                        'retrieved_ids': [p['id'] for p in found], 'expected_any_of': case['evidence_any_of'],
                        'hit_at_3': bool({p['id'] for p in found} & set(case['evidence_any_of']))})
    bilingual = [
        ('BILINGUAL-01', '流感吃抗生素会好得更快吗？', 'en', ['cdc-antibiotics-en:when-needed', 'nhs-flu-en:antibiotics']),
        ('BILINGUAL-02', '声音嘶哑时应该一直耳语吗？', 'en', ['nhs-laryngitis-en:self-care']),
        ('BILINGUAL-03', 'How should I wash visibly dirty hands after coughing?', 'zh-Hant', ['chp-hand-zh:method']),
        ('BILINGUAL-04', 'How do I remove a surgical mask?', 'zh-Hant', ['chp-mask-zh:handling', 'chp-mask-zh:replacement']),
    ]
    for ident, query, language, expected in bilingual:
        found = retriever.search(query, source_language=language)
        records.append({'id': ident, 'query': query, 'source_language_filter': language,
                        'retrieved_ids': [p['id'] for p in found], 'expected_any_of': expected,
                        'hit_at_3': bool({p['id'] for p in found} & set(expected))})
    report = {'scope': 'development_retrieval_smoke_only', 'snapshot_date': '2026-11-10',
              'retriever': 'BM25 with explicit bilingual vocabulary expansion; no embeddings',
              'queries': len(records), 'hits_at_3': sum(r['hit_at_3'] for r in records),
              'records': records, 'remote_model_evaluated': False,
              'medical_answer_accuracy_evaluated': False, 'held_out_test': False,
              'not_evaluated': ['DEV-06 multi-turn state', 'DEV-07 visit summary', 'full clinical QA rubric', 'live model generation']}
    out = ROOT / 'evaluation/retrieval_smoke.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(f"{report['hits_at_3']}/{report['queries']} development queries found an expected passage in top 3.")
    print('This is retrieval coverage on development questions, not answer accuracy or held-out performance.')
    if report['hits_at_3'] != report['queries']:
        sys.exit(1)


if __name__ == '__main__':
    main()
