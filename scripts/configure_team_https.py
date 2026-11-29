"""Configure the dedicated project node HTTPS proxy; never enables Funnel."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('hostname', help='DNSName of the dedicated container node, not the host node')
    args = parser.parse_args()
    hostname = args.hostname.rstrip('.')
    if not re.fullmatch(r'campus-care-project(?:-[0-9]+)?\.[a-z0-9-]+\.ts\.net', hostname):
        parser.error('Use the dedicated campus-care-project node DNS name')
    env_file = ROOT / 'deploy/team/host.env'
    lines = env_file.read_text().splitlines()
    private_line = next(line.partition('=')[2] for line in lines if line.startswith('PRIVATE_DIR='))
    private = Path(private_line.strip("'"))
    config = {'TCP': {'443': {'HTTPS': True}},
              'Web': {hostname + ':443': {'Handlers': {'/': {'Proxy': 'http://127.0.0.1:8770'}}}},
              'AllowFunnel': {hostname + ':443': False}}
    (private / 'serve/serve.json').write_text(json.dumps(config, indent=2) + '\n')
    env_file.write_text('\n'.join('TEAM_PUBLIC_HOST=' + hostname if line.startswith('TEAM_PUBLIC_HOST=')
                                  else line for line in lines) + '\n')
    print('Configured private HTTPS for the dedicated project node; Funnel remains disabled.')
    print('Recreate the gateway to apply its hostname allowlist before sharing access.')


if __name__ == '__main__':
    main()
