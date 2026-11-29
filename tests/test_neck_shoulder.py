"""Fictional neck/shoulder routing and source handoff, not clinical validation."""
from dataclasses import replace
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from app.followup import prepare
from app.model import Settings, source_constraints
from app.retrieval import Retriever
from app.service import ChatService
from scripts.prepare_knowledge import extract

CONFIG = Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'fictional',
                  intake_review_enabled=True, dialogue_policy_enabled=True)
CASES = [
    ('zh-Hans', '我用电脑久了脖子酸痛', 'neck'),
    ('zh-Hant', '我用電腦久了脖子酸痛', 'neck'),
    ('en', 'My neck hurts after working at my computer.', 'neck'),
    ('zh-Hans', '我的肩膀酸痛，坐电脑前很久', 'shoulder'),
    ('zh-Hant', '我的肩膊酸痛，坐電腦前很久', 'shoulder'),
    ('en', 'My shoulder hurts after working at my computer.', 'shoulder'),
    ('zh-Hans', '我落枕了', 'neck'),
    ('zh-Hant', '我頸部僵硬很痛', 'neck'),
    ('en', 'I have a stiff neck.', 'neck'),
]

class NeckShoulderTests(unittest.TestCase):
    def setUp(self):
        self.r = Retriever()
        self.s = ChatService(Settings(), self.r)

    def test_three_language_personal_handoff_has_practical_sources(self):
        for language, question, topic in CASES:
            with self.subTest(question=question):
                episode = prepare(question)
                self.assertEqual(episode.topic, topic)
                passages = self.s.complaint_passages(episode, question, None)
                self.assertIn('hse-dse-posture-en:workstation', {p['id'] for p in passages})
                self.assertTrue(all(p['use'] == 'general_retrieval' for p in passages))
                self.assertFalse(any(p['topic'] in {'back_pain', 'sprain_strain', 'neck_injury', 'shoulder_injury'} for p in passages))

    def test_independent_queries_have_relevant_sources_and_no_safety(self):
        for q, topics in [('脖子疼怎么调整电脑位置？', {'neck_pain', 'neck_shoulder_ergonomics'}),
                          ('How should I set up a laptop to reduce neck strain?', {'neck_pain', 'neck_shoulder_ergonomics'}),
                          ('肩膀酸痛一般怎样处理？', {'shoulder_pain', 'neck_shoulder_ergonomics'})]:
            passages = self.r.search(q)
            self.assertTrue(passages)
            self.assertTrue(all(p['topic'] in topics and p['use'] == 'general_retrieval' for p in passages))

    def test_model_handoff_and_local_priority_with_fictional_generation(self):
        plan = {'patches': [], 'dialogue': {'action': 'answer', 'question_ids': [], 'reason': 'enough_context'}}
        def mock_answer(settings, question, language, passages):
            return {'insufficient_evidence': False, 'claims': [{'text': 'Fictional test response.', 'source_ids': [passages[0]['id']]}]}
        s = ChatService(replace(CONFIG, web_search_provider='deepseek', web_search_key='fictional'))
        with patch('app.intake_review.propose', return_value=plan), patch('app.service.complete', side_effect=mock_answer), patch('app.web_search.WebSearch.search') as search:
            for language, question, _ in CASES:
                answer = s.ask(question, answer_language=language)
                self.assertEqual(answer['route'], 'generated')
                self.assertEqual(answer['follow_up']['coverage'], 'indexed_topic')
        search.assert_not_called()

    def test_injury_warning_priority_preempts_all_model_work(self):
        cases = [('我摔倒后脖子痛，手臂无力', 'seek_care', 'nhs-whiplash-en:urgent'),
                 ('我跌倒後頸痛，手臂無力', 'seek_care', 'nhs-whiplash-en:urgent'),
                 ('I fell and hurt my neck, my arms are weak.', 'seek_care', 'nhs-whiplash-en:urgent'),
                 ('我摔倒后肩膀痛', 'urgent', 'nhs-shoulder-injury-en:emergency'),
                 ('我跌倒後肩膊痛，手臂抬不起來', 'urgent', 'nhs-shoulder-injury-en:emergency'),
                 ('My shoulder hurts after a fall.', 'urgent', 'nhs-shoulder-injury-en:emergency')]
        with patch('app.service.complete') as generation, patch('app.intake_review.propose') as intake, patch('app.web_search.WebSearch.search') as search:
            for q, route, source in cases:
                with self.subTest(q=q):
                    a = ChatService(CONFIG).ask(q)
                    self.assertEqual(a['route'], route)
                    self.assertEqual([p['id'] for p in a['sources']], [source])
                    self.assertEqual(a['follow_up']['questions'], [])
        generation.assert_not_called(); intake.assert_not_called(); search.assert_not_called()

    def test_negation_unknown_and_later_correction_are_not_positive(self):
        for q in ['我脖子痛，没有受伤，没有麻木', '我肩膀痛，没有受伤',
                  'My shoulder hurts, no injury.', '我脖子痛，不知道有没有受伤，不知道有没有麻木']:
            with self.subTest(q=q):
                self.assertNotIn(self.s.ask(q)['route'], {'urgent', 'seek_care'})
        a = self.s.ask('我摔倒后脖子痛，手臂无力')
        b = self.s.ask('说错了，没有无力，也没有麻木', context=a['follow_up']['turns'], context_questions=a['follow_up']['question_history'])
        self.assertNotIn(b['route'], {'urgent', 'seek_care'})

    def test_cross_turn_warning_and_new_question_reset(self):
        a = self.s.ask('我脖子痛，昨天摔倒了')
        b = self.s.ask('现在手臂无力', context=a['follow_up']['turns'], context_questions=a['follow_up']['question_history'])
        self.assertEqual(b['route'], 'seek_care')
        c = self.s.ask('我肩膀酸痛，没有受伤')
        self.assertNotIn(c['route'], {'urgent', 'seek_care'})
        self.assertEqual(c['follow_up']['turns'], ['我肩膀酸痛，没有受伤'])

    def test_injury_and_sports_do_not_receive_workstation_as_treatment(self):
        for q in ['我脖子痛，昨天摔倒了', '我的肩膀打羽毛球时痛', 'My neck hurts after sports.']:
            ps = self.s.complaint_passages(prepare(q), q, None)
            self.assertFalse(any(p['id'].startswith('hse-') for p in ps))
            self.assertIn('niams-sports-en:painful-activity', {p['id'] for p in ps})

    def test_denied_exercise_does_not_establish_sports_context(self):
        q = '我脖子痛，没有运动，没有受伤'
        ps = self.s.complaint_passages(prepare(q), q, None)
        self.assertFalse(any(p['id'].startswith('niams-') for p in ps))

    def test_answered_duration_is_not_prompted_again(self):
        a = self.s.ask('我脖子酸痛')
        b = self.s.ask('两天了，没有受伤', context=a['follow_up']['turns'], context_questions=a['follow_up']['question_history'])
        self.assertNotIn('duration', [q['id'] for q in b['follow_up']['questions']])
        self.assertEqual(next(f['text'] for f in b['follow_up']['reported'] if f['id'] == 'duration'), '两天')
        self.assertLessEqual(len(b['follow_up']['questions']), 2)

    def test_source_filter_explains_gap_without_invented_translation(self):
        for language, q, _ in CASES:
            a = self.s.ask(q, answer_language=language, source_language='zh-Hant')
            self.assertEqual(a['route'], 'insufficient_evidence')
            self.assertEqual(a['follow_up']['coverage'], 'source_language_gap')
            self.assertFalse(a['claims']); self.assertFalse(a['sources'])
            self.assertFalse(a['follow_up']['questions'])

    def test_source_conditions_are_keyed_only_to_present_ids(self):
        ids = ['hse-dse-posture-en:laptop', 'nlm-shoulder-en:assessment']
        ps = [self.s.by_id[i] for i in ids]
        constraints = source_constraints(ps)
        self.assertEqual({i for c in constraints for i in c['source_ids']}, set(ids))
        self.assertIn('separate keyboard/mouse', ' '.join(c['instruction'] for c in constraints))
        self.assertIn('do not say every person needs a scan', ' '.join(c['instruction'] for c in constraints))

    def test_date_drift_fails_extraction_instead_of_relabelling(self):
        root = Path(__file__).resolve().parents[1]
        sources = json.loads((root / 'knowledge/sources.json').read_text())['sources']
        for id in ['hse-dse-posture-en', 'nlm-neck-en', 'nlm-shoulder-en']:
            s = next(s for s in sources if s['id'] == id)
            with self.assertRaises(ValueError):
                extract({**s, 'updated': '2000-01-01'}, (root / 'knowledge/raw' / (id + '.html')).read_bytes())

if __name__ == '__main__':
    unittest.main()
