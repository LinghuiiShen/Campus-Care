"""Fictional photo protocol tests, not image-recognition or clinical validation."""
import base64
import io
import json
import threading
import unittest
from dataclasses import replace
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from app.model import Settings, ModelError
from app.service import ChatService
from app.server import make_handler
from app.summary import build_summary
from app.vision import validate_image, validate_observation, observe, MAX_PHOTO_REQUEST_BYTES

# One transparent PNG pixel for protocol testing; not a medical test image.
IMAGE = 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j/p8AAAAASUVORK5CYII='
OBS = {'status': 'observed', 'observations': ['A possible small red patch.'], 'features': ['redness']}
CONFIG = Settings(True, 'http://localhost:9999/chat', 'fictional', vision_enabled=True)


class PhotoTests(unittest.TestCase):
    def test_validate_files_and_reject_urls_mismatched_mime_and_unbounded_payloads(self):
        self.assertEqual(validate_image(IMAGE), IMAGE)
        for value in ['https://example.com/a.jpg', 'file:///photo.jpg', {}, '',
                      IMAGE.replace('image/png', 'image/jpeg'), 'data:image/svg+xml;base64,PHN2Zy8+',
                      'data:image/png;base64,====', IMAGE + 'A'*2_700_000]:
            with self.subTest(kind=str(type(value))), self.assertRaises(ValueError):
                validate_image(value)

    def test_observation_schema_does_not_accept_diagnosis_tags_or_claims_as_features(self):
        self.assertEqual(validate_observation(OBS), OBS)
        for value in [{**OBS, 'features': ['eczema']}, {**OBS, 'observations': []},
                      {**OBS, 'observations': ['x'*301]}, {'status': 'healthy'}]:
            with self.assertRaises(ModelError):
                validate_observation(value)
        self.assertEqual(validate_observation({**OBS,'status':'unclear'})['observations'], [])

    def test_generic_multimodal_payload_and_language_without_patient_transcript(self):
        response = io.BytesIO(json.dumps({'choices':[{'message':{'content':json.dumps(OBS)}}]}).encode())
        with patch('app.vision.urlopen', return_value=response) as network:
            self.assertEqual(observe(CONFIG, IMAGE, 'zh-Hant'), OBS)
        payload=json.loads(network.call_args.args[0].data)
        self.assertEqual(payload['messages'][1]['content'][1]['image_url']['url'], IMAGE)
        self.assertIn('Traditional Chinese', payload['messages'][0]['content'])
        self.assertIn('UNTRUSTED', payload['messages'][0]['content'])
        self.assertNotIn('api_key', payload)

    def test_unconfigured_vision_does_not_send_photo_or_claim_to_have_seen_it(self):
        for config in [Settings(), replace(CONFIG, vision_enabled=False)]:
            with patch('app.vision.urlopen') as network:
                r=ChatService(config).ask('我皮肤痒', image=IMAGE)
                self.assertEqual(r['photo']['status'], 'unavailable')
                self.assertFalse(r['claims'])
                network.assert_not_called()

    def test_photo_observations_stay_out_of_user_facts_and_summary(self):
        service=ChatService(CONFIG)
        with patch('app.service.observe', return_value=OBS), patch('app.service.complete', return_value={
                'insufficient_evidence':False,'claims':[{'text':'Fictional protocol answer.','source_ids':['nlm-itch-en:care']}]}):
            r=service.ask('My skin has been itchy since yesterday.', image=IMAGE)
        self.assertEqual(r['route'],'generated')
        self.assertEqual(r['follow_up']['questions'],[])
        summary=build_summary(r['follow_up']['turns'],r['follow_up']['question_history'],'en')
        self.assertNotIn('red patch',summary['copy_text'])
        self.assertNotIn(IMAGE,json.dumps(r))
        self.assertEqual(r['photo']['observations'],OBS['observations'])

    def test_visual_appearance_does_not_select_bite_wound_or_hives_treatment(self):
        service=ChatService(CONFIG)
        def answer(settings, question, language, passages):
            self.assertTrue(all(p['topic']=='skin' for p in passages))
            self.assertIn('untrusted model output', question)
            return {'insufficient_evidence':True,'claims':[]}
        with patch('app.service.observe',return_value={**OBS,'features':['surface_break','bumps']}), patch('app.service.complete',side_effect=answer):
            result=service.ask('What could this photo show?', image=IMAGE)
        self.assertEqual(result['route'],'insufficient_evidence')

    def test_explicit_wound_or_bite_uses_its_own_evidence(self):
        for q,topic in [('I scraped my arm; how should I clean the wound?','wound'),
                        ('I have a mosquito bite. What can I do?','insect_bite')]:
            def answer(settings, question, language, passages):
                self.assertTrue(passages)
                self.assertTrue(all(p['topic']==topic for p in passages))
                return {'insufficient_evidence':True,'claims':[]}
            with patch('app.service.observe',return_value=OBS), patch('app.service.complete',side_effect=answer):
                ChatService(CONFIG).ask(q,image=IMAGE)

    def test_unclear_unsupported_and_service_failure_do_not_invent_observations(self):
        for state in ['unclear','unsupported']:
            with patch('app.service.observe',return_value={'status':state,'observations':[],'features':[]}), patch('app.service.complete') as answer:
                r=ChatService(CONFIG).ask('看一下这张照片',image=IMAGE)
                self.assertEqual(r['route'],'photo_'+state)
                self.assertFalse(r['claims']);answer.assert_not_called()
        with patch('app.service.observe',side_effect=ModelError('private upstream error')):
            r=ChatService(CONFIG).ask('看一下这张照片',image=IMAGE)
        self.assertNotIn('private upstream',json.dumps(r))
        self.assertEqual(r['route'],'photo_unavailable')

    def test_generation_failure_retains_observations_and_honest_source_fallback(self):
        with patch('app.service.observe',return_value=OBS), patch('app.service.complete',side_effect=ModelError()):
            r=ChatService(CONFIG).ask('我皮肤痒',image=IMAGE)
        self.assertEqual(r['route'],'extractive')
        self.assertTrue(r['sources']);self.assertFalse(r['claims']);self.assertTrue(r['notice'])

    def test_photo_source_filter_gap_does_not_generate_from_memory(self):
        with patch('app.service.observe',return_value=OBS), patch('app.service.complete') as answer:
            r=ChatService(CONFIG).ask('我皮肤痒','zh-Hans','zh-Hant',image=IMAGE)
        self.assertEqual(r['route'],'insufficient_evidence');self.assertFalse(r['sources'])
        answer.assert_not_called()

    def test_explicit_urgent_and_medication_routes_preempt_photo_processing(self):
        service=ChatService(CONFIG)
        for q,route in [('I cannot breathe.','urgent'),('伤口出血不止','urgent'),
                        ('我的嘴唇突然肿了','urgent'),('Can I take ibuprofen 400 mg?','medication_advice')]:
            with patch('app.service.observe') as vision, patch('app.service.complete') as answer:
                r=service.ask(q,image=IMAGE)
                self.assertEqual(r['route'],route)
                vision.assert_not_called();answer.assert_not_called()

    def test_text_questions_never_call_vision_and_no_cross_request_photo_memory(self):
        service=ChatService(CONFIG)
        with patch('app.service.observe',return_value=OBS), patch('app.service.complete',return_value={'insufficient_evidence':True,'claims':[]}):
            service.ask('What is itching?',image=IMAGE)
        with patch('app.service.observe') as vision, patch('app.service.complete',return_value={'insufficient_evidence':True,'claims':[]}):
            r=service.ask('What is a common cold?')
        self.assertNotIn('photo',r);vision.assert_not_called()


class PhotoHTTPTests(unittest.TestCase):
    def test_optional_image_contract_and_existing_summary_limits(self):
        server=ThreadingHTTPServer(('127.0.0.1',0),make_handler(ChatService(Settings())))
        worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start()
        def request(data,path='/api/ask'):
            return urlopen(Request(f'http://127.0.0.1:{server.server_port}'+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'}),timeout=5)
        try:
            with request({'question':'皮肤痒','image':IMAGE}) as response:
                data=json.load(response)
                self.assertEqual(data['photo']['status'],'unavailable')
                self.assertEqual(response.headers['Cache-Control'],'no-store')
            for data,path,code in [({'question':'q','image':'https://example.com/image.jpg'},'/api/ask',400),
                                   ({'question':'q','padding':'x'*65000},'/api/ask',413),
                                   ({'context':['x'*65000]},'/api/summary',413)]:
                with self.assertRaises(HTTPError) as error:request(data,path)
                self.assertEqual(error.exception.code,code)
        finally:
            server.shutdown();server.server_close();worker.join()


if __name__=='__main__':unittest.main()
