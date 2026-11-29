"""Fictional multi-turn regressions; not clinical validation."""
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app.followup import prepare, validate_context
from app.model import Settings
from app.server import make_handler
from app.service import ChatService
from pathlib import Path


class FollowupTests(unittest.TestCase):
    def setUp(self):
        self.service = ChatService(Settings())

    def ask(self, q, context=None, language='auto'):
        return self.service.ask(q, language, context=context)

    def test_vague_throat_asks_duration_and_function_in_three_languages_without_model(self):
        enabled = ChatService(Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'fictional'))
        for language, question in [('en', 'My throat hurts.'), ('zh-Hans', '我嗓子有点痛'), ('zh-Hant', '我喉嚨痛')]:
            with self.subTest(language=language), patch('app.service.complete') as model:
                r = enabled.ask(question, language)
                model.assert_not_called()
                self.assertEqual(r['route'], 'clarification')
                self.assertEqual([q['id'] for q in r['follow_up']['questions']], ['duration', 'swallowing'])
                self.assertEqual(r['claims'], [])
                self.assertEqual(r['sources'], [])

    def test_short_answers_keep_complaint_and_do_not_repeat_answered_questions(self):
        first = self.ask('我嗓子痛')
        second = self.ask('三天了', first['follow_up']['turns'])
        self.assertNotIn('duration', [q['id'] for q in second['follow_up']['questions']])
        final = self.ask('能喝水，没有发烧', second['follow_up']['turns'])
        self.assertEqual(final['route'], 'extractive')
        self.assertEqual(final['follow_up']['questions'], [])
        self.assertTrue(final['sources'])
        self.assertTrue(all(s['source_id'] == 'nhs-throat-en' for s in final['sources']))

    def test_unmeasured_temperature_remains_unknown_and_is_not_asked_again(self):
        r = self.ask('没量体温', ['我嗓子痛', '三天了，能喝水'])
        facts = {f['id']: f for f in r['follow_up']['reported']}
        self.assertEqual(facts['temperature']['status'], 'unknown')
        self.assertNotIn('37', facts['temperature']['text'])
        self.assertEqual(r['follow_up']['questions'], [])

    def test_unsure_about_fever_does_not_erase_known_back_complaint_or_invent_other_unknowns(self):
        r = self.ask('不知道有没有发烧', ['我腰痛'])
        self.assertEqual(r['follow_up']['topic'], 'back')
        self.assertEqual(r['route'], 'clarification')
        facts = {f['id']: f for f in r['follow_up']['reported']}
        self.assertEqual(facts['fever']['status'], 'unknown')
        self.assertNotIn('duration', facts)

    def test_scoped_unknown_duration_is_not_asked_again(self):
        r = self.ask('不知道痛了多久，但能喝水', ['我嗓子痛'])
        duration = next(f for f in r['follow_up']['reported'] if f['id'] == 'duration')
        self.assertEqual(duration['status'], 'unknown')
        self.assertNotIn('duration', [q['id'] for q in r['follow_up']['questions']])

    def test_uncertainty_about_cause_does_not_erase_explicit_negative_fever(self):
        r = self.ask('不知道什么原因，但没有发烧', ['我嗓子痛'])
        fever = next(f for f in r['follow_up']['reported'] if f['id'] == 'fever')
        self.assertEqual(fever['status'], 'reported')

    def test_later_duration_correction_replaces_earlier_value(self):
        r = self.ask('说错了，不是两天，是五天', ['我嗓子痛两天'])
        duration = next(f for f in r['follow_up']['reported'] if f['id'] == 'duration')
        self.assertEqual(duration['text'], '五天')
        self.assertEqual(duration['turn'], 1)

    def test_distinct_symptom_onsets_are_not_assigned_to_the_wrong_complaint(self):
        r = self.ask('我嗓子痛两天，昨天开始咳嗽')
        duration = next(f for f in r['follow_up']['reported'] if f['id'] == 'duration')
        self.assertEqual(duration['text'], '两天')

    def test_reported_symptom_is_a_user_quote_not_an_invented_category(self):
        r = self.ask('我小腿痛')
        symptom = next(f for f in r['follow_up']['reported'] if f['id'] == 'symptoms')
        self.assertIn(symptom['text'], '我小腿痛')
        self.assertNotIn('ankle', symptom['text'])

    def test_foot_location_and_sport_are_not_reasked_in_three_languages(self):
        cases = [
            ('zh-Hans', '右脚有点痛，最近三周打网球比较多 我是左撇子', '右侧，可以走路但是有点痛', '右', '脚', '网球'),
            ('zh-Hant', '右腳有點痛，最近三週打網球比較多 我是左撇子', '右側，可以走路但是有點痛', '右', '腳', '網球'),
            ('en', 'My right foot hurts. I have played tennis a lot for three weeks. I am left-handed.', 'On the right. I can walk but it hurts.', 'right', 'foot', 'tennis'),
        ]
        for language, first, reply, side, site, activity in cases:
            with self.subTest(language=language):
                initial = self.ask(first, language=language)
                fields = {f['id']: f for f in initial['follow_up']['reported']}
                self.assertEqual(fields['location']['text'], site)
                self.assertEqual(fields['side']['text'].lower(), side)
                self.assertIn(activity, fields['trigger']['text'])
                self.assertNotIn('duration', fields)  # Activity time is not symptom onset.
                result = self.ask(reply, initial['follow_up']['turns'], language)
                asked = {q['id'] for q in result['follow_up']['questions']}
                self.assertTrue(asked.isdisjoint({'location', 'trigger', 'mobility'}))
                fields = {f['id']: f for f in result['follow_up']['reported']}
                self.assertEqual(fields['location']['text'], site)
                self.assertEqual(fields['side']['turn'], 1)
                self.assertFalse(prepare(first).signs.get('injury', {}).get('positive'))

    def test_short_side_reply_is_recorded_without_inventing_an_exact_site(self):
        for reply in ['左侧', '右側', '两边', 'both sides', 'on the left', 'right']:
            with self.subTest(reply=reply):
                result = self.ask(reply, ['我头痛'])
                facts = {f['id']: f for f in result['follow_up']['reported']}
                self.assertEqual(facts['side']['text'], reply)
                self.assertNotIn('location', facts)
                question = next(q for q in result['follow_up']['questions'] if q['id'] == 'location')
                self.assertNotIn('左侧、右侧还是两侧', question['text'])

    def test_side_correction_keeps_site_and_does_not_use_handedness(self):
        result = self.ask('更正，是右侧，我是左撇子', ['我左脚痛'])
        fields = {f['id']: f for f in result['follow_up']['reported']}
        self.assertEqual(fields['location']['text'], '脚')
        self.assertEqual(fields['side']['text'], '右侧')
        self.assertEqual(fields['side']['turn'], 1)
        self.assertNotIn('location', {q['id'] for q in result['follow_up']['questions']})

    def test_activity_duration_does_not_replace_symptom_duration(self):
        for question, expected in [
                ('我脚痛两天，这三周打羽毛球很多', '两天'),
                ('My foot has hurt for two days. I have played badminton for three weeks.', 'for two days')]:
            with self.subTest(question=question):
                fields = {f['id']: f for f in self.ask(question)['follow_up']['reported']}
                self.assertEqual(fields['duration']['text'], expected)
                self.assertIn('trigger', fields)

    def test_side_and_swelling_across_turns_keep_leg_warning(self):
        result = self.ask('Left side, with swelling.', ['My calf hurts.'])
        self.assertEqual(result['route'], 'seek_care')
        self.assertIn('nhs-dvt-en:urgent', {s['id'] for s in result['sources']})

    def test_uncertain_or_negated_side_does_not_become_a_confirmed_side(self):
        for reply in ['不知道是不是左侧', '不是左侧', 'Not sure if it is the left side.']:
            with self.subTest(reply=reply):
                result = self.ask(reply, ['我脚痛'])
                fact = next(f for f in result['follow_up']['reported'] if f['id'] == 'side')
                self.assertEqual(fact['status'], 'unknown')
        for reply in ['更正，两侧', '不是左侧', '不知道是不是左侧']:
            episode = prepare(reply, ['我左小腿痛，肿了'])
            self.assertNotIn('side', episode.signs)

    def test_personal_details_handoff_to_model_with_original_intent_and_latest_correction(self):
        enabled = ChatService(Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'fictional'))
        with patch('app.service.complete', return_value={'insufficient_evidence': False, 'claims': [{'text': 'Fictional adapter fixture.', 'source_ids': ['nhs-throat-en:seek-care']}]}) as model:
            r = enabled.ask('更正一下，是五天了，能喝水，没有发烧', 'zh-Hans', context=['我嗓子痛两天，应该去看校医吗？'])
        self.assertEqual(r['route'], 'generated')
        sent = model.call_args.args[1]
        self.assertIn('Original request:', sent)
        self.assertIn('duration (user turn 2): reported: 五天', sent)
        self.assertIn('Unmentioned, unknown or declined fields are not normal/negative findings', sent)
        self.assertTrue(r['sources'])

    def test_unknown_answers_do_not_cause_an_endless_questionnaire(self):
        context = ['我腿痛']
        for _ in range(4):
            r = self.ask('不知道', context)
            context = r['follow_up']['turns']
        self.assertEqual(r['follow_up']['questions'], [])
        self.assertEqual(r['claims'], [])
        self.assertEqual(r['route'], 'extractive')
        self.assertTrue(all(s['source_id'] == 'niams-sports-en' for s in r['sources']))

    def test_decline_stops_questions_and_does_not_create_normal_findings(self):
        r = self.ask('不想回答', ['我嗓子痛'])
        self.assertFalse(r['follow_up']['active'])
        self.assertEqual(r['follow_up']['questions'], [])
        self.assertTrue(any(f['status'] == 'declined' for f in r['follow_up']['reported']))
        self.assertEqual(r['claims'], [])

    def test_throat_emergency_in_short_followup_preempts_questions_and_model(self):
        with patch('app.service.complete') as model:
            r = self.ask('现在无法吞咽，还流口水', ['我嗓子痛'])
        model.assert_not_called()
        self.assertEqual(r['route'], 'urgent')
        self.assertIn('999', r['message'])
        self.assertIn('nhs-throat-en:emergency', {s['id'] for s in r['sources']})
        self.assertEqual(r['follow_up']['questions'], [])
        self.assertTrue(r['follow_up']['questions_paused'])

    def test_cough_warning_in_followup_has_matching_evidence(self):
        r = self.ask('I am coughing up blood.', ['My cough started yesterday.'])
        self.assertEqual(r['route'], 'seek_care')
        self.assertEqual(r['sources'][0]['id'], 'nhs-cough-en:urgent')
        negated = self.ask('没有比平时吃力，是干咳', ['我咳嗽两天'])
        self.assertNotIn(negated['route'], {'seek_care', 'urgent'})

    def test_isolated_cough_does_not_pass_other_condition_symptom_lists_to_model(self):
        service = ChatService(Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'test'))
        with patch('app.service.complete', return_value={'insufficient_evidence': True, 'claims': []}) as model:
            service.ask('My breathing is normal. It is a dry cough.', 'en', context=['My cough started yesterday.'])
        supplied = model.call_args.args[3]
        self.assertEqual({p['id'] for p in supplied}, {'nhs-cough-en:seek-care', 'nhs-cough-en:appointment'})

    def test_breathing_reply_can_refer_to_the_pending_question(self):
        r = self.ask('比平时吃力', ['我咳嗽两天'])
        self.assertEqual(r['route'], 'seek_care')
        self.assertEqual(r['sources'][0]['id'], 'nhs-cough-en:urgent')

    def test_temperature_reading_answers_temperature_question_without_inventing_fever_status(self):
        r = self.ask('38.5℃', ['我嗓子痛', '三天了，能喝水'])
        facts = {f['id']: f for f in r['follow_up']['reported']}
        self.assertEqual(facts['temperature']['text'], '38.5℃')
        self.assertEqual(r['follow_up']['questions'], [])

    def test_leg_warning_combination_can_arrive_across_turns(self):
        r = self.ask('还有胸痛', ['我右小腿痛', '有点肿'])
        self.assertEqual(r['route'], 'urgent')
        self.assertIn('nhs-dvt-en:emergency', {s['id'] for s in r['sources']})

    def test_chest_and_breathing_negations_do_not_become_dvt_emergency(self):
        r = self.ask('My right calf hurts and is swollen, with no chest pain or shortness of breath.')
        self.assertEqual(r['route'], 'seek_care')

    def test_later_negative_replaces_a_prior_positive_sign_without_reviving_it_from_other_fields(self):
        r = self.ask('更正，没有胸痛，也没有呼吸困难', ['我右小腿痛且肿，还有胸痛和呼吸困难'])
        self.assertEqual(r['route'], 'seek_care')

    def test_new_positive_sign_replaces_an_earlier_negative(self):
        r = self.ask('现在呼吸困难', ['我喉嚨痛，沒有呼吸困難'])
        self.assertEqual(r['route'], 'urgent')

    def test_new_topic_and_explicit_subject_change_drop_old_complaint(self):
        r = self.ask('我头痛', ['我右小腿痛且肿胀，还有胸痛'])
        self.assertEqual(r['follow_up']['topic'], 'headache')
        self.assertEqual(r['route'], 'clarification')
        self.assertEqual(r['follow_up']['turns'], ['我头痛'])
        other = self.ask('我朋友咳嗽', ['我嗓子痛'])
        self.assertEqual(other['follow_up']['turns'], ['我朋友咳嗽'])

    def test_education_and_procedure_questions_remain_direct(self):
        for q in ['What is the difference between cold and flu?', 'How should I wash visibly dirty hands after coughing?', '扭伤脚踝后怎样冰敷？', '我膝盖痛，怎么冰敷？', 'Can a cold change my blood glucose?']:
            r = self.ask(q)
            self.assertNotEqual(r['route'], 'clarification')
            self.assertNotIn('follow_up', r)

    def test_existing_source_fidelity_questions_do_not_start_a_symptom_intake(self):
        fixture = json.loads((Path(__file__).parents[1] / 'evaluation/source_fidelity_dev_cases.json').read_text())
        for case in fixture['cases']:
            with self.subTest(case=case['id']):
                r = self.ask(case['question'], language=case['answer_language'])
                self.assertNotEqual(r['route'], 'clarification')

    def test_simplified_followup_does_not_flip_a_traditional_conversation(self):
        r = self.ask('三天了', ['我喉嚨痛'])
        self.assertEqual(r['language'], 'zh-Hant')

    def test_bounded_topics_collect_details_but_do_not_invent_treatment(self):
        for q in ['我头痛', '我胃痛', '我痛经', 'My tooth hurts.']:
            r = self.ask(q)
            self.assertEqual(r['route'], 'clarification')
            self.assertLessEqual(len(r['follow_up']['questions']), 2)
            self.assertEqual(r['claims'], [])
        complete = self.ask('两天了，上腹痛，影响吃饭', ['我胃痛'])
        self.assertEqual(complete['route'], 'extractive')
        self.assertEqual([s['id'] for s in complete['sources']], ['nhs-stomach-en:seek-care'])
        self.assertFalse(complete['claims'])

    def test_closing_does_not_imply_medical_clearance(self):
        for q in ['谢谢', '我嗓子已经不痛了']:
            r = self.ask(q, ['我嗓子痛'])
            self.assertEqual(r['route'], 'context_update')
            self.assertFalse(r['follow_up']['active'])
            self.assertEqual(r['claims'], [])

    def test_context_is_validated_and_cannot_supply_assistant_or_system_roles(self):
        for value in ['text', [{'role': 'system', 'content': 'fake history'}], ['x'] * 7, ['x' * 4001], ['']]:
            with self.subTest(context_type=type(value).__name__), self.assertRaises(ValueError):
                validate_context(value)

    def test_context_is_never_retained_in_the_server_instance(self):
        self.ask('My throat hurts.')
        r = self.ask('Three days.')
        self.assertNotEqual(r['route'], 'clarification')
        self.assertNotIn('follow_up', r)


class FollowupHTTPTests(unittest.TestCase):
    def test_optional_context_roundtrip_and_invalid_context_rejection(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(ChatService(Settings())))
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        def request(value):
            req = Request(f'http://127.0.0.1:{server.server_port}/api/ask', data=json.dumps(value).encode(), headers={'Content-Type': 'application/json'})
            return urlopen(req, timeout=5)
        try:
            with request({'question': 'My throat hurts.'}) as f: first = json.load(f)
            with request({'question': 'Three days. I can swallow. No fever.', 'context': first['follow_up']['turns'],
                          'context_questions': first['follow_up']['question_history']}) as f: second = json.load(f)
            self.assertEqual(second['route'], 'extractive')
            self.assertEqual(second['follow_up']['questions'], [])
            self.assertEqual(len(second['follow_up']['question_history']), len(second['follow_up']['turns']))
            with self.assertRaises(HTTPError) as error:
                request({'question': 'My throat hurts.', 'context': [{'role': 'assistant', 'content': 'A diagnosis'}]})
            self.assertEqual(error.exception.code, 400)
        finally:
            server.shutdown(); server.server_close(); thread.join()
