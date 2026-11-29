"""Content identities for approved project evidence and deployed code."""
import hashlib

from .retrieval import ROOT


def revision(paths):
    digest = hashlib.sha256()
    for name in paths:
        data = (ROOT / name).read_bytes()
        digest.update(name.encode() + b'\0' + str(len(data)).encode() + b'\0' + data)
    return digest.hexdigest()


def knowledge_revision():
    return revision(['knowledge/sources.json', 'knowledge/chunks.jsonl'])


def deployment_revision():
    # Discover application modules/assets so new optional stages cannot silently
    # share an experiment identity with a different pipeline. Exclude bytecode,
    # runtime configuration and credentials; ordering is stable across hosts.
    paths = sorted(path.relative_to(ROOT).as_posix()
                   for path in (ROOT / 'app').rglob('*')
                   if path.is_file() and not path.is_symlink()
                   and path.suffix in {'.py', '.js', '.html', '.css'}
                   and '__pycache__' not in path.parts)
    return revision(paths + ['knowledge/sources.json', 'knowledge/chunks.jsonl'])
