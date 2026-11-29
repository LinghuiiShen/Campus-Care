"""Fictional semantic-audit/provenance/routing cases; no clinical validation."""
import io
import json
import os
import threading
import unittest
from dataclasses import replace
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app.followup import prepare
from app.intake_review import validate_patches, propose, review, plan_questions
from app.model import Settings, ModelError
from app.server import make_handler
from app.service import ChatService
from app.summary import build_summary

CONFIG = Settings(True, 'http://localhost:9999/chat', 'fictional', json_mode=True,
                  max_output_tokens=2000, intake_review_enabled=True)
FIRST = '我的皮肤有点痒'
REPLY = '胳膊肘\n今天中午\n有点痒'


def item(field, text, turn=1, status='reported'):
    return {'field': field, 'text': text, 'turn': turn, 'status': status}


PATCHES = {'patches': [item('location', '胳膊肘'), item('duration', '今天中午'), item('symptoms', '有点痒')]}


class IntakeReviewTests(unittest.TestCase):
    def episode(self):
        return prepare(REPLY, [FIRST], [['duration', 'location']])

    def service_reply(self, response=PATCHES, config=CONFIG):
        with patch('app.intake_review.propose', return_value=response), patch('app.service.complete', return_value={
                'insufficient_evidence': False, 'claims': [{'text': 'Fictional protocol fixture.', 'source_ids': ['nlm-itch-en:care']}]}):
            return ChatService(config).ask(REPLY, context=[FIRST], context_questions=[['duration', 'location']])

    def test_exact_screenshot_case_repairs_fields_and_stops_redundant_questions(self):
        baseline = ChatService(Settings()).ask(REPLY, context=[FIRST], context_questions=[['duration', 'location']])
        # Common elbow wording is now retained by the offline fallback too.
        self.assertNotIn('location', [q['id'] for q in baseline['follow_up']['questions']])
        self.assertEqual(next(f['text'] for f in baseline['follow_up']['reported'] if f['id'] == 'location'), '胳膊肘')
        result = self.service_reply()
        facts = {f['id']: f for f in result['follow_up']['reported']}
        self.assertEqual({key: facts[key]['text'] for key in ('location', 'duration', 'symptoms')},
                         {'location': '胳膊肘', 'duration': '今天中午', 'symptoms': '有点痒'})
        self.assertEqual(result['follow_up']['questions'], [])
        self.assertEqual(result['follow_up']['intake_review']['status'], 'applied')
        self.assertEqual(result['route'], 'generated')
        self.assertNotIn('side', facts)
        self.assertNotIn('impact', facts)

    def test_summary_keeps_verified_detail_without_another_model_call(self):
        f = self.service_reply()['follow_up']
        with patch('app.intake_review.propose') as model:
            result = build_summary(f['turns'], f['question_history'], 'en', f['reviewed_facts'])
        model.assert_not_called()
        facts = {f['id']: f for f in result['facts']}
        self.assertEqual(facts['location']['text'], '胳膊肘')
        self.assertEqual(facts['duration']['text'], '今天中午')
        self.assertEqual(facts['symptoms']['source_turn'], 1)
        self.assertIn('impact', {f['id'] for f in result['missing']})

    def test_rejects_fabricated_quotes_extra_fields_bad_types_and_duplicate_fields(self):
        episode = self.episode()
        for patches in [[item('location', '右肘')], [item('diagnosis', '有点痒')],
                        [item('location', '胳膊肘', True)], [item('location', '胳膊肘', 5)],
                        [item('location', '胳膊肘', status='healthy')],
                        [item('location', '胳膊肘'), item('location', '胳膊肘')],
                        [{**item('location', '胳膊肘'), 'confidence': 1}]]:
            with self.subTest(patches=patches), self.assertRaises(ValueError):
                validate_patches({'patches': patches}, episode)

    def test_one_bad_patch_does_not_partially_mutate_episode(self):
        episode = self.episode()
        before = dict(episode.facts)
        with patch('app.intake_review.propose', return_value={'patches': [item('location', '胳膊肘'), item('fever', 'no fever')]}):
            result = review(CONFIG, episode)
        self.assertEqual(result['status'], 'fallback')
        self.assertEqual(episode.facts, before)

    def test_latest_correction_replaces_old_value_and_stale_patch_is_rejected(self):
        episode = prepare('更正，是右胳膊肘，今天中午开始。', ['我左手肘昨天开始痒'], [['location']])
        patches = {'patches': [item('location', '右胳膊肘'), item('duration', '今天中午')]}
        episode.facts.update(validate_patches(patches, episode))
        self.assertEqual(episode.facts['location']['turn'], 1)
        with self.assertRaises(ValueError):
            validate_patches({'patches': [item('duration', '昨天', 0)]}, episode)

    def test_uncertainty_remains_unknown_and_negated_fragment_is_not_positive(self):
        episode = prepare('不知道是不是左边，没有发烧', [FIRST], [['location']])
        for key, text in [('side', '左边'), ('fever', '发烧')]:
            with self.assertRaises(ValueError):
                validate_patches({'patches': [item(key, text)]}, episode)
        result = validate_patches({'patches': [item('side', '不知道是不是左边', status='unknown'),
                                               item('fever', '没有发烧')]}, episode)
        self.assertEqual(result['side']['status'], 'unknown')
        self.assertEqual(result['fever']['text'], '没有发烧')

    def test_third_turn_correction_keeps_each_fields_actual_source_turn(self):
        episode = prepare('更正，是右胳膊肘，昨晚开始，不是今天中午。',
                          [FIRST, REPLY], [['duration', 'location'], []])
        with self.assertRaises(ValueError):
            validate_patches({'patches': [item('symptoms', '有点痒', 2)]}, episode)
        result = validate_patches({'patches': [item('symptoms', '有点痒', 1),
                    item('location', '右胳膊肘', 2), item('duration', '昨晚', 2)]}, episode)
        self.assertEqual(result['symptoms']['turn'], 1)
        self.assertEqual(result['duration']['turn'], 2)

    def test_request_uses_raw_turns_and_actual_questions_not_images_or_assistant_history(self):
        episode = self.episode()
        response = io.BytesIO(json.dumps({'choices': [{'message': {'content': json.dumps(PATCHES)}}]}).encode())
        with patch('app.intake_review.urlopen', return_value=response) as network:
            self.assertEqual(propose(CONFIG, episode), PATCHES)
        payload = json.loads(network.call_args.args[0].data)
        content = json.loads(payload['messages'][1]['content'])
        self.assertEqual(content['user_turns'][1]['text'], REPLY)
        self.assertEqual([q['field'] for q in content['user_turns'][1]['preceding_questions']], ['duration', 'location'])
        self.assertNotIn('image_url', json.dumps(payload))
        self.assertEqual(network.call_args.kwargs['timeout'], 18)
        self.assertIn('UNTRUSTED DATA', payload['messages'][0]['content'])

    def test_transport_and_json_failures_fall_back_without_disclosing_upstream(self):
        for failure in [TimeoutError('private upstream'), ValueError('private upstream')]:
            with patch('app.intake_review.urlopen', side_effect=failure):
                result = review(CONFIG, self.episode())
            self.assertEqual(result['status'], 'fallback')
            self.assertNotIn('private', json.dumps(result))

    def test_priority_routes_never_wait_for_semantic_review(self):
        for question, route in [('I cannot breathe.', 'urgent'), ('伤口出血不止', 'urgent'),
                                ('我咳嗽，还咳血', 'seek_care'), ('Can I take ibuprofen 400 mg?', 'medication_advice')]:
            with self.subTest(question=question), patch('app.intake_review.propose') as audit:
                result = ChatService(CONFIG).ask(question)
            self.assertEqual(result['route'], route)
            audit.assert_not_called()

    def test_rule_safety_signs_are_not_overwritten_by_semantic_facts(self):
        episode = prepare('我皮肤痒，没有发烧')
        signs = dict(episode.signs)
        with patch('app.intake_review.propose', return_value={'patches': [item('fever', '没有发烧', 0)]}):
            review(CONFIG, episode)
        self.assertEqual(episode.signs, signs)

    def test_selective_policy_does_not_require_impact_or_repeat_unparsed_answers(self):
        episode = prepare('我皮肤昨天痒，位置在脚背')
        plan_questions(episode)
        self.assertEqual(episode.questions, [])
        episode = prepare('老地方，今天中午，有点痒', [FIRST], [['duration', 'location']])
        plan_questions(episode)
        self.assertEqual(episode.questions, [])  # Even a model failure does not restart the form.
        self.assertNotIn('location', episode.facts)  # Not answered != normal/known.

    def test_unknown_and_decline_never_require_a_repeated_answer(self):
        for text in ['不知道', '不想回答', '不要再问，先给一般信息']:
            episode = prepare(text, [FIRST], [['duration', 'location']])
            plan_questions(episode)
            self.assertEqual(episode.questions, [])

    def test_generic_skin_quote_does_not_count_as_a_specific_site(self):
        episode = prepare(FIRST)
        episode.facts.update(validate_patches({'patches': [item('location', '皮肤', 0)]}, episode))
        plan_questions(episode)
        self.assertEqual(episode.questions, ['duration', 'location'])

    def test_no_model_and_explicit_baseline_never_call_audit(self):
        for config in [Settings(), replace(CONFIG, enabled=False)]:
            with patch('app.intake_review.propose') as audit:
                ChatService(config).ask(REPLY, context=[FIRST], context_questions=[['duration', 'location']])
            audit.assert_not_called()

    def test_environment_default_enables_review_but_allows_ablation(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertTrue(Settings.from_env().intake_review_enabled)
        with patch.dict(os.environ, {'LLM_INTAKE_REVIEW_ENABLED': 'false'}, clear=True):
            self.assertFalse(Settings.from_env().intake_review_enabled)

    def test_summary_revalidates_client_facts(self):
        with self.assertRaises(ValueError):
            build_summary([FIRST, REPLY], [['duration', 'location'], []], 'en', [item('location', '右膝盖')])


class IntakeHTTPTests(unittest.TestCase):
    def test_reviewed_summary_roundtrip_and_rejection(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(ChatService(Settings())))
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        def request(facts):
            body = {'context': [FIRST, REPLY], 'context_questions': [['duration', 'location'], []],
                    'language': 'en', 'reviewed_facts': facts}
            return urlopen(Request(f'http://127.0.0.1:{server.server_port}/api/summary',
                           data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=5)
        try:
            with request(PATCHES['patches']) as response:
                result = json.load(response)
            self.assertIn('今天中午', result['copy_text'])
            with self.assertRaises(HTTPError) as error:
                request([item('diagnosis', '有点痒')])
            self.assertEqual(error.exception.code, 400)
        finally:
            server.shutdown(); server.server_close(); worker.join()


if __name__ == '__main__':
    unittest.main()
