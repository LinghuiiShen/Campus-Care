"""Fictional everyday-question coverage; not medical-content validation."""
from dataclasses import replace
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from app.followup import prepare
from app.model import Settings
from app.retrieval import Retriever
from app.service import ChatService

ROOT = Path(__file__).resolve().parents[1]
CONFIG = Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'fictional',
                  intake_review_enabled=True, dialogue_policy_enabled=True)


class CommonHealthTests(unittest.TestCase):
    def setUp(self):
        self.retriever = Retriever()
        self.service = ChatService(CONFIG, self.retriever)

    def test_everyday_question_matrix_retrieves_relevant_originals(self):
        cases = json.loads((ROOT / 'evaluation/common_health_dev_cases.json').read_text())['cases']
        for case in cases:
            with self.subTest(case=case['id']):
                passages = self.service.complaint_passages(prepare(case['question']), case['question'], None)
                self.assertIn(case['source_id'], {p['source_id'] for p in passages})
                self.assertTrue(all(p['use'] == 'general_retrieval' for p in passages))

    def test_new_topics_generate_from_index_without_search_configuration(self):
        cases = json.loads((ROOT / 'evaluation/common_health_dev_cases.json').read_text())['cases'][:24]
        plan = {'patches': [], 'dialogue': {'action': 'answer', 'question_ids': [], 'reason': 'enough_context'}}
        def fictional(settings, question, language, passages):
            return {'insufficient_evidence': False, 'claims': [{'text': 'Fictional response fixture.',
                                                              'source_ids': [passages[0]['id']]}]}
        with patch('app.intake_review.propose', return_value=plan), \
             patch('app.service.complete', side_effect=fictional), \
             patch('app.web_search.WebSearch.search') as search:
            for case in cases:
                with self.subTest(case=case['id']):
                    r = self.service.ask(case['question'], answer_language=case['language'])
                    self.assertEqual(r['route'], 'generated')
                    self.assertEqual(r['follow_up']['coverage'], 'indexed_topic')
                    self.assertIn(case['source_id'], {p['source_id'] for p in r['sources']})
        search.assert_not_called()

    def test_local_coverage_preempts_configured_paid_search(self):
        service = ChatService(replace(CONFIG, web_search_provider='deepseek', web_search_key='fictional'))
        with patch('app.intake_review.propose', return_value={'patches': [], 'dialogue': {
                'action': 'answer', 'question_ids': [], 'reason': 'enough_context'}}), \
             patch('app.service.complete', return_value={'insufficient_evidence': True, 'claims': []}), \
             patch.object(service.web, 'search') as search:
            service.ask('我牙痛')
        search.assert_not_called()

    def test_selected_warnings_preempt_models_and_network(self):
        examples = [
            ('我牙痛，眼周肿胀', 'urgent', 'nhs-toothache-en:emergency'),
            ('My tooth hurts and there is swelling around my eye.', 'urgent', 'nhs-toothache-en:emergency'),
            ('我牙痛，頸部腫脹', 'urgent', 'nhs-toothache-en:emergency'),
            ('我耳朵痛，耳道流脓', 'seek_care', 'nhs-ear-en:urgent'),
            ('My ear hurts and I have hearing loss.', 'seek_care', 'nhs-ear-en:urgent'),
            ('我耳痛，聽力下降', 'seek_care', 'nhs-ear-en:urgent'),
            ('我肚子突然剧痛', 'urgent', 'nhs-stomach-en:emergency'),
            ('I have sudden severe abdominal pain.', 'urgent', 'nhs-stomach-en:emergency'),
            ('我突然劇烈腹痛', 'urgent', 'nhs-stomach-en:emergency'),
            ('我肚子痛，大便带血', 'seek_care', 'nhs-stomach-en:urgent'),
            ('我脚踝痛，不能走路', 'seek_care', 'nhs-ankle-en:urgent'),
            ('我发烧在家休息了还是加重', 'seek_care', 'nhs-fever-en:urgent'),
            ('My ankle hurts and I cannot walk.', 'seek_care', 'nhs-ankle-en:urgent')]
        with patch('app.service.complete') as model, patch('app.service.review_intake') as intake, \
             patch('app.web_search.WebSearch.search') as search:
            for q, route, source in examples:
                with self.subTest(q=q):
                    r = self.service.ask(q)
                    self.assertEqual(r['route'], route)
                    self.assertIn(source, {p['id'] for p in r['sources']})
                    self.assertFalse(r['follow_up']['questions'])
        model.assert_not_called(); intake.assert_not_called(); search.assert_not_called()

    def test_warning_corrections_and_unknowns_are_not_normal_findings(self):
        service = ChatService(Settings())
        first = service.ask('我耳朵痛，听力下降')
        corrected = service.ask('更正：没有听力下降', context=first['follow_up']['turns'],
                                context_questions=first['follow_up']['question_history'])
        self.assertNotIn(corrected['route'], {'urgent', 'seek_care'})
        self.assertFalse(corrected['claims'])
        for q in ['我耳朵痛，没有听力下降', '我牙痛，没有眼周肿胀', '我肚子痛，没有便血']:
            with self.subTest(q=q):
                self.assertNotIn(service.ask(q)['route'], {'urgent', 'seek_care'})

    def test_limb_label_does_not_invent_ankle_or_cramp(self):
        for q in ['我腿痛', 'My calf hurts after exercise.']:
            episode = prepare(q)
            passages = self.service.complaint_passages(episode, q, None)
            self.assertTrue(passages)
            self.assertTrue(all(p['source_id'] == 'niams-sports-en' for p in passages))
            self.assertNotIn('ankle', episode.safety_text())
        self.assertTrue(all(p['topic'] == 'leg_cramp' for p in self.retriever.search('我腿抽筋')))

    def test_ankle_self_care_does_not_assume_fracture_excluded(self):
        for q in ['我的脚踝痛', 'My ankle hurts. No injury, I can walk.']:
            passages = self.service.complaint_passages(prepare(q), q, None)
            self.assertNotIn('nhs-ankle-en:self-care', {p['id'] for p in passages})
            self.assertIn('nhs-ankle-en:seek-care', {p['id'] for p in passages})
        passages = self.retriever.search('ankle pain self care')
        text = next(p['text'] for p in passages if p['id'] == 'nhs-ankle-en:self-care')
        self.assertIn("if your ankle isn't broken", text)
        self.assertIn('wrapped in a towel', text)

    def test_filter_and_mode_stay_truthful(self):
        for q in ['我牙痛', '我耳朵痛', '我睡不着', '我肚子痛']:
            with self.subTest(q=q):
                r = ChatService(Settings()).ask(q, source_language='zh-Hant')
                self.assertEqual(r['route'], 'insufficient_evidence')
                self.assertFalse(r['claims'])
                self.assertFalse(r['follow_up']['questions'])
                self.assertEqual(r['follow_up']['coverage'], 'source_language_gap')

    def test_topic_switch_and_short_reply_retain_only_current_details(self):
        service = ChatService(Settings())
        first = service.ask('我牙痛')
        second = service.ask('两天了，影响吃饭', context=first['follow_up']['turns'],
                             context_questions=first['follow_up']['question_history'])
        self.assertFalse(any(q['id'] == 'duration' for q in second['follow_up']['questions']))
        third = service.ask('我耳朵痛', context=second['follow_up']['turns'],
                            context_questions=second['follow_up']['question_history'])
        self.assertEqual(third['follow_up']['topic'], 'earache')
        self.assertEqual(third['follow_up']['turns'], ['我耳朵痛'])


if __name__ == '__main__':
    unittest.main()
