import base64
import io
import json
import unittest
from unittest.mock import patch
import wave

from app.model import ModelError, Settings
from app.studio import CampusCare, MENTAL_MODEL, MENTAL_SYSTEM, annotations, short_spoken, wav_part


def answer(kind, sources):
    return json.dumps({'kind': kind, 'answer': 'Example answer', 'source_ids': sources}), {}


class StudioTest(unittest.TestCase):
    def setUp(self):
        self.service = CampusCare(Settings())

    def test_general_conversation_uses_model_without_requiring_sources(self):
        with patch.object(self.service, 'complete', return_value=answer('conversation', [])) as complete:
            result = self.service.ask({'question': '你是谁', 'language': 'zh-Hans'})
        self.assertEqual(complete.call_count, 2)
        self.assertTrue(complete.call_args_list[0].kwargs['search'])
        self.assertEqual(result['kind'], 'conversation')
        self.assertEqual(result['sources'], [])
        self.assertFalse(result['searched'])

    def test_explicit_followup_search_uses_previous_question(self):
        prior = '普通感冒有哪些症状？'
        request = '联网搜索一下，给我更详细专业的答复'
        with patch.object(self.service, 'complete', side_effect=[
            ('narration', {}), answer('information', []),
        ]) as complete:
            self.service.ask({'question': request, 'turns': [prior, request], 'language': 'zh-Hans'})
        first, second = complete.call_args_list
        self.assertEqual(first.args[1], prior)
        self.assertTrue(first.kwargs['search'])
        self.assertEqual(json.loads(second.args[1])['question_for_retrieval'], prior)

    def test_auto_searches_even_with_local_material_and_checks_source_ids(self):
        citation = {'annotations': [{'url_citation': {
            'url': 'https://www.nhs.uk/conditions/headaches/', 'title': 'Headaches',
            'content': 'An official result excerpt.'}}]}
        with patch.object(self.service, 'complete', side_effect=[
            ('narration', citation),
            answer('information', ['made-up', 'web-1']),
        ]) as complete:
            result = self.service.ask({'question': 'Can B12 deficiency cause headaches?'})
        self.assertEqual(result['kind'], 'information')
        self.assertEqual([s['id'] for s in result['sources']], ['web-1'])
        self.assertTrue(complete.call_args_list[0].kwargs['search'])

    def test_search_and_structured_failure_still_try_plain_qwen(self):
        with patch.object(self.service, 'complete', side_effect=[
            ModelError('search timeout'), ModelError('bad JSON'), ('A usable answer.', {}),
        ]) as complete:
            reply = self.service.ask({'question': '我感冒了', 'language': 'zh-Hans'})
        self.assertEqual(reply['answer'], 'A usable answer.')
        self.assertFalse(reply['searched'])
        self.assertFalse(complete.call_args.kwargs.get('structured', False))

    def test_spoken_version_keeps_the_first_sentence(self):
        self.assertEqual(short_spoken('我是校园健康助手。我还可以继续说明。', 'zh-Hans'), '我是校园健康助手。')
        self.assertEqual(short_spoken('Rest and drink fluids. Here is another point.', 'en'), 'Rest and drink fluids.')

    def test_explicit_urgent_bypasses_all_cloud_calls(self):
        with patch.object(self.service, 'complete') as complete:
            result = self.service.ask({'question': 'I can barely breathe.', 'search': 'on'})
        complete.assert_not_called()
        self.assertEqual(result['kind'], 'urgent')

    def test_annotations_require_an_official_host_and_excerpt(self):
        def entry(url, content):
            return {'url_citation': {'url': url, 'content': content}}
        found = annotations({'annotations': [
            entry('https://polyu.edu.hk.other.test/fake', 'fake'),
            entry('https://www.polyu.edu.hk/empty', ''),
            entry('https://uhsappt.polyu.edu.hk/Entry.aspx', 'Official booking page'),
        ]})
        self.assertEqual(list(found), ['web-1'])
        self.assertEqual(found['web-1']['url'], 'https://uhsappt.polyu.edu.hk/Entry.aspx')

    def test_wav_is_forwarded_as_openrouter_audio(self):
        recording = io.BytesIO()
        with wave.open(recording, 'wb') as output:
            output.setparams((1, 2, 16000, 0, 'NONE', 'not compressed'))
            output.writeframes(bytes(3200))
        value = base64.b64encode(recording.getvalue()).decode()
        self.assertEqual(wav_part(value), {
            'type': 'input_audio', 'input_audio': {'data': value, 'format': 'wav'}})
        with self.assertRaises(ValueError):
            wav_part(base64.b64encode(b'not audio').decode())

    def test_mental_uses_gemini_and_preserves_dialogue(self):
        result = json.dumps({'answer': 'I hear you.', 'follow_up': 'What feels hardest?', 'follow_up_options': ['A', 'B'], 'crisis': False})
        payload = {'mode': 'mental', 'question': 'I worry they think I am useless.',
                   'turns': ['I just want to talk.'], 'assistant_answers': ['I am listening.'],
                   'assistant_questions': ['What worries you?']}
        with patch.object(self.service, 'complete', return_value=(result, {})) as complete:
            reply = self.service.ask(payload)
        complete.assert_called_once()
        self.assertEqual(complete.call_args.kwargs['model'], MENTAL_MODEL)
        self.assertTrue(complete.call_args.args[0].startswith(MENTAL_SYSTEM))
        context = json.loads(complete.call_args.args[1])
        self.assertEqual(context['recent_dialogue'][0]['assistant_question'], 'What worries you?')
        self.assertEqual(reply['kind'], 'support')
        self.assertEqual(reply['sources'], [])
        self.assertNotIn('follow_up_options', reply)

    def test_mental_crisis_attaches_verified_support_and_omits_choices(self):
        result = json.dumps({'answer': 'Please seek immediate real-world support.', 'crisis': True,
                             'follow_up': 'Are you safe right now?', 'follow_up_options': ['Yes', 'No']})
        with patch.object(self.service, 'complete', return_value=(result, {})):
            reply = self.service.ask({'mode': 'mental', 'question': 'Fictional crisis test'})
        self.assertTrue(reply['crisis'])
        self.assertEqual(reply['sources'][0]['url'], 'https://www.polyu.edu.hk/resthub/en/find_support/')
        self.assertNotIn('follow_up_options', reply)

    def test_unknown_mode_is_rejected_before_model_call(self):
        with patch.object(self.service, 'complete') as complete:
            with self.assertRaises(ValueError):
                self.service.ask({'mode': 'unknown', 'question': 'Hello'})
        complete.assert_not_called()
