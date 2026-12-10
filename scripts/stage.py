"""Stage the requested native packages with source and customization provenance."""
import hashlib
import json
from pathlib import Path
import shutil
import sys

root = Path(__file__).resolve().parents[1]
build_id, target, bundles = sys.argv[1:]
extensions = {'deb': '.deb', 'rpm': '.rpm', 'appimage': '.appimage',
              'dmg': '.dmg', 'nsis': '.exe', 'msi': '.msi'}
bundled = root / 'source' / 'target' / target / 'release' / 'bundle'
output = root / 'packages'
output.mkdir(exist_ok=True)

for bundle in bundles.split(','):
    files = [path for path in (bundled / bundle).iterdir()
             if path.is_file() and path.suffix.lower() == extensions[bundle]]
    if len(files) != 1:
        raise SystemExit(f'Expected one {bundle} installer, found {len(files)}')
    path = files[0]
    shutil.copyfile(path, output / f'{path.stem}-{build_id}{path.suffix}')

provenance = {
    'source': json.loads((root / 'sources.lock.json').read_text()),
    'customization': json.loads((root / '.kv-customize.json').read_text()),
    'files': {path.name: hashlib.file_digest(path.open('rb'), 'sha256').hexdigest()
              for path in sorted(output.iterdir()) if path.is_file()},
}
(output / f'provenance-{build_id}.json').write_text(json.dumps(provenance, indent=2) + '\n')
shutil.copyfile(root / 'NOTICE.md', output / f'NOTICE-{build_id}.md')
