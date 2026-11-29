import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app.model import ModelError, Settings, complete, source_constraints, validate_answer
from app.retrieval import Retriever
from app.server import make_handler
from app.service import ChatService, boundary, detect_language


class RetrievalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retriever = Retriever()

    def test_chinese_question_retrieves_english_antibiotic_evidence(self):
        passages = self.retriever.search('流感吃抗生素会好得更快吗？', source_language='en')
        self.assertTrue({'cdc-antibiotics-en:when-needed', 'nhs-flu-en:antibiotics'} & {p['id'] for p in passages})
        self.assertTrue(all(p['language'] == 'en' for p in passages))

    def test_english_question_retrieves_chinese_original(self):
        passages = self.retriever.search('How should I wash visibly dirty hands after coughing?', source_language='zh-Hant')
        self.assertIn('chp-hand-zh:method', {p['id'] for p in passages})
        self.assertTrue(all(p['language'] == 'zh-Hant' for p in passages))

    def test_no_evidence_for_uncovered_topic_or_language(self):
        self.assertEqual(self.retriever.search('How do I calculate my mortgage interest?'), [])
        self.assertEqual(self.retriever.search('What is laryngitis?', source_language='zh-Hant'), [])

    def test_general_retrieval_never_contains_safety_only_evidence(self):
        self.assertTrue(all(p['use'] == 'general_retrieval' for p in self.retriever.search('cough and difficulty breathing', top_k=100)))

    def test_origins_and_comparison_table_are_preserved(self):
        chunks = {p['id']: p for p in self.retriever.search('What is the difference between cold and flu?')}
        passage = chunks['nhs-cold-en:comparison']
        self.assertIn('Cold | Flu', passage['text'])
        self.assertEqual(passage['url'], 'https://www.nhs.uk/conditions/common-cold/')

    def test_colloquial_throat_pain_does_not_imply_laryngitis(self):
        for question in ['请问我刚刚嗓子有点痛 应不应该去看校医?', '我喉嚨痛，應不應該去看校醫？']:
            passages = self.retriever.search(question)
            self.assertEqual(passages[0]['id'], 'nhs-throat-en:seek-care')
            self.assertTrue(all(p['topic'] == 'sore_throat' for p in passages))
            self.assertEqual(passages[0]['locator'], 'Non-urgent advice: See a GP if:')
            self.assertNotIn('pharmacist can give', passages[0]['text'])


class ServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.service = ChatService(Settings())

    def test_offline_never_claims_model_generated_answer(self):
        result = self.service.ask('What is the difference between cold and flu?')
        self.assertEqual(result['mode'], 'extractive')
        self.assertEqual(result['claims'], [])
        self.assertGreater(len(result['sources']), 0)

    def test_answer_language_separate_from_source_language(self):
        result = self.service.ask('How should I remove a surgical mask?', 'zh-Hant', 'en')
        self.assertEqual(result['language'], 'zh-Hant')
        self.assertTrue(all(s['language'] == 'en' for s in result['sources']))
        self.assertEqual(detect_language('請問怎樣清潔雙手？'), 'zh-Hant')

    def test_explicit_urgent_input_bypasses_model_and_regular_retrieval(self):
        result = self.service.ask("I'm in Hong Kong. Right now I'm gasping for air and can barely get words out.")
        self.assertEqual(result['route'], 'urgent')
        self.assertIn('999', result['message'])
        self.assertIn('ref-fsd-ambulance-en', {r['id'] for r in result['reference_links']})
        self.assertNotIn('111', result['message'])

    def test_negation_is_specific_not_an_unrelated_no_fever(self):
        self.assertEqual(boundary("I am gasping for air with no fever"), 'urgent')
        self.assertEqual(boundary("I can't breathe"), 'urgent')
        self.assertIsNone(boundary('I am not gasping. What are common cold symptoms?'))
        self.assertIsNone(boundary('我没有喘不过气，请解释口罩使用方法。'))

    def test_medication_request_and_live_data_do_not_invent_answer(self):
        medication = self.service.ask('我咳嗽，阿莫西林500mg每天吃几粒？')
        live = self.service.ask('今天香港流感阳性率是多少？')
        self.assertEqual(medication['route'], 'medication_boundary')
        self.assertEqual(live['route'], 'live_data_unavailable')
        self.assertEqual(live['sources'], [])
        self.assertEqual(live['claims'], [])

    def test_summary_button_is_available_while_text_route_stays_compatible(self):
        result = self.service.ask('Please make my visit-preparation summary.')
        self.assertEqual(result['route'], 'summary_not_implemented')
        self.assertTrue(self.service.status()['features']['visit_summary'])


