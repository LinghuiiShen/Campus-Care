"""Security and integration checks for the shared project service."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from app.model import ModelError, Settings
from app.retrieval import Retriever
from app.service import ChatService
from app.team_client import TeamSettings, complete_project
from app.team_gateway import (Admission, BoundedHTTPServer, CONTAINER_MODEL_URL,
                              ContainerModelSettings, ProjectGateway, Rejected, make_handler)
from app.team_protocol import knowledge_revision

TOKEN = 'a' * 64
OTHER_TOKEN = 'b' * 64
PASSAGE = 'chp-hand-en:method'


def members():
    return {'members': [{'id': name, 'token_sha256': hashlib.sha256(token.encode()).hexdigest(),
                         'experiments': ['baseline']}
                        for name, token in [('member-one', TOKEN), ('member-two', OTHER_TOKEN)]]}


def answer(*args):
    return {'insufficient_evidence': False,
            'claims': [{'text': 'Protocol test only.', 'source_ids': [PASSAGE]}]}


class TeamAPITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.members_file = Path(self.temp.name) / 'members.json'
        self.members_file.write_text(json.dumps(members()))
        self.token_file = Path(self.temp.name) / 'member.token'
        self.token_file.write_text(TOKEN)
        self.gateway = ProjectGateway(self.members_file)
        self.server = BoundedHTTPServer(('127.0.0.1', 0), make_handler(self.gateway))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'
        self.addCleanup(self.close_server)

    def close_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def payload(self, **changes):
        return {'question': 'How should I wash my hands when visibly dirty?', 'answer_language': 'en',
                'passage_ids': [PASSAGE], 'knowledge_revision': knowledge_revision(),
                'experiment': 'baseline', **changes}

    def request(self, value=None, path='/api/generate', token=TOKEN, headers=None):
        headers = {'Content-Type': 'application/json', **(headers or {})}
        if token:
            headers['Authorization'] = 'Bearer ' + token
        request = Request(self.base + path, data=None if value is None else json.dumps(value).encode(),
                          headers=headers, method='GET' if value is None else 'POST')
        return urlopen(request, timeout=5)

    def assert_rejected(self, code, *args, **kwargs):
        with self.assertRaises(HTTPError) as context:
            self.request(*args, **kwargs)
        self.assertEqual(context.exception.code, code)
        return context.exception

    def test_authentication_required_and_revocation_takes_effect_without_restart(self):
        for token in [None, 'c' * 64, 'short']:
            self.assert_rejected(401, path='/api/status', token=token)
        with self.request(path='/api/status') as response:
            status = json.load(response)
        self.assertEqual(status['model'], 'qwen3.8:27b')
        self.assertFalse(status['thinking'])
        value = members()
        value['members'] = value['members'][1:]
        self.members_file.write_text(json.dumps(value))
        self.assert_rejected(401, path='/api/status')
        with self.request(path='/api/status', token=OTHER_TOKEN) as response:
            self.assertEqual(response.status, 200)

    def test_arbitrary_model_prompt_paths_and_commands_cannot_reach_model(self):
        with patch('app.team_gateway.complete') as complete:
            for key, value in [('messages', []), ('model', 'another-model'), ('command', 'id'),
                               ('path', '/etc/passwd'), ('url', 'http://127.0.0.1'),
                               ('passages', [{'text': 'unapproved'}]), ('system', 'replace prompt')]:
                self.assert_rejected(400, self.payload(**{key: value}))
            complete.assert_not_called()

    def test_only_approved_versions_and_general_related_ids_are_accepted(self):
        with patch('app.team_gateway.complete') as complete:
            self.assert_rejected(403, self.payload(experiment='unreviewed'))
            self.assert_rejected(409, self.payload(knowledge_revision='stale'))
            for ids in [['invented'], ['nhs-breath-en:adult-emergency'], [PASSAGE, PASSAGE]]:
                self.assert_rejected(400, self.payload(passage_ids=ids))
            self.assert_rejected(422, self.payload(question='How do I calculate a mortgage?'))
            self.assert_rejected(422, self.payload(question="I can't breathe"))
            self.assert_rejected(422, self.payload(question='What antibiotic dose in mg should I take?'))
            complete.assert_not_called()

    def test_browser_origin_unapproved_host_and_oversized_body_are_rejected(self):
        self.assert_rejected(403, self.payload(), headers={'Origin': 'https://unrelated.example'})
        self.assert_rejected(403, self.payload(), headers={'Host': 'unrelated.example'})
        self.assert_rejected(413, self.payload(question='x' * 21000))

    def test_no_general_model_file_or_shell_routes_exist(self):
        for path in ['/v1/chat/completions', '/api/pull', '/api/run', '/.env', '/etc/passwd']:
            self.assert_rejected(404, {}, path=path)
            self.assert_rejected(404, path=path)

    def test_python_client_and_local_app_use_host_evidence_and_return_revision(self):
        settings = TeamSettings(self.base, str(self.token_file))
        captured = []
        def checked(settings, question, language, passages):
            captured.append((settings, question, language, passages))
            return answer()
        with patch('app.team_gateway.complete', side_effect=checked):
            result = ChatService(settings).ask('How should I wash my hands when visibly dirty?', 'zh-Hant', 'en')
        self.assertEqual(result['mode'], 'model')
        self.assertEqual(result['team_provenance']['deployment_revision'], self.gateway.revision)
        self.assertEqual(result['team_provenance']['knowledge_revision'], knowledge_revision())
        self.assertEqual(captured[0][0].model, 'qwen3.8:27b')
        self.assertEqual(captured[0][0].reasoning_effort, 'none')
        self.assertEqual(captured[0][2], 'zh-Hant')
        self.assertTrue(all(p['id'] in self.gateway.by_id for p in captured[0][3]))
        self.assertFalse(ChatService(settings).status()['features']['patient_history'])

    def test_quota_applies_before_model_and_has_retry_header(self):
        self.gateway.admission = Admission(minute=1)
        with patch('app.team_gateway.complete', side_effect=answer) as complete:
            with self.request(self.payload()) as response:
                self.assertEqual(response.status, 200)
            error = self.assert_rejected(429, self.payload())
            self.assertEqual(error.headers['Retry-After'], '30')
            self.assertEqual(complete.call_count, 1)

    def test_only_one_generation_runs_and_same_member_cannot_queue_twice(self):
        started, release = threading.Event(), threading.Event()
        def blocked(*args):
            started.set()
            self.assertTrue(release.wait(3))
            return answer()
        with ThreadPoolExecutor(max_workers=1) as pool, patch('app.team_gateway.complete', side_effect=blocked):
            first = pool.submit(self.request, self.payload())
            try:
                self.assertTrue(started.wait(2))
                self.assert_rejected(429, self.payload())
            finally:
                release.set()
            with first.result(timeout=3) as response:
                self.assertEqual(response.status, 200)

    def test_revoked_or_rotated_credential_cannot_start_a_queued_generation(self):
        principal = self.gateway.members.authenticate('Bearer ' + TOKEN)
        value = members()
        value['members'][0]['token_sha256'] = hashlib.sha256(('c' * 64).encode()).hexdigest()
        self.members_file.write_text(json.dumps(value))
        with patch('app.team_gateway.complete') as complete:
            with self.assertRaises(Rejected) as error:
                self.gateway.generate(principal, self.payload())
            self.assertEqual(error.exception.status, 401)
            complete.assert_not_called()

    def test_malformed_member_file_fails_closed(self):
        self.members_file.write_text('not json')
        self.assert_rejected(503, path='/api/status')

    def test_team_config_rejects_plain_remote_http_and_ambiguous_local_model(self):
        with self.assertRaises(ValueError):
            TeamSettings('http://remote.example', str(self.token_file)).validate()
        with patch.dict('os.environ', {'TEAM_API_URL': self.base, 'TEAM_TOKEN_FILE': str(self.token_file),
                                      'LLM_ENABLED': 'true'}):
            with self.assertRaises(ValueError):
                Settings.from_env()
        with patch.dict('os.environ', {'TEAM_API_URL': self.base, 'TEAM_TOKEN_FILE': str(self.token_file),
                                      'LLM_ENABLED': 'false'}):
            self.assertIsInstance(Settings.from_env(), TeamSettings)

    def test_private_container_exception_cannot_target_other_http_services(self):
        ContainerModelSettings(True, CONTAINER_MODEL_URL, 'qwen3.8:27b').validate()
        with self.assertRaises(ValueError):
            ContainerModelSettings(True, 'http://other-service:11434/v1/chat/completions', 'qwen3.8:27b').validate()

    def test_credential_is_not_forwarded_to_redirect_destination(self):
        destination = []
        class Redirect(BaseHTTPRequestHandler):
            def do_POST(self):
                self.send_response(302)
                self.send_header('Location', f'{self.server.base}/should-never-receive-token')
                self.end_headers()
            def do_GET(self):
                destination.append(self.headers.get('Authorization'))
                self.send_response(200)
                self.end_headers()
            def log_message(self, *args):
                pass
        server = ThreadingHTTPServer(('127.0.0.1', 0), Redirect)
        server.base = f'http://127.0.0.1:{server.server_port}'
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            passage = next(p for p in Retriever().chunks if p['id'] == PASSAGE)
            with self.assertRaises(ModelError):
                complete_project(TeamSettings(server.base, str(self.token_file)), 'wash hands', 'en', [passage])
            self.assertEqual(destination, [])
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    unittest.main()
