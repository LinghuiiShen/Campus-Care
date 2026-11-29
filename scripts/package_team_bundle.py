"""Build a minimal team source archive; no runtime env, models or experiment outputs."""
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
TOP = ['README.md', 'PROJECT_SPEC.md', 'MODEL_SETUP.md', 'COLLABORATION.md', 'AGENTS.md',
       '.gitignore', '.dockerignore', 'TEAM_SETUP.md']
PATTERNS = {
    'app': {'py', 'js', 'css', 'html'},
    'tests': {'py'},
    'scripts': {'py'},
    'config': {'example'},
    'knowledge': {'md', 'json', 'jsonl', 'txt', 'html', 'pdf'},
}


def selected_files():
    paths = [ROOT / name for name in TOP]
    paths += [ROOT / 'evaluation/README.md', ROOT / 'evaluation/dev_cases.json',
              ROOT / 'evaluation/campus_scope_dev_cases.json',
              ROOT / 'evaluation/source_fidelity_dev_cases.json', ROOT / 'evaluation/followup_dev_cases.json',
              ROOT / 'evaluation/dialogue_flow_dev_cases.json', ROOT / 'evaluation/topic_expansion_dev_cases.json',
              ROOT / 'evaluation/intake_review_dev_cases.json', ROOT / 'evaluation/dialogue_policy_dev_cases.json',
              ROOT / 'evaluation/helpful_coverage_dev_cases.json', ROOT / 'evaluation/common_health_dev_cases.json']
    paths += [ROOT / 'deploy/team' / name for name in
              ['Dockerfile', 'compose.yaml', 'manage.sh', 'serve/serve.json']]
    paths += [ROOT / 'deploy/user-node' / name for name in
              ['go.mod', 'go.sum', 'main.go', 'main_test.go']]
    for directory, extensions in PATTERNS.items():
        for path in (ROOT / directory).rglob('*'):
            if (path.is_file() and not path.is_symlink()
                    and path.suffix.lower().lstrip('.') in extensions
                    and not any(part in {'private', '__pycache__', '.git', '.venv'}
                                for part in path.relative_to(ROOT).parts)
                    and not path.name.startswith('.env')):
                paths.append(path)
    for path in paths:
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            raise ValueError(f'Unsafe or missing source path: {path.relative_to(ROOT)}')
    return sorted(set(paths))


def main():
    files = selected_files()
    output = ROOT / 'dist/campus-care-team.zip'
    output.parent.mkdir(exist_ok=True)
    manifest = {'purpose': 'Minimal local-development source bundle; remote access not configured.',
                'excludes': ['runtime .env', 'model weights', 'member identities', 'experiment outputs'],
                'files': []}
    with ZipFile(output, 'w', compression=ZIP_DEFLATED, compresslevel=6) as archive:
        for path in files:
            data = path.read_bytes()
            relative = path.relative_to(ROOT).as_posix()
            archive.writestr('campus-care/' + relative, data)
            manifest['files'].append({'path': relative, 'sha256': hashlib.sha256(data).hexdigest()})
        archive.writestr('campus-care/TEAM_BUNDLE_MANIFEST.json',
                         json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({'archive': str(output), 'source_files': len(files),
                      'size_bytes': output.stat().st_size,
                      'sha256': hashlib.sha256(output.read_bytes()).hexdigest()}))


if __name__ == '__main__':
    main()