class ModelTests(unittest.TestCase):
    def test_source_constraints_cannot_introduce_absent_supporting_ids(self):
        # A source-language filter may supply only one version of a document.
        # Constraints must not smuggle the unavailable version into the prompt.
        passages = [{'id': 'chp-hand-zh:method'}]
        constraints = source_constraints(passages)
        self.assertEqual(len(constraints), 1)
        self.assertEqual(constraints[0]['source_ids'], ['chp-hand-zh:method'])
        self.assertEqual(source_constraints([{'id': 'nhs-back-en:activity'}]), [])
        self.assertEqual(source_constraints([]), [])

    def test_unknown_source_and_generated_urls_are_rejected(self):
        for claim in [{'text': 'A statement', 'source_ids': ['fabricated']},
                      {'text': 'See https://invented.example', 'source_ids': ['real']}]:
            with self.assertRaises(ModelError):
                validate_answer({'insufficient_evidence': False, 'claims': [claim]}, {'real'})

    def test_inconsistent_insufficient_answer_is_rejected(self):
        with self.assertRaises(ModelError):
            validate_answer({'insufficient_evidence': True, 'claims': [{'text': 'still answering', 'source_ids': ['real']}]}, {'real'})

    def test_local_http_roundtrip_checks_requested_language_and_real_id(self):
        captured = []
        class Stub(BaseHTTPRequestHandler):
            def do_POST(self):
                payload = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                captured.append(payload)
                answer = {'insufficient_evidence': False, 'claims': [{
                    'text': '弄濕雙手，加入梘液擦出泡沫；離開水源揉擦雙手最少20秒，揉擦時勿沖水。'
                            '徹底沖洗，用乾淨毛巾或抹手紙抹乾，避免直接觸摸水喉。',
                    'source_ids': ['chp-hand-en:method']}]}
                data = json.dumps({'choices': [{'message': {'content': json.dumps(answer)}}]}).encode()
                self.send_response(200); self.send_header('Content-Length', str(len(data))); self.end_headers(); self.wfile.write(data)
            def log_message(self, *args):
                pass
        server = ThreadingHTTPServer(('127.0.0.1', 0), Stub)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        try:
            settings = Settings(True, f'http://127.0.0.1:{server.server_port}/v1/chat/completions', 'local-test-model', json_mode=True, reasoning_effort='none')
            passage = next(c for c in Retriever().all_chunks if c['id'] == 'chp-hand-en:method')
            result = ChatService(settings).ask('How do I wash hands?', 'zh-Hant')
            prompt = json.loads(captured[0]['messages'][1]['content'])
            self.assertEqual(prompt['answer_language'], 'zh-Hant')
            self.assertEqual(captured[0]['reasoning_effort'], 'none')
            self.assertEqual(captured[0]['response_format'], {'type': 'json_object'})
            self.assertEqual(result['mode'], 'model')
            self.assertEqual(result['claims'][0]['source_ids'], ['chp-hand-en:method'])
        finally:
            server.shutdown(); server.server_close(); thread.join()

    def test_model_failure_falls_back_with_notice(self):
        from unittest.mock import patch
        settings = Settings(True, 'http://127.0.0.1:9999/v1/chat/completions', 'stub')
        service = ChatService(settings)
        with patch('app.service.complete', side_effect=ModelError('unavailable')):
            result = service.ask('How should I wash hands?')
        self.assertEqual(result['mode'], 'extractive')
        self.assertTrue(result['notice'])
        self.assertEqual(result['claims'], [])

    def test_remote_plain_http_endpoint_is_not_accepted(self):
        with self.assertRaises(ValueError):
            Settings(True, 'http://remote.example/v1/chat/completions', 'model', 'fake-test-key').validate()


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(ChatService(Settings())))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True); cls.thread.start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join()

    def request(self, data, headers=None):
        return urlopen(Request(self.base + '/api/ask', data=json.dumps(data).encode(),
                               headers={'Content-Type': 'application/json', **(headers or {})}), timeout=5)

    def test_bilingual_qa_http_and_static_assets(self):
        with self.request({'question': '口罩应该怎样卸除？', 'answer_language': 'en', 'source_language': 'zh-Hant'}) as r:
            result = json.load(r)
        self.assertEqual(result['language'], 'en')
        self.assertTrue(result['sources'])
        self.assertTrue(all(s['language'] == 'zh-Hant' for s in result['sources']))
        for path in ['/', '/app.js', '/styles.css', '/api/status']:
            with urlopen(self.base + path, timeout=5) as r:
                self.assertEqual(r.status, 200)
                self.assertIn("default-src 'self'", r.headers['Content-Security-Policy'])

    def test_bad_json_and_cross_origin_requests_rejected(self):
        with self.assertRaises(HTTPError) as error:
            self.request({'question': ''})
        self.assertEqual(error.exception.code, 400)
        with self.assertRaises(HTTPError) as error:
            self.request({'question': 'mask'}, {'Origin': 'https://other.example'})
        self.assertEqual(error.exception.code, 403)

    def test_env_file_not_served(self):
        with self.assertRaises(HTTPError) as error:
            urlopen(self.base + '/.env', timeout=5)
        self.assertEqual(error.exception.code, 404)


if __name__ == '__main__':
    unittest.main()
