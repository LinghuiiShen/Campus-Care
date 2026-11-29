"""Prepare owner-only credentials and a CLOSED deployment. Never prints tokens."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import secrets

ROOT = Path(__file__).resolve().parents[1]


def private_write(path, text):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as stream:
        stream.write(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-dir', type=Path, default=Path.home() / '.local/share/campus-care-team')
    parser.add_argument('--models-dir', type=Path, default=Path.home() / '.local/share/ollama/models')
    args = parser.parse_args()
    private = args.private_dir.expanduser().resolve()
    models = args.models_dir.expanduser().resolve()
    env_file = ROOT / 'deploy/team/host.env'
    if env_file.exists() or private.exists():
        parser.error('Host preparation already exists; inspect it instead of overwriting credentials')
    if not models.is_dir():
        parser.error('The existing Ollama model directory was not found')
    for path in [str(private), str(models)]:
        if re.search(r"[\n\r'$]", path):
            parser.error('Configuration paths may not contain quotes, newlines, or dollar signs')
    old_umask = os.umask(0o077)
    try:
        private.mkdir(parents=True, mode=0o700)
        (private / 'serve').mkdir(mode=0o755)
        (private / 'serve').chmod(0o755)
        private_write(private / 'serve/serve.json', '{"TCP": {}, "Web": {}, "AllowFunnel": {}}\n')
        # This file contains no credential; the capability-free Tailscale container must read it.
        (private / 'serve/serve.json').chmod(0o644)
        records = []
        for member in ['owner', 'teammate-one', 'teammate-two']:
            token = secrets.token_hex(32)
            private_write(private / (member + '.token'), token + '\n')
            records.append({'id': member, 'token_sha256': hashlib.sha256(token.encode()).hexdigest(),
                            'experiments': ['baseline']})
        private_write(private / 'members.json', json.dumps({'members': records}, indent=2) + '\n')
        private_write(env_file, f"PROJECT_UID={os.getuid()}\nPROJECT_GID={os.getgid()}\n"
                      f"PRIVATE_DIR='{private}'\nOLLAMA_MODEL_DIR='{models}'\nTEAM_PUBLIC_HOST=\n")
    finally:
        os.umask(old_umask)
    print('Prepared CLOSED deployment; no service started and no port opened.')
    print('Private member files: ' + str(private))
    print('Host configuration: ' + str(env_file))
    print('Give each teammate only their own token file through a private channel after access checks.')


if __name__ == '__main__':
    main()
