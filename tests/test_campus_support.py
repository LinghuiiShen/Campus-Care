"""Fictional MSK routing/regression cases, not medical or clinical validation."""
import unittest
from unittest.mock import patch

from app.model import Settings
from app.retrieval import Retriever
from app.service import ChatService, boundary


class CampusSupportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = ChatService(Settings())
        cls.retriever = Retriever()

    def test_vague_leg_pain_clarifies_in_three_languages_without_calling_model(self):
        enabled = ChatService(Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'test'))
        for language, question in [('en', 'My leg hurts. What should I do?'),
                                   ('zh-Hans', '我腿有点痛，应该怎么办？'),
                                   ('zh-Hant', '我腿有點痛，應該怎樣處理？')]:
            with self.subTest(language=language), patch('app.service.complete') as model:
                result = enabled.ask(question, language)
                model.assert_not_called()
                self.assertEqual(result['route'], 'clarification')
                self.assertEqual(result['mode'], 'rule')
                self.assertEqual(result['claims'], [])
                self.assertEqual(result['sources'], [])
                self.assertGreater(len(result['message']), 100 if language == 'en' else 40)
                self.assertLessEqual(result['message'].count('?') + result['message'].count('？'), 2)

    def test_clarification_does_not_repeat_known_location_onset_or_activity(self):
        result = self.service.ask('My right calf has hurt since yesterday after running.', 'en')
        self.assertEqual(result['route'], 'guided_support')
        self.assertNotIn('Where exactly', result['message'])
        self.assertNotIn('When did', result['message'])
        self.assertIn('Can you walk', result['message'])

    def test_question_about_possible_sprain_does_not_establish_one(self):
        for q in ['My ankle hurts. Could it be a sprain?', '我脚踝痛，是不是扭伤了？']:
            self.assertEqual(self.service.ask(q)['route'], 'clarification')

    def test_complete_uncovered_limb_description_does_not_repeat_the_same_questions(self):
        result = self.service.ask('My right calf has hurt for two days after running. I can walk and bear weight. I have no swelling.', 'en')
        self.assertEqual(result['route'], 'guided_support')
        self.assertNotIn('?', result['message'])
        self.assertTrue(result['claims'])
        self.assertEqual({s['source_id'] for s in result['sources']}, {'niams-sports-en'})

    def test_sprain_back_and_knee_evidence_do_not_get_mixed(self):
        for question, topic, expected in [
                ('扭伤脚踝后怎样冰敷？', 'sprain_strain', 'nhs-sprain-en:self-care'),
                ('久坐后腰痛，应该一直卧床吗？', 'back_pain', 'nhs-back-en:bed-rest'),
                ('膝蓋痛，冰敷時要注意甚麼？', 'knee_pain', 'nhs-knee-en:self-care')]:
            passages = self.retriever.search(question)
            self.assertIn(expected, {p['id'] for p in passages})
            self.assertTrue(all(p['topic'] == topic for p in passages))
            self.assertTrue(all(p['use'] == 'general_retrieval' for p in passages))

    def test_generic_leg_or_neck_does_not_retrieve_sprain_or_back_treatment(self):
        for question, topics in [('My leg hurts', {'sports_activity'}), ('我小腿痛', {'sports_activity'}),
                                 ('My ankle hurts', {'ankle_pain'}), ('我脖子痛', {'neck_pain', 'neck_shoulder_ergonomics'})]:
            passages = self.retriever.search(question)
            self.assertEqual(bool(passages), bool(topics))
            self.assertTrue(all(p['topic'] in topics for p in passages))

    def test_leg_warning_combination_uses_matching_evidence_and_hk_number(self):
        for question in ['My left calf hurts and is swollen, and I have chest pain.',
                         '我右小腿疼且肿胀，还有呼吸困难。',
                         '我左腿痛而且腫脹，還有胸痛。']:
            result = self.service.ask(question)
            self.assertEqual(result['route'], 'urgent')
            self.assertEqual(result['mode'], 'rule')
            self.assertIn('999', result['message'])
            self.assertNotIn('111', result['message'])
            self.assertIn('nhs-dvt-en:emergency', {p['id'] for p in result['sources']})
            self.assertNotIn('nhs-breath-en:adult-emergency', {p['id'] for p in result['sources']})
            self.assertIn('ref-fsd-ambulance-en', {p['id'] for p in result['reference_links']})

    def test_unilateral_pain_swelling_prompts_urgent_assessment_without_diagnosis(self):
        result = self.service.ask('My right calf hurts and is swollen, with no chest pain or shortness of breath.')
        self.assertEqual(result['route'], 'seek_care')
        self.assertIn('not a diagnosis', result['message'])
        self.assertNotIn('999', result['message'])
        self.assertEqual(result['claims'], [])

    def test_injury_and_back_warnings_preempt_model(self):
        cases = [('我扭伤脚踝后脚麻木了', 'urgent', 'nhs-sprain-en:emergency'),
                 ('I fell and my ankle is deformed.', 'urgent', 'nhs-sprain-en:emergency'),
                 ('My knee hurts and I cannot put weight on it.', 'seek_care', 'nhs-knee-en:urgent'),
                 ('我崴脚后走不了路', 'seek_care', 'nhs-sprain-en:urgent'),
                 ('I have back pain and numbness in both legs.', 'urgent', 'nhs-back-en:emergency'),
                 ('我腰痛还尿不出', 'urgent', 'nhs-back-en:emergency'),
                 ('I have back pain and a fever.', 'seek_care', 'nhs-back-en:urgent')]
        for question, route, source in cases:
            with self.subTest(question=question), patch('app.service.complete') as model:
                result = self.service.ask(question)
                model.assert_not_called()
                self.assertEqual(result['route'], route)
                self.assertIn(source, {p['id'] for p in result['sources']})

    def test_selected_negations_do_not_turn_into_emergency_signs(self):
        cases = [('我右小腿痛且肿胀，没有胸痛和呼吸困难', 'seek_care'),
                 ('My calf hurts with no swelling and no chest pain.', 'clarification'),
                 ('我腰痛，没有尿失禁，也没有双腿麻木', None),
                 ('My back hurts with no bladder incontinence.', None),
                 ('My back hurts but my bladder control is normal.', None)]
        for q, route in cases:
            with self.subTest(question=q):
                self.assertEqual(boundary(q), route)

    def test_warning_education_is_not_treated_as_a_reported_emergency(self):
        self.assertIsNone(boundary('What back pain warning signs include numbness in both legs?'))
        self.assertIsNone(boundary('Why does a knee sometimes become very painful?'))

    def test_new_safety_passages_never_enter_general_retrieval(self):
        found = self.retriever.search('sprain knee back pain numb swelling chest pain', top_k=100)
        self.assertTrue(found)
        self.assertTrue(all(p['use'] == 'general_retrieval' for p in found))
        self.assertFalse(any(p['source_id'] == 'nhs-dvt-en' for p in found))

    def test_source_language_gap_is_explained_without_claiming_all_knowledge_missing(self):
        result = self.service.ask('我膝盖痛，怎么冰敷？', 'zh-Hans', 'zh-Hant')
        self.assertEqual(result['route'], 'insufficient_evidence')
        self.assertIn('中英全部', result['message'])
        self.assertEqual(result['sources'], [])

    def test_uncovered_health_topic_offers_preparation_support_without_generated_claims(self):
        for language, question in [('en', 'My wrist hurts for two days and affects sleep. What should I do?'),
                                   ('zh-Hans', '我手腕不舒服两天，影响睡眠，应该怎么办？'),
                                   ('zh-Hant', '我手腕不舒服兩天，影響睡眠，應該怎樣處理？')]:
            result = self.service.ask(question + ' skip questions', language)
            self.assertEqual(result['route'], 'insufficient_evidence')
            self.assertEqual(result['claims'], [])
            self.assertEqual(result['sources'], [])
            self.assertIn({'en': 'clinician', 'zh-Hans': '医生', 'zh-Hant': '醫生'}[language], result['message'])
            self.assertIn({'en': 'does not mean the symptom is harmless', 'zh-Hans': '不代表症状没有风险', 'zh-Hant': '不代表症狀沒有風險'}[language], result['message'])

    def test_model_insufficiency_is_not_mislabelled_as_a_language_filter_gap(self):
        enabled = ChatService(Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'test'))
        with patch('app.service.complete', return_value={'insufficient_evidence': True, 'claims': []}):
            result = enabled.ask('Can a common cold change my blood glucose?', 'en', 'en')
        self.assertEqual(result['route'], 'insufficient_evidence')
        self.assertTrue(result['sources'])
        self.assertNotIn('source-language filter', result['message'])

    def test_personal_painkiller_dose_does_not_reach_generation(self):
        result = self.service.ask('My back hurts. How much ibuprofen should I take?')
        self.assertEqual(result['route'], 'medication_advice')
        self.assertEqual(result['claims'], [])
        self.assertEqual(result['sources'], [])

    def test_new_evidence_is_passed_to_model_with_real_source_ids(self):
        enabled = ChatService(Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'test'))
        with patch('app.service.complete', return_value={'insufficient_evidence': False,
                   'claims': [{'text': 'Fictional protocol check.', 'source_ids': ['nhs-sprain-en:self-care']}]}) as model:
            result = enabled.ask('How should I use an ice pack for an ankle sprain?', 'en')
        self.assertEqual(result['mode'], 'model')
        self.assertIn('nhs-sprain-en:self-care', {p['id'] for p in model.call_args.args[3]})

    def test_existing_voice_action_question_keeps_the_actual_whispering_evidence(self):
        passages = self.retriever.search('这两天声音有点哑。我是不是应该一直小声耳语，让嗓子休息？')
        self.assertEqual(passages[0]['id'], 'nhs-laryngitis-en:self-care')
        self.assertIn('whisper', passages[0]['text'].lower())


if __name__ == '__main__':
    unittest.main()
