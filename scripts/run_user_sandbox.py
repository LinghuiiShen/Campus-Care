"""Fixed owner-side sandbox launchers; no Docker, sudo, shell or remote commands."""
import argparse
import os
from pathlib import Path
import shutil
import re

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = Path.home() / '.local/share/campus-care-team'


def sandbox_command(role):
    bwrap = shutil.which('bwrap')
    if not bwrap:
        raise ValueError('Bubblewrap is required for the owner-side sandbox')
    args = [bwrap, '--unshare-user', '--uid', '0', '--gid', '0', '--unshare-pid',
            '--unshare-ipc', '--unshare-uts', '--unshare-cgroup-try', '--new-session',
            '--die-with-parent', '--cap-drop', 'ALL', '--clearenv',
            '--proc', '/proc', '--dev', '/dev', '--tmpfs', '/tmp',
            '--setenv', 'HOME', '/tmp', '--setenv', 'PATH', '/usr/bin:/bin',
            '--setenv', 'LANG', 'C.UTF-8', '--setenv', 'PYTHONDONTWRITEBYTECODE', '1']
    # Share networking solely for fixed local project connections. tsnet does
    # not forward unknown inbound ports to this host network namespace.
    for name in ['resolv.conf', 'hosts', 'nsswitch.conf']:
        path = Path('/etc') / name
        if path.exists():
            args += ['--ro-bind', str(path), str(path)]
    args += ['--ro-bind', '/etc/ssl/certs', '/etc/ssl/certs']
    if role == 'gateway':
        release = (PRIVATE / 'active-release').read_text().strip()
        if not re.fullmatch(r'[a-f0-9]{64}', release):
            raise ValueError('Invalid approved release identity')
        runtime = PRIVATE / 'releases' / release
        args += ['--ro-bind', '/usr', '/usr', '--symlink', 'usr/bin', '/bin',
                 '--symlink', 'usr/lib', '/lib', '--symlink', 'usr/lib64', '/lib64',
                 '--ro-bind', str(runtime / 'app'), '/app/app',
                 '--ro-bind', str(runtime / 'knowledge'), '/app/knowledge',
                 '--ro-bind', str(PRIVATE / 'members.json'), '/run/project/members.json',
                 '--chdir', '/app', '/usr/bin/python3', '-m', 'app.team_gateway',
                 '--members-file', '/run/project/members.json']
    else:
        binary = PRIVATE / 'bin/campus-care-node'
        if not binary.is_file():
            raise ValueError('Build the pinned project node binary first')
        args += ['--setenv', 'GOMAXPROCS', '1', '--setenv', 'GOMEMLIMIT', '160MiB',
                 '--setenv', 'TS_NO_LOGS_NO_SUPPORT', 'true',
                 '--ro-bind', str(binary), '/app/campus-care-node',
                 '--bind', str(PRIVATE / 'node'), '/state',
                 '/app/campus-care-node', '--state-dir', '/state']
    return args


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('role', choices=['gateway', 'node'])
    args = parser.parse_args()
    command = sandbox_command(args.role)
    os.execv(command[0], command)


if __name__ == '__main__':
    main()
