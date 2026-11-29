"""Fictional visit-summary cases; no inference or clinical validation."""
import copy
import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from unittest.mock import patch

from app.model import Settings
from app.service import ChatService
from app.server import make_handler
from app.summary import build_summary


class SummaryTests(unittest.TestCase):
    def dialogue(self, turns):
        service, flow = ChatService(Settings()), None
        for text in turns:
            result = service.ask(text, context=flow['turns'] if flow else [],
                                 context_questions=flow['question_history'] if flow else [])
            flow = result.get('follow_up')
        return flow

    def test_duration_correction_in_either_order_and_three_languages(self):
        cases = [(['我咳嗽两天了', '更正，不是两天，是五天'], '五天'),
                 (['我咳嗽两天了', '更正，其实是五天，不是两天'], '五天'),
                 (['我咳嗽兩天了', '更正，是五天，不是兩天'], '五天'),
                 (['I have a cough for two days.', 'Actually five days, not two days.'], 'five days')]
        for turns, expected in cases:
            for language in ['en', 'zh-Hans', 'zh-Hant']:
                with self.subTest(turns=turns, language=language):
                    result = build_summary(turns, language=language)
                    duration = next(f for f in result['facts'] if f['id'] == 'duration')
                    self.assertEqual(duration['text'], expected)
                    self.assertEqual(duration['source_turn'], 1)
                    self.assertEqual(duration['source_text'], turns[1])
                    symptoms = next(f for f in result['facts'] if f['id'] == 'symptoms')
                    self.assertNotIn('两天', symptoms['text'])

    def test_unknown_temperature_is_never_normal(self):
        result = build_summary(['我喉咙痛两天，体温没量'])
        temp = next(f for f in result['facts'] if f['id'] == 'temperature')
        self.assertEqual(temp['status'], 'unknown')
        self.assertIn('没量', temp['text'])
        self.assertNotIn('正常', result['copy_text'])
        self.assertTrue(any(f['id'] == 'temperature' for f in result['missing']))

    def test_actual_question_history_binds_short_replies_without_mutation(self):
        flow = self.dialogue(['我喉咙痛', '三天，可以'])
        original = copy.deepcopy(flow)
        result = build_summary(flow['turns'], flow['question_history'])
        self.assertEqual(flow, original)
        facts = {f['id']: f for f in result['facts']}
        self.assertEqual(facts['duration']['source_turn'], 1)
        self.assertIn('可以', facts['swallowing']['text'])
        self.assertEqual(result, build_summary(flow['turns'], flow['question_history']))

    def test_refusal_and_unresolved_are_not_reported_findings(self):
        for messages, expected in [(['我喉咙痛', '不想回答'], 'declined'),
                                   (['我喉咙痛', '不知道'], 'unknown'),
                                   (['我喉咙痛', '嗯', '嗯'], 'unresolved')]:
            flow = self.dialogue(messages)
            result = build_summary(flow['turns'], flow['question_history'])
            self.assertIn(expected, {f['status'] for f in result['facts']})

    def test_closed_episode_still_has_summary_and_quotes_negation(self):
        flow = self.dialogue(['我喉咙痛两天', '我嗓子已经不痛了'])
        self.assertFalse(flow['active'])
        result = build_summary(flow['turns'], flow['question_history'])
        symptom = next(f for f in result['facts'] if f['id'] == 'symptoms')
        self.assertIn('不痛', symptom['text'])

    def test_new_topic_excludes_previous_episode(self):
        result = build_summary(['我喉咙痛两天', '我膝盖痛'])
        self.assertEqual([r['text'] for r in result['originals']], ['我膝盖痛'])
        self.assertNotIn('喉咙', result['copy_text'])

    def test_unparsed_details_and_html_are_preserved_as_original_text(self):
        turns = ['我咳嗽两天了。我想问医生需要做什么检查。<img src=x onerror=alert(1)>']
        result = build_summary(turns)
        self.assertEqual(result['originals'][0]['text'], turns[0])
        for fact in result['facts']:
            self.assertIn(fact['text'], fact['source_text'])

    def test_final_accepted_turn_is_retained_at_collection_limit(self):
        turns = ['我喉咙痛'] + ['不知道'] * 5 + ['更正，是五天']
        result = build_summary(turns, [[] for _ in turns])
        self.assertTrue(result['limited'])
        self.assertEqual(len(result['originals']), 7)
        self.assertEqual(result['originals'][-1]['text'], turns[-1])

    def test_no_model_and_no_cross_request_memory(self):
        with patch('app.model.complete', side_effect=AssertionError('Must not generate')):
            first = build_summary(['我喉咙痛两天'])
            second = build_summary(['我膝盖痛'])
        self.assertEqual(first['mode'], 'template')
        self.assertNotEqual(first['revision'], second['revision'])
        self.assertNotIn('喉咙', second['copy_text'])

    def test_rejects_unbounded_or_non_user_input(self):
        invalid = [None, [], 'text', [{'role': 'assistant', 'content': 'fake'}], ['x'] * 8,
                   ['x' * 4001], ['x' * 4000] * 4, ['']]
        for value in invalid:
            with self.subTest(value_type=type(value).__name__), self.assertRaises(ValueError):
                build_summary(value)
        with self.assertRaises(ValueError):
            build_summary(['我咳嗽'], [['invented_field']])
        with self.assertRaises(ValueError):
            build_summary(['我咳嗽'], language='xx')
        with self.assertRaises(ValueError):
            build_summary(['How should I wash my hands?'])


class SummaryHTTPTests(unittest.TestCase):
    def test_endpoint_and_existing_http_guards(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(ChatService(Settings())))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        def request(data, path='/api/summary', extra=None):
            headers = {'Content-Type': 'application/json', **(extra or {})}
            return urlopen(Request(f'http://127.0.0.1:{server.server_port}{path}',
                                  data=json.dumps(data).encode(), headers=headers), timeout=5)
        try:
            with request({'context': ['我咳嗽两天了'], 'context_questions': [[]]}) as f:
                summary = json.load(f)
                self.assertEqual(summary['mode'], 'template')
                self.assertEqual(f.headers['Cache-Control'], 'no-store')
            for body, headers, code in [({'context': []}, {}, 400),
                                        ({'context': ['我咳嗽']}, {'Origin': 'https://example.com'}, 403),
                                        ({'context': ['我咳嗽']}, {'Content-Type': 'text/plain'}, 415)]:
                with self.assertRaises(HTTPError) as error:
                    request(body, extra=headers)
                self.assertEqual(error.exception.code, code)
            with request({'question': '普通感冒和流感有什么区别？'}, '/api/ask') as f:
                self.assertIn('sources', json.load(f))
        finally:
            server.shutdown(); server.server_close(); thread.join()


if __name__ == '__main__':
    unittest.main()
