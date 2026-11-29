"""Probe the project API with fictional questions; never saves credentials."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from urllib.request import HTTPSHandler, ProxyHandler, Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.service import ChatService
from app.team_client import NoRedirect, TeamSettings


def probe(url, token_file, ca_file=''):
    settings = TeamSettings(url, str(token_file), ca_file=str(ca_file))
    settings.validate()
    request = Request(url.rstrip('/') + '/api/status',
                      headers={'Authorization': 'Bearer ' + settings.token()})
    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=settings.tls_context()), NoRedirect())
    with opener.open(request, timeout=10) as response:
        status = json.loads(response.read(100001))
    if status.get('model') != 'qwen3.8:27b' or status.get('thinking') is not False:
        raise ValueError('Unexpected deployed model settings')
    service = ChatService(settings)
    cases = [('en', 'What is the difference between a common cold and flu?'),
             ('zh-Hans', '普通感冒和流感有什么区别？'),
             ('zh-Hant', '普通傷風和流感有甚麼區別？')]
    results = []
    for language, question in cases:
        result = service.ask(question, language)
        if (result['mode'] != 'model' or result['language'] != language
                or result.get('team_provenance', {}).get('deployment_revision') != status['deployment_revision']):
            raise ValueError('A probe fell back or used an unexpected version')
        results.append({'question': question, 'requested_language': language, 'response': result})
    return {'checked_at_utc': datetime.now(timezone.utc).isoformat(),
            'scope': 'Connectivity and protocol smoke test; not medical validation or teammate-device verification.',
            'status': status, 'results': results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', required=True)
    parser.add_argument('--token-file', type=Path, required=True)
    parser.add_argument('--ca-file', type=Path, help='Owner-issued public project CA certificate, if used')
    parser.add_argument('--output', type=Path, default=Path('evaluation/team_api_smoke.json'))
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a new output path to preserve the previous probe')
    try:
        report = probe(args.url, args.token_file.expanduser(), args.ca_file.expanduser() if args.ca_file else '')
    except Exception:
        raise SystemExit('Project probe failed. Check access, approved versions and model readiness; no credential was printed.') from None
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print('Three-language protocol probe passed; report: ' + str(args.output))


if __name__ == '__main__':
    main()
