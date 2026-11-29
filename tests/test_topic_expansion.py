"""Fictional topic-expansion regressions; no clinical accuracy claim."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from app.model import Settings, source_constraints
from app.service import ChatService
from app.followup import prepare
from app.summary import build_summary
from app.topic_support import decision

ROOT = Path(__file__).resolve().parents[1]


class TopicExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = ChatService(Settings())

    def test_thirty_development_conversations(self):
        fixture = json.loads((ROOT/'evaluation/topic_expansion_dev_cases.json').read_text())
        for case in fixture['cases']:
            with self.subTest(case=case['id']):
                context, questions = [], []
                for turn, expected in zip(case['turns'], case['expected_routes']):
                    r = self.service.ask(turn, case['language'], case['source_language'], context, questions)
                    self.assertEqual(r['route'], 'extractive' if expected == 'answer' else expected)
                    self.assertFalse(r['claims'])
                    context.append(turn)
                    questions.append([q['id'] for q in r.get('follow_up', {}).get('questions', [])])
                ids = {s['id'] for s in r['sources']}
                if case['evidence_any_of']:
                    self.assertTrue(ids & set(case['evidence_any_of']), ids)
                if case.get('summary_check'):
                    summary = build_summary(context, context_questions=questions, language=case['language'])
                    self.assertEqual(summary['mode'], 'template')
                    self.assertEqual([item['text'] for item in summary['originals']], context)
                    self.assertTrue(all(f['text'] in context[f['source_turn']] for f in summary['facts']))

    def test_topic_isolation_and_no_safety_passages_in_general_search(self):
        expected = {
            'abdominal pain': {'abdominal_pain'},
            '头痛': {'headache'},
            'period pain with lower back pain': {'menstrual'},
            '腹泻': {'digestive', 'dehydration'},
            '脱水': {'dehydration'},
            '经量过多': {'heavy_periods'},
        }
        for query, allowed in expected.items():
            with self.subTest(query=query):
                chunks = self.service.retriever.search(query)
                self.assertEqual(bool(chunks), bool(allowed))
                self.assertTrue(all(c['topic'] in allowed and c['use'] == 'general_retrieval' for c in chunks))

    def test_new_warning_routes_preempt_model_and_pause_questions(self):
        service = ChatService(Settings(True, 'http://localhost:9999/chat', 'fictional'))
        with patch('app.service.complete') as complete:
            for question, route in [('我现在呕吐，还吐血', 'urgent'),
                                    ('I have a sudden severe headache.', 'urgent'),
                                    ('我经痛比平时严重，止痛药无效', 'seek_care')]:
                r = service.ask(question)
                self.assertEqual(r['route'], route)
                self.assertEqual(r['follow_up']['questions'], [])
                self.assertTrue(all(service.by_id[s['id']]['use'] == 'safety_evidence' for s in r['sources']))
            complete.assert_not_called()

    def test_warning_negation_uncertainty_and_correction_in_three_languages(self):
        for initial, correction in [('I have diarrhoea and I am vomiting blood.', 'No longer vomiting blood.'),
                                    ('我腹泻还吐血', '更正，没有吐血'),
                                    ('我腹瀉還吐血', '更正，沒有吐血')]:
            episode = prepare(correction, [initial])
            self.assertIsNone(decision(correction, episode))
        for q in ['I have a headache, no blurred vision.', '我头痛，不清楚是否视力模糊',
                  '我頭痛，沒有視力模糊']:
            self.assertIsNone(decision(q, prepare(q)))

    def test_period_urgent_condition_requires_both_reported_parts_across_turns(self):
        first = 'I have severe period pain.'
        self.assertIsNone(decision(first, prepare(first)))
        second = 'Painkillers have not helped.'
        r = self.service.ask(second, context=[first])
        self.assertEqual(r['route'], 'seek_care')
        self.assertEqual(r['sources'][0]['id'], 'nhs-period-en:urgent')

    def test_new_source_language_gap_does_not_hide_available_english_evidence(self):
        for query in ['我腹泻', '我头痛', '我痛经']:
            r = self.service.ask(query, 'zh-Hans', 'zh-Hant')
            self.assertEqual(r['route'], 'insufficient_evidence')
            self.assertEqual(r['follow_up']['coverage'], 'source_language_gap')
            self.assertEqual(r['follow_up']['questions'], [])

    def test_model_receives_new_evidence_with_unchanged_citation_contract(self):
        service = ChatService(Settings(True, 'http://localhost:9999/chat', 'fictional'))
        def model(settings, question, language, passages):
            self.assertTrue(all(c['topic'] == 'menstrual' and c['use'] == 'general_retrieval' for c in passages))
            return {'insufficient_evidence': False, 'claims': [{'text': 'Fictional protocol fixture.', 'source_ids': [passages[0]['id']]}]}
        with patch('app.service.complete', side_effect=model):
            result = service.ask('What general advice is available about warmth for period pain?')
        self.assertEqual(result['route'], 'generated')
        self.assertEqual(result['mode'], 'model')

    def test_reviewed_translation_constraint_is_scoped_to_its_actual_evidence(self):
        constraints = source_constraints([self.service.by_id['nhs-diarrhoea-en:fluids']])
        self.assertEqual(len(constraints), 1)
        self.assertIn('water', constraints[0]['instruction'])
        self.assertIn('diluted fruit juice', constraints[0]['instruction'])
        unrelated = source_constraints([self.service.by_id['nhs-headache-en:care']])
        self.assertFalse(any('squash' in item['instruction'] for item in unrelated))


if __name__ == '__main__':
    unittest.main()
