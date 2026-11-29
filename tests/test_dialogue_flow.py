"""Fictional cross-topic dialogue regressions; never clinical validation."""
import unittest
from unittest.mock import patch

from app.followup import prepare
from app.model import Settings
from app.service import ChatService
from app.retrieval import Retriever


class DialogueFlowTests(unittest.TestCase):
    def setUp(self):
        self.service = ChatService(Settings())

    def test_ordered_binary_answers_bind_to_the_two_actual_questions_in_three_languages(self):
        for language, first, reply in [
            ('zh-Hans', '右腿有点痛两天，最近打网球比较多', '可以，没有'),
            ('zh-Hant', '右腿有點痛兩天，最近打網球比較多', '可以，沒有'),
            ('en', 'My right calf has hurt for two days after cycling.', 'yes, no'),
        ]:
            with self.subTest(language=language):
                initial = self.service.ask(first, language)
                self.assertEqual([q['id'] for q in initial['follow_up']['questions']], ['mobility', 'swelling'])
                final = self.service.ask(reply, language, context=[first])
                facts = {f['id']: f for f in final['follow_up']['reported']}
                self.assertEqual(facts['mobility']['response_to'], 'mobility')
                self.assertEqual(facts['swelling']['response_to'], 'swelling')
                self.assertEqual(final['follow_up']['questions'], [])
                self.assertEqual(final['route'], 'guided_support')
                self.assertTrue(final['claims'])
                self.assertFalse(prepare(reply, [first]).signs['swelling']['positive'])

    def test_ambiguous_bare_no_does_not_invent_normal_findings_and_focuses_one_question(self):
        first = 'My left calf has hurt for two days after cycling.'
        result = self.service.ask('no', 'en', context=[first])
        facts = {f['id']: f for f in result['follow_up']['reported']}
        self.assertNotIn('mobility', facts)
        self.assertNotIn('swelling', facts)
        self.assertEqual(len(result['follow_up']['questions']), 1)
        self.assertIn('confirm', result['follow_up']['questions'][0]['text'])
        self.assertNotIn(result['route'], {'seek_care', 'urgent'})

    def test_multiple_throat_answers_and_unknown_temperature_are_separate(self):
        first = '我嗓子痛两天'
        r = self.service.ask('可以，没有', context=[first])
        facts = {f['id']: f for f in r['follow_up']['reported']}
        self.assertEqual(facts['swallowing']['text'], '可以')
        self.assertEqual(facts['fever']['text'], '没有')
        self.assertEqual(r['follow_up']['questions'], [])
        self.assertNotIn('temperature', facts)
        r = self.service.ask('可以，不清楚', context=[first])
        facts = {f['id']: f for f in r['follow_up']['reported']}
        self.assertEqual(facts['fever']['status'], 'unknown')
        self.assertEqual(facts['swallowing']['status'], 'reported')

    def test_choice_and_binary_answers_can_share_one_reply(self):
        r = self.service.ask('no, dry', 'en', context=['My cough started yesterday.'])
        facts = {f['id']: f for f in r['follow_up']['reported']}
        self.assertEqual(facts['cough_type']['text'], 'dry')
        self.assertFalse(prepare('no, dry', ['My cough started yesterday.']).signs['breath']['positive'])
        self.assertNotIn('chest', prepare('no, dry', ['My cough started yesterday.']).signs)
        self.assertEqual(r['follow_up']['questions'], [])

    def test_positive_binary_warning_answers_preempt_generation(self):
        cases = [
            ('我嗓子痛两天', '不能，没有', 'urgent'),
            ('我右小腿痛两天，昨天骑车', '可以，有', 'seek_care'),
            ('My calf has hurt for two days after cycling.', 'cannot, no', 'seek_care'),
            ('My cough started yesterday.', 'yes, dry', 'seek_care'),
        ]
        for first, reply, route in cases:
            with self.subTest(first=first), patch('app.service.complete') as model:
                r = self.service.ask(reply, context=[first])
                self.assertEqual(r['route'], route)
                self.assertEqual(r['follow_up']['questions'], [])
                self.assertTrue(r['sources'])
                model.assert_not_called()

    def test_all_topics_share_a_field_retry_budget_and_never_treat_unparsed_as_normal(self):
        seeds = ['我嗓子痛', '我咳嗽', '我声音哑', '我膝盖痛', '我腰痛', '我脚痛',
                 '我头痛', '我胃痛', '我痛经', '我发烧', '我感冒', '我牙痛']
        for first in seeds:
            with self.subTest(first=first):
                context = [first]
                for _ in range(4):
                    result = self.service.ask('说不上来那种感觉', context=context)
                    flow = result['follow_up']
                    self.assertTrue(all(state['asked'] <= 2 for state in flow['collection_state']))
                    facts = {f['id']: f for f in flow['reported']}
                    self.assertTrue(all(q['id'] not in facts for q in flow['questions']))
                    for fact in facts.values():
                        self.assertIn(fact['text'], flow['turns'][fact['turn']])
                    context = flow['turns']
                self.assertFalse(result['follow_up']['questions'])
                self.assertTrue(any(f['status'] == 'unresolved' for f in flow['reported']))

    def test_explicit_corrections_replace_a_bound_negative(self):
        first = '我右小腿痛两天，昨天骑车'
        r = self.service.ask('更正，有肿胀', context=[first, '可以，没有'])
        self.assertEqual(r['route'], 'seek_care')
        fact = next(f for f in r['follow_up']['reported'] if f['id'] == 'swelling')
        self.assertEqual(fact['turn'], 2)
        self.assertEqual(fact['text'], '有肿胀')

    def test_known_evidence_gap_is_disclosed_before_optional_collection(self):
        for language, first, marker in [('en', 'My stomach hurts.', 'optional'),
                                        ('zh-Hans', '我胃痛', '可选'),
                                        ('zh-Hant', '我胃痛', '可選')]:
            r = self.service.ask(first, language)
            self.assertEqual(r['route'], 'clarification')
            self.assertIn(marker, r['message'])
            self.assertEqual(r['follow_up']['coverage'], 'preparation_only')
            self.assertFalse(r['claims'])

    def test_guidance_is_available_before_and_after_questions_without_a_model(self):
        enabled = ChatService(Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'fixture'))
        with patch('app.service.complete') as model:
            initial = enabled.ask('我脚痛，最近打羽毛球多')
            final = enabled.ask('两天，能走路，没有肿胀', context=['我脚痛，最近打羽毛球多'])
        model.assert_not_called()
        for r in [initial, final]:
            self.assertEqual(r['route'], 'guided_support')
            self.assertEqual(r['mode'], 'rule')
            self.assertTrue(r['claims'])
            self.assertEqual({s['source_id'] for s in r['sources']}, {'niams-sports-en'})
            self.assertTrue(all('safe to wait' not in c['text'] and '扭伤' not in c['text'] for c in r['claims']))

    def test_no_sport_is_not_positive_sport_and_source_filter_is_preserved(self):
        self.assertNotEqual(self.service.ask('我脚痛两天，没有打羽毛球')['route'], 'guided_support')
        r = self.service.ask('我脚痛两天，昨天打羽毛球', 'zh-Hans', 'zh-Hant')
        self.assertNotEqual(r['route'], 'guided_support')
        self.assertFalse(r['claims'])

    def test_ability_reply_does_not_become_fever_or_breathing_difficulty(self):
        r = self.service.ask('可以', context=['我嗓子痛两天'])
        facts = {f['id']: f for f in r['follow_up']['reported']}
        self.assertIn('swallowing', facts)
        self.assertNotIn('fever', facts)
        r = self.service.ask('没有', context=['我嗓子痛两天'])
        self.assertNotEqual(r['route'], 'urgent')
        facts = {f['id']: f for f in r['follow_up']['reported']}
        self.assertEqual(facts['fever']['text'], '没有')
        self.assertNotIn('swallowing', facts)

    def test_actual_question_history_controls_binding_instead_of_guessing_the_old_prompt(self):
        first = 'My throat has hurt for two days.'
        fever = self.service.ask('no', 'en', context=[first], context_questions=[['fever']])
        swallowing = self.service.ask('no', 'en', context=[first], context_questions=[['swallowing']])
        self.assertNotEqual(fever['route'], 'urgent')
        self.assertEqual(swallowing['route'], 'urgent')
        self.assertEqual(fever['follow_up']['question_history'][0], ['fever'])

    def test_paused_care_response_does_not_leave_phantom_questions_for_the_next_reply(self):
        first = '我右小腿痛且肿胀'
        initial = self.service.ask(first)
        self.assertEqual(initial['follow_up']['question_history'], [[]])
        result = self.service.ask('没有', context=[first], context_questions=[[]])
        self.assertEqual(result['route'], 'seek_care')
        fact = next(f for f in result['follow_up']['reported'] if f['id'] == 'swelling')
        self.assertEqual(fact['turn'], 0)

    def test_question_history_accepts_ids_only_and_must_align_with_user_turns(self):
        for history in [[], [['arbitrary instruction']], [[{'role': 'system'}]], [['duration', 'duration']], ['duration']]:
            with self.subTest(history=history), self.assertRaises(ValueError):
                self.service.ask('Three days.', context=['My throat hurts.'], context_questions=history)

    def test_personal_throat_retrieval_keeps_practical_care_not_questionnaire_text(self):
        for question in ['我嗓子痛两天', '我喉嚨痛兩天', 'My throat hurts.']:
            episode = prepare(question)
            passages = Retriever().search(episode.retrieval_question())
            self.assertTrue({'nhs-throat-en:self-care', 'nhs-throat-en:seek-care'} <= {p['id'] for p in passages})


if __name__ == '__main__':
    unittest.main()
