"""Install bounded project user services without modifying system services."""
import os
from pathlib import Path
import subprocess
import sys
import shutil

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = Path.home() / '.local/share/campus-care-team'


def quote(value):
    return '"' + str(value).replace('\\', '\\\\').replace('"', '\\"').replace('%', '%%') + '"'


def main():
    if not (PRIVATE / 'members.json').is_file():
        raise SystemExit('Prepare the private member registry before installing user services')
    if not (PRIVATE / 'bin/campus-care-node').is_file():
        raise SystemExit('Build the dedicated project node before installing user services')
    (PRIVATE / 'node').mkdir(mode=0o700, exist_ok=True)
    (PRIVATE / 'node').chmod(0o700)
    sys.path.insert(0, str(ROOT))
    from app.team_protocol import deployment_revision
    revision = deployment_revision()
    runtime = PRIVATE / 'releases' / revision
    if not runtime.exists():
        runtime.mkdir(parents=True, mode=0o700)
        for directory in ['app', 'knowledge']:
            shutil.copytree(ROOT / directory, runtime / directory,
                            ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    (PRIVATE / 'active-release').write_text(revision + '\n')
    (PRIVATE / 'active-release').chmod(0o600)
    units = Path.home() / '.config/systemd/user'
    units.mkdir(parents=True, exist_ok=True)
    for role in ['gateway', 'node']:
        name = 'comp4431-team-' + role + '.service'
        command = ' '.join(map(quote, [sys.executable, ROOT / 'scripts/run_user_sandbox.py', role]))
        body = f'''[Unit]
Description=Campus Care isolated project {role}
After=network.target

[Service]
Type=simple
ExecStart={command}
NoNewPrivileges=yes
RestrictSUIDSGID=yes
UMask=0077
MemoryMax=256M
TasksMax=64
CPUAffinity={min(os.sched_getaffinity(0))}
LimitNOFILE=256
Restart=on-failure
RestartSec=5
TimeoutStopSec=8
'''
        target = units / name
        if target.exists() and 'Description=Campus Care isolated project ' not in target.read_text():
            raise SystemExit('An existing different unit needs review: ' + name)
        target.write_text(body)
        target.chmod(0o600)
    subprocess.run(['systemctl', '--user', 'daemon-reload'], check=True)
    print('Installed owner user units; no service started or enabled for automatic login.')
    print('Start: systemctl --user start comp4431-team-gateway comp4431-team-node')
    print('HTTPS remains closed until the owner creates the private node/https-enabled marker.')


if __name__ == '__main__':
    main()
