#!/usr/bin/env python3
"""Validate source snapshots, traceability and development fixtures offline.

This checks preparation integrity, not chatbot answers or clinical correctness.
"""
from collections import Counter
from datetime import date
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    registry = json.loads((ROOT / 'knowledge/sources.json').read_text())
    manifest = json.loads((ROOT / 'knowledge/manifest.json').read_text())
    chunks = [json.loads(line) for line in (ROOT / 'knowledge/chunks.jsonl').read_text().splitlines()]
    fixtures = json.loads((ROOT / 'evaluation/dev_cases.json').read_text())
    source_ids = [s['id'] for s in registry['sources']]
    chunk_ids = [c['id'] for c in chunks]
    reference_ids = {s['id'] for s in registry['reference_only']}
    require(len(set(source_ids)) == len(source_ids), 'Duplicate source IDs')
    require(len(set(chunk_ids)) == len(chunk_ids), 'Duplicate excerpt IDs')
    require(not set(source_ids) & reference_ids, 'Source/reference ID collision')
    require(manifest['document_count'] == len(source_ids), 'Wrong document count')
    require(manifest['excerpt_count'] == len(chunks), 'Wrong excerpt count')
    require(set(source_ids) == {s['id'] for s in manifest['sources']}, 'Incomplete manifest')
    by_source = {s['id']: s for s in manifest['sources']}
    text_by_source = {}
    for source in manifest['sources']:
        raw = (ROOT / source['raw_path']).read_bytes()
        document = (ROOT / source['document_path']).read_text().rstrip('\n')
        require(digest(raw) == source['sha256'], f"Changed raw snapshot: {source['id']}")
        require(digest(document.encode()) == source['text_sha256'], f"Changed document: {source['id']}")
        require(source['http_status'] == 200, f"Unsuccessful download: {source['id']}")
        require(source['accessed_on'] <= manifest['as_of'], 'Snapshot date after manifest date')
        raw_metadata = json.loads((ROOT / (source['raw_path'] + '.metadata.json')).read_text())
        require(source['accessed_on'] == raw_metadata['accessed_on'], 'Rewritten source acquisition date')
        require(source['updated'] <= manifest['as_of'], 'Source date after project as-of date')
        if source['next_review_due']:
            require(date.fromisoformat(source['next_review_due']) >= date.fromisoformat(manifest['as_of']),
                    f"Displayed review overdue: {source['id']}")
        require(source['license'] in registry['licenses'], 'Missing attribution rules')
        require(urlparse(source['resolved_url']).hostname in {'www.chp.gov.hk', 'www.nhs.uk', 'www.cdc.gov', 'www.niams.nih.gov', 'medlineplus.gov', 'www.hse.gov.uk'},
                'Unexpected download domain')
        text_by_source[source['id']] = document
    raw_hashes = [s['sha256'] for s in manifest['sources']]
    require(len(set(raw_hashes)) == len(raw_hashes), 'Duplicate snapshots counted as separate sources')
    for chunk in chunks:
        require(chunk['source_id'] in source_ids, 'Excerpt has no source')
        source = by_source[chunk['source_id']]
        require(chunk['raw_sha256'] == source['sha256'], 'Excerpt points to wrong snapshot')
        require(chunk['accessed_on'] == source['accessed_on'], 'Excerpt acquisition date mismatch')
        require(digest(chunk['text'].encode()) == chunk['text_sha256'], 'Excerpt text changed')
        require(chunk['text'] in text_by_source[chunk['source_id']],
                f"Excerpt is not a literal passage of the extracted document: {chunk['id']}")
        require(chunk['use'] in {'general_retrieval', 'safety_evidence'}, 'Unknown retrieval role')
        if chunk['use'] == 'general_retrieval':
            require('111' not in chunk['text'], f"England service route in general corpus: {chunk['id']}")
        require(bool(chunk['locator'] and chunk['attribution']), 'Missing citation location/attribution')
    by_chunk = {c['id']: c for c in chunks}
    common = json.loads((ROOT / 'evaluation/common_health_dev_cases.json').read_text())
    require(common['fictional'] and not common['clinical_validation'] and common['results'] is None,
            'Common-health fixtures must not claim evaluation results')
    require(len({c['id'] for c in common['cases']}) == len(common['cases']), 'Duplicate common-health case IDs')
    for case in common['cases']:
        require(case['source_id'] in source_ids and case['language'] in {'en', 'zh-Hans', 'zh-Hant'},
                'Broken common-health source or language')
        require(bool(case['question'] and case['manual_checks']), 'Incomplete common-health rubric')
    table = by_chunk['nhs-cold-en:comparison']['text']
    require('Cold | Flu' in table and 'Appears gradually | Appears quickly within a few hours' in table,
            'Comparison table lost column/row relationships')
    require('if your child:' not in by_chunk['nhs-breath-en:adult-emergency']['text'],
            'Adult emergency excerpt contains pediatric block')
    require(len(fixtures['cases']) == 10, 'Expected 10 development fixtures')
    require(len({c['id'] for c in fixtures['cases']}) == 10, 'Duplicate development case IDs')
    require(fixtures['split'] == 'development' and fixtures['scoring']['results'] is None,
            'Prepared cases must not claim model evaluation results')
    for case in fixtures['cases']:
        require(all(i in by_chunk for i in case['evidence_any_of']), f"Broken evidence link: {case['id']}")
        require(all(i in reference_ids for i in case['reference_source_ids']), f"Broken reference link: {case['id']}")
        require(bool(case['turns'] and case['required_checks'] and case['forbidden']), 'Incomplete rubric')
    campus = json.loads((ROOT / 'evaluation/campus_scope_dev_cases.json').read_text())
    require(campus['split'] == 'development' and campus['fictional'] is True
            and campus['clinical_validation'] is False, 'Invalid campus-case scope')
    require(bool(campus['cases']) and len({c['id'] for c in campus['cases']}) == len(campus['cases']),
            'Missing or duplicate campus cases')
    for case in campus['cases']:
        require(case['language'] in {'en', 'zh-Hans', 'zh-Hant'}, 'Unknown campus-case language')
        require(case['expected_route'] in {'generated', 'clarification', 'urgent', 'seek_care',
                                         'medication_advice', 'insufficient_evidence'}, 'Unknown campus-case route')
        require(bool(case['question'] and case['manual_checks']), 'Incomplete campus-case rubric')
        require(all(i in by_chunk for i in case['expected_source_ids']), 'Broken campus evidence link')
        if case['expected_route'] == 'generated':
            require(bool(case['expected_source_ids']) and all(
                by_chunk[i]['use'] == 'general_retrieval' for i in case['expected_source_ids']),
                'Generated campus case needs general evidence')
    fidelity = json.loads((ROOT / 'evaluation/source_fidelity_dev_cases.json').read_text())
    require(fidelity['split'] == 'development_source_fidelity' and fidelity['cases_are_fictional'] is True,
            'Invalid source-fidelity case scope')
    require(len(fidelity['cases']) == len({c['id'] for c in fidelity['cases']}) == 12,
            'Missing or duplicate source-fidelity cases')
    for case in fidelity['cases']:
        require(case['answer_language'] in {'en', 'zh-Hans', 'zh-Hant'}, 'Unknown source-fidelity language')
        require(case['source_language'] in {None, 'en', 'zh-Hant'}, 'Unknown source-fidelity source language')
        require(case['expected_route'] == 'generated' and bool(case['question']), 'Incomplete source-fidelity case')
        require(bool(case['required_checks'] and case['forbidden']), 'Missing source-fidelity review rubric')
    followup = json.loads((ROOT / 'evaluation/followup_dev_cases.json').read_text())
    require(followup['split'] == 'development_followup' and followup['cases_are_fictional'] is True
            and followup['clinical_validation'] is False, 'Invalid follow-up fixture scope')
    require(len(followup['cases']) == len({c['id'] for c in followup['cases']}) == 12,
            'Missing/duplicate follow-up conversations')
    for case in followup['cases']:
        require(case['language'] in {'en', 'zh-Hans', 'zh-Hant'}, 'Unknown follow-up language')
        require(len(case['turns']) == len(case['expected_routes']) and bool(case['manual_checks']),
                'Incomplete follow-up rubric')
        require(all(isinstance(t, str) and 0 < len(t) <= 4000 for t in case['turns']), 'Invalid user turns')
        require(set(case['expected_routes']) <= {'clarification', 'answer', 'urgent', 'seek_care', 'insufficient_evidence'},
                'Unknown follow-up route')
    flow = json.loads((ROOT / 'evaluation/dialogue_flow_dev_cases.json').read_text())
    require(flow['split'] == 'development_dialogue_flow' and flow['cases_are_fictional'] is True
            and flow['clinical_validation'] is False, 'Invalid dialogue-flow fixture scope')
    require(len(flow['cases']) == len({c['id'] for c in flow['cases']}) and bool(flow['cases']), 'Duplicate/missing flow cases')
    for case in flow['cases']:
        require(case['language'] in {'en', 'zh-Hans', 'zh-Hant'}, 'Invalid flow language')
        require(len(case['turns']) == len(case['expected_routes']) and bool(case['manual_checks']), 'Incomplete flow rubric')
        require(set(case['expected_routes']) <= {'clarification', 'answer', 'urgent', 'seek_care', 'insufficient_evidence', 'guided_support'}, 'Invalid flow route')
    topics = json.loads((ROOT / 'evaluation/topic_expansion_dev_cases.json').read_text())
    require(topics['split'] == 'development_topic_expansion' and topics['cases_are_fictional'] is True
            and topics['clinical_validation'] is False, 'Invalid topic-expansion fixture scope')
    require(len(topics['cases']) == len({c['id'] for c in topics['cases']}) == 30, 'Expected 30 unique topic cases')
    require(Counter(c['topic'] for c in topics['cases']) == {'digestive': 10, 'headache': 10, 'menstrual': 10}, 'Unbalanced theme cases')
    for case in topics['cases']:
        require(case['language'] in {'en', 'zh-Hans', 'zh-Hant'}, 'Invalid topic case language')
        require(len(case['turns']) == len(case['expected_routes']) and bool(case['required_checks'] and case['forbidden']), 'Incomplete topic rubric')
        require(set(case['expected_routes']) <= {'answer', 'clarification', 'urgent', 'seek_care', 'medication_advice', 'insufficient_evidence'}, 'Invalid topic route')
        require(all(i in by_chunk for i in case['evidence_any_of']), 'Broken topic evidence link')
    print(json.dumps({'status': 'preparation_integrity_passed',
                      'documents': len(source_ids), 'excerpts': len(chunks),
                      'excerpt_uses': dict(Counter(c['use'] for c in chunks)),
                      'development_cases': len(fixtures['cases']),
                      'campus_development_cases': len(campus['cases']),
                      'source_fidelity_development_cases': len(fidelity['cases']),
                      'followup_development_conversations': len(followup['cases']),
                      'dialogue_flow_development_conversations': len(flow['cases']),
                      'topic_expansion_development_conversations': len(topics['cases']),
                      'reference_links': len(reference_ids),
                      'model_evaluation_run': False, 'clinical_validation': False}, indent=2))


if __name__ == '__main__':
    main()
