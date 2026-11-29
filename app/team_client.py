"""Client for the restricted project API. Credentials stay in the local backend."""
from dataclasses import dataclass
import ipaddress
import json
from pathlib import Path
import ssl
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, HTTPSHandler, ProxyHandler, Request, build_opener

from .model import ModelError, validate_answer
from .team_protocol import knowledge_revision


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward a member credential to a redirected destination.
        return None


@dataclass(frozen=True)
class TeamSettings:
    url: str
    token_file: str
    experiment: str = 'baseline'
    ca_file: str = ''
    enabled: bool = True
    model: str = 'qwen3.8:27b'
    is_local: bool = False

    def validate(self):
        target = urlparse(self.url)
        try:
            loopback = ipaddress.ip_address(target.hostname or '').is_loopback
        except ValueError:
            loopback = target.hostname == 'localhost'
        if (not target.hostname or target.username or target.password or target.query
                or target.fragment or target.path not in {'', '/'}
                or (target.scheme != 'https' and not (loopback and target.scheme == 'http'))):
            raise ValueError('TEAM_API_URL must be an HTTPS base URL; HTTP is allowed only on loopback')
        if self.experiment != 'baseline':
            raise ValueError('Only the approved baseline experiment is available')
        if not self.token_file or not Path(self.token_file).expanduser().is_file():
            raise ValueError('Set TEAM_TOKEN_FILE to your private member credential file')
        self.token()
        self.tls_context()

    def tls_context(self):
        if self.ca_file:
            return ssl.create_default_context(cafile=str(Path(self.ca_file).expanduser()))
        return ssl.create_default_context()

    def token(self):
        value = Path(self.token_file).expanduser().read_text().strip()
        if len(value) != 64 or any(c not in '0123456789abcdef' for c in value):
            raise ValueError('Invalid team credential file')
        return value


def complete_project(settings, question, language, passages):
    settings.validate()
    payload = {'question': question, 'answer_language': language,
               'passage_ids': [p['id'] for p in passages],
               'knowledge_revision': knowledge_revision(), 'experiment': settings.experiment}
    request = Request(settings.url.rstrip('/') + '/api/generate',
                      data=json.dumps(payload).encode(), method='POST',
                      headers={'Content-Type': 'application/json',
                               'Authorization': 'Bearer ' + settings.token()})
    try:
        opener = build_opener(ProxyHandler({}), HTTPSHandler(context=settings.tls_context()), NoRedirect())
        with opener.open(request, timeout=55) as response:
            data = response.read(1_000_001)
        if len(data) > 1_000_000:
            raise ModelError('Project response too large')
        value = json.loads(data)
        if (not isinstance(value, dict) or value.get('knowledge_revision') != knowledge_revision()
                or value.get('experiment') != settings.experiment
                or not isinstance(value.get('deployment_revision'), str)
                or len(value['deployment_revision']) != 64):
            raise ModelError('Project version mismatch')
        answer = validate_answer(value['answer'], {p['id'] for p in passages})
        answer['team_provenance'] = {k: value[k] for k in
                                     ['experiment', 'deployment_revision', 'knowledge_revision']}
        return answer
    except (HTTPError, URLError, TimeoutError, OSError, ValueError, TypeError, KeyError) as exc:
        # Keep credentials, endpoint details, and upstream bodies out of the UI/logs.
        raise ModelError('Shared project service unavailable; check access, quota, and approved versions') from exc
