"""Fictional dialogue/HTTP protocol checks, not model or medical evaluation."""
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

from app.dialogue import validate_plan
from app.followup import prepare
from app.intake_review import propose, restore_facts
from app.model import ModelError, Settings
from app.server import make_handler
from app.service import ChatService
from app.summary import build_summary

CONFIG = Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'fictional-test',
                  json_mode=True, max_output_tokens=2300, intake_review_enabled=True,
                  dialogue_policy_enabled=True)


def plan(action='answer', ids=None, reason='enough_context', patches=None):
    return {'patches': patches or [], 'dialogue': {
        'action': action, 'question_ids': ids or [], 'reason': reason}}


def fact(field, text, turn=0, status='reported'):
    return {'field': field, 'text': text, 'turn': turn, 'status': status}


def fictional_answer(settings, question, language, passages):
    return {'insufficient_evidence': False, 'claims': [
        {'text': 'Fictional development response; not medical advice.', 'source_ids': [passages[0]['id']]}]}


class DialoguePolicyTests(unittest.TestCase):
    def ask(self, question, proposal=None, config=CONFIG, **kwargs):
        with patch('app.intake_review.propose', return_value=proposal or plan()), \
                patch('app.service.complete', side_effect=fictional_answer):
            return ChatService(config).ask(question, **kwargs)

    def test_model_can_answer_without_collecting_every_missing_field(self):
        result = self.ask('My throat hurts.')
        self.assertEqual(result['route'], 'generated')
        self.assertEqual(result['follow_up']['questions'], [])
        self.assertNotIn('swallowing', {v['id'] for v in result['follow_up']['reported']})

    def test_help_then_one_question_in_all_three_languages(self):
        for lang, q in [('en', 'My throat hurts.'), ('zh-Hans', '我嗓子痛'), ('zh-Hant', '我喉嚨痛')]:
            r = self.ask(q, plan('answer_and_clarify', ['duration'], 'missing_detail'), answer_language=lang)
            self.assertEqual(r['route'], 'generated')
            self.assertTrue(r['claims'])
            self.assertEqual(r['follow_up']['question_history'], [['duration']])
            self.assertEqual(r['follow_up']['dialogue_policy']['action'], 'answer_and_clarify')
            self.assertEqual(r['generation_status'], 'succeeded')

    def test_clarify_only_does_not_claim_an_answer_was_generated(self):
        with patch('app.intake_review.propose', return_value=plan('clarify', ['duration'], 'missing_detail')), \
                patch('app.service.complete') as generate:
            r = ChatService(CONFIG).ask('My throat hurts.')
        generate.assert_not_called()
        self.assertEqual(r['route'], 'clarification')
        self.assertEqual(r['mode'], 'rule')
        self.assertEqual(r['generation_status'], 'not_attempted')
        self.assertEqual(r['follow_up']['dialogue_policy']['status'], 'applied')

    def test_newly_extracted_facts_cannot_be_reasked(self):
        q = 'My skin itches at my elbow since lunchtime.'
        p = plan('clarify', ['location', 'duration'], 'missing_detail',
                 [fact('location', 'elbow'), fact('duration', 'since lunchtime')])
        r = self.ask(q, p)
        self.assertEqual(r['route'], 'generated')
        self.assertEqual(r['follow_up']['questions'], [])

    def test_unknown_declined_and_reported_details_are_never_reasked(self):
        for key, text, status in [('duration', '不知道多久', 'unknown'),
                                  ('duration', '不想回答', 'declined'),
                                  ('duration', '两天', 'reported')]:
            r = self.ask(text, plan('clarify', [key], 'ambiguous_reply', [fact(key, text, 1, status)]),
                         context=['我嗓子痛'], context_questions=[['duration']])
            self.assertEqual(r['follow_up']['questions'], [])

    def test_model_cannot_start_another_checklist_after_initial_reply(self):
        r = self.ask('Two days.', plan('clarify', ['swallowing'], 'missing_detail'),
                     context=['My throat hurts.'], context_questions=[['duration']])
        self.assertEqual(r['route'], 'generated')
        self.assertEqual(r['follow_up']['questions'], [])

    def test_ambiguous_reply_can_get_one_focused_confirmation_not_a_loop(self):
        first = 'My throat hurts.'
        p = plan('clarify', ['duration', 'swallowing'], 'ambiguous_reply')
        r = self.ask('Maybe.', p, context=[first], context_questions=[['duration', 'swallowing']])
        self.assertEqual(len(r['follow_up']['questions']), 1)
        requested = r['follow_up']['questions'][0]['id']
        again = self.ask('Still not clear.', plan('clarify', [requested], 'ambiguous_reply'),
                         context=r['follow_up']['turns'], context_questions=r['follow_up']['question_history'])
        self.assertEqual(again['follow_up']['questions'], [])
        self.assertEqual(again['follow_up']['question_history'][-1], [])

    def test_no_evidence_is_disclosed_before_collecting_more_details(self):
        r = self.ask('我手腕不舒服', plan('clarify', ['duration'], 'missing_detail'))
        self.assertEqual(r['route'], 'clarification')
        self.assertGreater(len(r['follow_up']['questions']), 0)
        self.assertLessEqual(len(r['follow_up']['questions']), 2)
        self.assertIn('缺少', r['message'])
        self.assertIn('可选', r['message'])
        self.assertEqual(r['follow_up']['dialogue_policy']['coverage'], 'absent')
        self.assertEqual(r['claims'], [])

    def test_source_filter_gap_is_not_a_reason_to_collect_details(self):
        r = self.ask('My throat hurts.', plan('clarify', ['duration'], 'missing_detail'), source_language='zh-Hant')
        self.assertEqual(r['route'], 'insufficient_evidence')
        self.assertEqual(r['follow_up']['coverage'], 'source_language_gap')
        self.assertEqual(r['follow_up']['question_history'][-1], [])

    def test_plan_fields_are_validated_without_accepting_free_text(self):
        bad = [dict(plan()['dialogue'], question_ids=['diagnosis']),
               dict(plan()['dialogue'], action='urgent'),
               dict(plan()['dialogue'], text='You are safe'),
               dict(plan()['dialogue'], action='clarify'),
               dict(plan()['dialogue'], reason=[]),
               dict(plan()['dialogue'], question_ids=['duration', 'duration'])]
        for value in bad:
            with self.assertRaises(ValueError):
                validate_plan(value)

    def test_unrelated_fields_and_round_limit_cannot_be_overridden(self):
        r = self.ask('My throat hurts.', plan('clarify', ['mobility'], 'missing_detail'))
        self.assertEqual(r['follow_up']['questions'], [])
        r = self.ask('Still unclear.', plan('clarify', ['swallowing'], 'ambiguous_reply'),
                     context=['My throat hurts.', 'Maybe.', 'Perhaps.'],
                     context_questions=[['duration'], ['duration'], ['swallowing']])
        self.assertTrue(r['follow_up']['limited'])
        self.assertEqual(r['follow_up']['questions'], [])

    def test_invalid_plan_does_not_apply_part_of_model_output(self):
        p = plan(patches=[fact('symptoms', 'My throat hurts')])
        p['dialogue']['action'] = 'diagnose'
        r = self.ask('My throat hurts.', p)
        self.assertEqual(r['follow_up']['intake_review']['status'], 'fallback')
        self.assertEqual(r['follow_up']['reviewed_facts'], [])
        self.assertTrue(r['notice'])

    def test_priority_routes_skip_planning_and_generation(self):
        for q in ['My throat hurts and I cannot swallow water.',
                  'My leg hurts after playing tennis and I cannot walk.',
                  'Can I take ibuprofen 400 mg?']:
            with patch('app.intake_review.propose') as audit, patch('app.service.complete') as generate:
                r = ChatService(CONFIG).ask(q)
            audit.assert_not_called()
            generate.assert_not_called()
            self.assertIn(r['route'], {'urgent', 'seek_care', 'medication_advice'})

    def test_review_failure_has_no_extra_retry_and_preserves_explicit_status(self):
        with patch('app.intake_review.propose', side_effect=ModelError('private details')) as audit, \
                patch('app.service.complete', side_effect=fictional_answer):
            r = ChatService(CONFIG).ask('My throat hurts.')
        self.assertEqual(audit.call_count, 1)
        self.assertEqual(r['follow_up']['dialogue_policy']['status'], 'fallback')
        self.assertNotIn('private details', json.dumps(r))

    def test_generation_failure_cannot_leave_an_unshown_pending_question(self):
        with patch('app.intake_review.propose', return_value=plan('answer_and_clarify', ['duration'], 'missing_detail')), \
                patch('app.service.complete', side_effect=ModelError('fixture failure')):
            r = ChatService(CONFIG).ask('My throat hurts.')
        self.assertEqual(r['generation_status'], 'failed')
        self.assertEqual(r['claims'], [])
        self.assertEqual(r['follow_up']['question_history'][-1], [])

    def test_model_off_makes_no_call_and_exposes_retrieval_mode(self):
        with patch('app.intake_review.propose') as audit, patch('app.service.complete') as generate:
            r = ChatService(replace(CONFIG, enabled=False)).ask('My throat hurts.')
        audit.assert_not_called()
        generate.assert_not_called()
        self.assertEqual(r['mode'], 'extractive')
        self.assertEqual(r['generation_status'], 'disabled')
        self.assertEqual(r['follow_up']['questions'], [])

    def test_sports_support_remains_source_backed_rule_text(self):
        with patch('app.intake_review.propose', return_value=plan()), patch('app.service.complete') as generate:
            r = ChatService(CONFIG).ask('My left leg hurts after playing badminton.')
        generate.assert_not_called()
        self.assertEqual(r['route'], 'guided_support')
        self.assertEqual(r['mode'], 'rule')

    def test_latest_followup_question_keeps_context_and_is_prioritized(self):
        ep = prepare('那一般应该怎么处理？', ['我嗓子痛两天'], [[]])
        self.assertTrue(ep.continuation)
        prompt = ep.model_question(ep.turns[-1])
        self.assertIn('那一般应该怎么处理？', prompt)
        self.assertIn('Address the latest specific user question', prompt)
        self.assertIsNone(prepare('What is the difference between a cold and flu?', ep.turns, [[], []]))
        self.assertIsNone(prepare('What is a sprain and how should I treat it?', ep.turns, [[], []]))

    def test_planning_uses_one_call_with_sources_actual_questions_and_no_assistant_history(self):
        ep = prepare('Two days.', ['My throat hurts.'], [['duration']])
        context = {'coverage': 'available', 'candidate_questions': [],
                   'reference_passages': [{'id': 'fictional', 'text': 'Fictional reference'}]}
        raw = io.BytesIO(json.dumps({'choices': [{'message': {'content': json.dumps(plan())}}]}).encode())
        with patch('app.intake_review.urlopen', return_value=raw) as network:
            propose(CONFIG, ep, context)
        self.assertEqual(network.call_count, 1)
        data = json.loads(network.call_args.args[0].data)
        self.assertEqual([m['role'] for m in data['messages']], ['system', 'user'])
        payload = json.loads(data['messages'][1]['content'])
        self.assertEqual(payload['conversation_planning'], context)
        self.assertEqual(payload['user_turns'][1]['preceding_questions'][0]['field'], 'duration')

    def test_environment_enables_strategy_and_supports_separate_ablation(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertTrue(Settings.from_env().dialogue_policy_enabled)
        with patch.dict(os.environ, {'LLM_DIALOGUE_POLICY_ENABLED': 'false'}, clear=True):
            self.assertFalse(Settings.from_env().dialogue_policy_enabled)


class ReviewedFactMemoryTests(unittest.TestCase):
    def test_verified_quotes_survive_a_later_model_failure_and_summary(self):
        prior = ['我的皮肤有点痒', '胳膊肘，今天中午开始']
        history = [['duration', 'location'], []]
        cached = [fact('location', '胳膊肘', 1), fact('duration', '今天中午', 1)]
        with patch('app.intake_review.propose', side_effect=ModelError('unavailable')), \
                patch('app.service.complete', side_effect=fictional_answer):
            r = ChatService(CONFIG).ask('那现在怎么办？', context=prior, context_questions=history, reviewed_facts=cached)
        facts = {f['id']: f['text'] for f in r['follow_up']['reported']}
        self.assertEqual(facts['location'], '胳膊肘')
        self.assertEqual(facts['duration'], '今天中午')
        self.assertEqual(r['follow_up']['questions'], [])
        f = r['follow_up']
        summary = build_summary(f['turns'], f['question_history'], 'en', f['reviewed_facts'])
        self.assertIn('胳膊肘', summary['copy_text'])

    def test_new_recognized_correction_wins_over_cached_quote(self):
        prior = ['我嗓子痛两天']
        ep = prepare('更正，五天了', prior, [[]])
        restore_facts(ep, prior, [[]], [fact('duration', '两天')])
        self.assertEqual(ep.facts['duration']['text'], '五天')

    def test_topic_change_does_not_import_previous_cached_facts(self):
        prior = ['我嗓子痛两天']
        ep = prepare('我左脚痛', prior, [[]])
        restore_facts(ep, prior, [[]], [fact('duration', '两天')])
        self.assertNotIn('duration', ep.facts)
        self.assertEqual(ep.turns, ['我左脚痛'])

    def test_fabricated_cache_is_rejected_at_http_boundary(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(ChatService(Settings())))
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            payload = {'question': '两天', 'context': ['我嗓子痛'], 'context_questions': [['duration']],
                       'reviewed_facts': [fact('duration', '五年')]}
            request = Request(f'http://127.0.0.1:{server.server_port}/api/ask', data=json.dumps(payload).encode(),
                              headers={'Content-Type': 'application/json'})
            with self.assertRaises(HTTPError) as error:
                urlopen(request, timeout=5)
            self.assertEqual(error.exception.code, 400)
        finally:
            server.shutdown(); server.server_close(); worker.join()
