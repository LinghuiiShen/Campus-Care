"""Owner-only build of the pinned standalone project node; no administrator needed."""
import hashlib
import os
from pathlib import Path
import subprocess
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.27.3'
GO_SHA256 = '65efbc80fdc1fa2cd2631cad5b481777a68e8725f34e89f50fc6ac714e379b40'
TAGS = ','.join('ts_omit_' + x for x in ['taildrop', 'drive', 'ssh', 'webclient', 'clientupdate',
                                        'aws', 'kube', 'portlist', 'capture', 'tap', 'wakeonlan'])


def main():
    toolchain = Path.home() / '.local/opt/comp4431-go'
    go = toolchain / 'go/bin/go'
    if not go.is_file():
        archive = Path.home() / '.cache' / f'comp4431-go{VERSION}.tar.gz'
        archive.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(f'https://go.dev/dl/go{VERSION}.linux-amd64.tar.gz', archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != GO_SHA256:
            raise SystemExit('Go toolchain checksum mismatch')
        toolchain.mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive) as tar:
            for member in tar.getmembers():
                if (not (toolchain / member.name).resolve().is_relative_to(toolchain.resolve())
                        or member.issym() or member.islnk()):
                    raise SystemExit('Unsafe archive entry')
            tar.extractall(toolchain)
    version = subprocess.run([str(go), 'version'], capture_output=True, text=True, check=True).stdout
    if f'go{VERSION} ' not in version:
        raise SystemExit('The pinned Go toolchain version is required')
    output = Path.home() / '.local/share/campus-care-team/bin/campus-care-node'
    output.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    env = dict(os.environ, CGO_ENABLED='0', GOMAXPROCS='4', GOTOOLCHAIN='local')
    options = {'cwd': ROOT / 'deploy/user-node', 'env': env, 'check': True}
    subprocess.run([str(go), 'mod', 'verify'], **options)
    subprocess.run([str(go), 'test', '-p', '4', '-tags', TAGS, './...'], **options)
    subprocess.run([str(go), 'build', '-p', '4', '-trimpath', '-tags', TAGS,
                    '-ldflags=-s -w', '-o', str(output), '.'], **options)
    print('Built tested private project node: ' + str(output))
    print('Binary SHA256: ' + hashlib.sha256(output.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
