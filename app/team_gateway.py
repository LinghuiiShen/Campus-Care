"""Restricted, authenticated project inference; run only behind private HTTPS."""
import argparse
from collections import deque
from contextlib import contextmanager
import hashlib
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import socket
import threading
import time

from .model import ModelError, Settings, complete
from .retrieval import Retriever
from .service import boundary
from .team_protocol import deployment_revision, knowledge_revision

MODEL = 'qwen3.8:27b'
CONTAINER_MODEL_URL = 'http://project-model:11434/v1/chat/completions'


class ContainerModelSettings(Settings):
    @property
    def is_local(self):
        # Only this constant destination is trusted on the private container network.
        return self.url == CONTAINER_MODEL_URL


class Rejected(Exception):
    def __init__(self, status, message):
        self.status, self.message = status, message


class MemberStore:
    """Reload on every request so removing a credential takes effect immediately."""
    def __init__(self, path):
        self.path = Path(path)
        self.members()

    def members(self):
        try:
            value = json.loads(self.path.read_text())
            if set(value) != {'members'} or not 1 <= len(value['members']) <= 16:
                raise ValueError()
            seen = set()
            for item in value['members']:
                if (set(item) != {'id', 'token_sha256', 'experiments'}
                        or not re.fullmatch(r'[a-z0-9-]{1,32}', item['id'])
                        or not re.fullmatch(r'[a-f0-9]{64}', item['token_sha256'])
                        or item['experiments'] != ['baseline'] or item['id'] in seen):
                    raise ValueError()
                seen.add(item['id'])
            return value['members']
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            raise Rejected(503, 'Member configuration unavailable') from None

    def authenticate(self, authorization):
        if not re.fullmatch(r'Bearer [a-f0-9]{64}', authorization or ''):
            raise Rejected(401, 'Member credential required')
        digest = hashlib.sha256(authorization[7:].encode()).hexdigest()
        for member in self.members():
            if hmac.compare_digest(digest, member['token_sha256']):
                return member['id'], digest
        raise Rejected(401, 'Member credential required')


class Admission:
    """One generation at a time, at most three admitted requests, bounded quotas."""
    def __init__(self, minute=6, hour=60, day=200, queue_wait=12):
        self.limits = [(60, minute), (3600, hour), (86400, day)]
        self.queue_wait = queue_wait
        self.lock = threading.Lock()
        self.running = threading.Semaphore(1)
        self.history = {}
        self.active = set()

    @contextmanager
    def enter(self, member):
        now = time.monotonic()
        with self.lock:
            history = self.history.setdefault(member, deque())
            while history and now - history[0] >= 86400:
                history.popleft()
            if member in self.active or len(self.active) >= 3:
                raise Rejected(429, 'Project busy; retry later')
            if any(sum(now - t < window for t in history) >= limit
                   for window, limit in self.limits):
                raise Rejected(429, 'Member request limit reached; retry later')
            history.append(now)
            self.active.add(member)
        acquired = False
        try:
            acquired = self.running.acquire(timeout=self.queue_wait)
            if not acquired:
                raise Rejected(429, 'Project queue timed out; retry later')
            yield
        finally:
            if acquired:
                self.running.release()
            with self.lock:
                self.active.discard(member)


class ProjectGateway:
    def __init__(self, members_file, admission=None, container_model=False):
        self.members = MemberStore(members_file)
        self.admission = admission or Admission()
        self.retriever = Retriever()
        self.by_id = {p['id']: p for p in self.retriever.chunks}
        self.knowledge = knowledge_revision()
        self.revision = deployment_revision()
        # Endpoint, model, prompt and sampling are host-controlled constants.
        model_settings = ContainerModelSettings if container_model else Settings
        model_url = CONTAINER_MODEL_URL if container_model else 'http://127.0.0.1:11434/v1/chat/completions'
        self.settings = model_settings(True, model_url,
                                 MODEL, json_mode=True, token_field='max_tokens',
                                 reasoning_effort='none', max_output_tokens=2300)

    def validate(self, value):
        expected = {'question', 'answer_language', 'passage_ids', 'knowledge_revision', 'experiment'}
        if not isinstance(value, dict) or set(value) != expected:
            raise Rejected(400, 'Only project question, language, passage IDs and version fields are accepted')
        question, language, ids = value['question'], value['answer_language'], value['passage_ids']
        if not isinstance(question, str) or not 1 <= len(question.strip()) <= 4000:
            raise Rejected(400, 'Question must contain 1-4000 characters')
        if not isinstance(language, str) or language not in {'en', 'zh-Hans', 'zh-Hant'}:
            raise Rejected(400, 'Unsupported answer language')
        if value['experiment'] != 'baseline':
            raise Rejected(403, 'Experiment is not approved')
        if value['knowledge_revision'] != self.knowledge:
            raise Rejected(409, 'Knowledge version mismatch; update the local repository')
        if (not isinstance(ids, list) or not 1 <= len(ids) <= 3
                or any(not isinstance(i, str) or i not in self.by_id for i in ids)
                or len(set(ids)) != len(ids)):
            raise Rejected(400, 'Select one to three distinct approved general-evidence IDs')
        # Direct calls must not bypass the project's boundary rules.
        if boundary(question):
            raise Rejected(422, 'This question must use the project boundary response instead of model generation')
        related = {p['id'] for p in self.retriever.search(question, top_k=10)}
        if not set(ids).issubset(related):
            raise Rejected(422, 'Selected evidence is outside the approved related-passage set')
        passages = [self.by_id[i] for i in ids]
        if sum(len(p['text'].encode()) for p in passages) + len(question.encode()) > 18000:
            raise Rejected(413, 'Question and evidence exceed the project input budget')
        return question.strip(), language, passages

    def generate(self, member, value):
        question, language, passages = self.validate(value)
        member_id, credential_hash = member
        with self.admission.enter(member_id):
            # Recheck after queueing: a removed credential cannot start a queued job.
            if not any(m['id'] == member_id and hmac.compare_digest(m['token_sha256'], credential_hash)
                       for m in self.members.members()):
                raise Rejected(401, 'Member access revoked')
            answer = complete(self.settings, question, language, passages)
        return {'answer': answer, 'experiment': 'baseline',
                'knowledge_revision': self.knowledge, 'deployment_revision': self.revision}

    def status(self):
        return {'model': MODEL, 'thinking': False, 'experiments': ['baseline'],
                'knowledge_revision': self.knowledge, 'deployment_revision': self.revision,
                'limits': {'concurrent_generations': 1, 'admitted_requests': 3,
                           'per_member_per_minute': 6, 'per_member_per_hour': 60,
                           'per_member_per_day': 200},
                'quota_storage': 'memory; counters reset on service restart'}


class BoundedHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    block_on_close = False

    def __init__(self, *args, **kwargs):
        self.slots = threading.BoundedSemaphore(12)
        super().__init__(*args, **kwargs)

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            try:
                request.settimeout(1)
                request.sendall(b'HTTP/1.1 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
            except OSError:
                pass
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()

    def handle_error(self, request, client_address):
        # Avoid traceback/request content in remotely triggered logs.
        pass


def make_handler(gateway, public_host=''):
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(6)

        def log_message(self, *args):
            pass

        def send(self, status, value):
            data = json.dumps(value, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Connection', 'close')
            if status == 429:
                self.send_header('Retry-After', '30')
            self.end_headers()
            self.close_connection = True
            try:
                self.wfile.write(data)
            except OSError:
                pass

        def check_request(self):
            allowed = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
            if public_host:
                allowed.add(public_host)
            if self.headers.get('Host') not in allowed:
                raise Rejected(403, 'Unapproved project host')
            # This API is for the local Python backend, never direct browser calls.
            if self.headers.get('Origin') is not None:
                raise Rejected(403, 'Browser-origin requests are not accepted')
            values = self.headers.get_all('Authorization', [])
            if len(values) != 1:
                raise Rejected(401, 'Member credential required')
            return gateway.members.authenticate(values[0])

        def do_GET(self):
            if self.path == '/healthz':
                return self.send(200, {'service': 'campus-care-project-api'})
            if self.path != '/api/status':
                return self.send(404, {'error': 'Not found'})
            try:
                self.check_request()
                self.send(200, gateway.status())
            except Rejected as exc:
                self.send(exc.status, {'error': exc.message})

        def do_POST(self):
            if self.path != '/api/generate':
                return self.send(404, {'error': 'Not found'})
            try:
                member = self.check_request()
                if self.headers.get('Transfer-Encoding') is not None:
                    raise Rejected(400, 'Transfer encoding is not supported')
                if self.headers.get('Content-Type', '').split(';')[0].strip() != 'application/json':
                    raise Rejected(415, 'JSON request required')
                lengths = self.headers.get_all('Content-Length', [])
                if len(lengths) != 1 or not lengths[0].isdigit():
                    raise Rejected(400, 'One content length is required')
                length = int(lengths[0])
                if not 0 < length <= 20000:
                    raise Rejected(413, 'Request is empty or too large')
                data = self.rfile.read(length)
                if len(data) != length:
                    raise Rejected(400, 'Incomplete request body')
                result = gateway.generate(member, json.loads(data))
                self.send(200, result)
            except Rejected as exc:
                self.send(exc.status, {'error': exc.message})
            except ModelError:
                self.send(503, {'error': 'Project model unavailable'})
            except (ValueError, TypeError, UnicodeError, socket.timeout):
                self.send(400, {'error': 'Invalid project request'})

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8770)
    parser.add_argument('--members-file', required=True)
    parser.add_argument('--public-host', default=os.getenv('TEAM_PUBLIC_HOST', ''))
    parser.add_argument('--container-model', action='store_true', help='Use the fixed private container model service')
    args = parser.parse_args()
    if args.public_host and not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)*\.ts\.net', args.public_host):
        parser.error('Public host must be the dedicated project node hostname under ts.net')
    gateway = ProjectGateway(args.members_file, container_model=args.container_model)
    server = BoundedHTTPServer(('127.0.0.1', args.port), make_handler(gateway, args.public_host))
    print('Restricted project API listening on loopback; no external listener opened.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
