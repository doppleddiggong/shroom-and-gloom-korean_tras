"""Build the data-patch install ZIP from explicit inputs (never from the game tree).

Inputs (see BUILDING.md):
  .work/python.zip   official Python 3.12.10 embeddable (hash-pinned by bootstrap-tools.ps1)
  .work/pylib/       UnityPy and dependencies for cp312 win_amd64 (requirements.txt)
  artifacts/translations-data.json   from tools/datapatch/build_data.py
"""
from pathlib import Path, PurePosixPath
import hashlib, json, sys, zipfile

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/datapatch'))
from patcher import VERSION

TAG = f'v{VERSION}-beta.1'
PYTHON_HASH = '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3'
APP = 'ShroomKorean'
DOCS = ['README.md', 'GLOSSARY.md', 'TESTING.md', 'RELEASE_NOTES.md', 'THIRD_PARTY_NOTICES.md', 'LICENSE']
LICENSES = ['Jua-OFL.txt', 'NotoSansKR-OFL.txt', 'Project-MIT.txt', 'Upstream-CC-BY-NC-SA-4.0.txt']
# Audio export is never used; FMOD is proprietary and must not be redistributed.
EXCLUDE = ('fmod_toolkit/libfmod/', 'pyfmodex/', 'bin/', '__pycache__/')

BAT = '''@echo off
chcp 65001 >nul
cd /d "%~dp0"
"%~dp0python\\python.exe" -X utf8 "%~dp0patcher.py" {cmd}
echo.
pause
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    py = (ROOT / '.work/python.zip').read_bytes()
    if sha(py) != PYTHON_HASH:
        raise SystemExit('Unexpected Python embeddable ZIP')
    data = ROOT / 'artifacts/translations-data.json'
    if not data.exists():
        raise SystemExit('Run tools/build_catalog.py and tools/datapatch/build_data.py first')
    dest = ROOT / 'dist'
    dest.mkdir(exist_ok=True)
    out = dest / f'ShroomAndGloom-Korean-{TAG}-win-x64.zip'
    files = {}

    def put(z, name, blob):
        if name in files or '..' in PurePosixPath(name).parts:
            raise ValueError(name)
        info = zipfile.ZipInfo(name, (2026, 12, 10, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, blob)
        files[name] = sha(blob)

    with zipfile.ZipFile(out, 'w') as z, zipfile.ZipFile(ROOT / '.work/python.zip') as pz:
        for e in pz.infolist():
            if e.is_dir():
                continue
            blob = pz.read(e)
            if e.filename == 'python312._pth':
                blob = b'python312.zip\r\n.\r\nlib\r\n'
            put(z, f'{APP}/python/{e.filename}', blob)
        for path in sorted((ROOT / '.work/pylib').rglob('*')):
            rel = path.relative_to(ROOT / '.work/pylib').as_posix()
            if path.is_file() and not any(rel.startswith(x) or '/' + x in rel for x in EXCLUDE):
                put(z, f'{APP}/python/lib/{rel}', path.read_bytes())
        put(z, f'{APP}/patcher.py', (ROOT / 'tools/datapatch/patcher.py').read_bytes())
        put(z, f'{APP}/translations-data.json', data.read_bytes())
        put(z, f'{APP}/shroom-korean-jua', (ROOT / 'assets/shroom-korean-jua').read_bytes())
        put(z, f'{APP}/한글패치 설치.bat', BAT.format(cmd='install').replace('\n', '\r\n').encode())
        put(z, f'{APP}/한글패치 제거.bat', BAT.format(cmd='restore').replace('\n', '\r\n').encode())
        for name in DOCS:
            put(z, f'{APP}/docs/{name}', (ROOT / name).read_bytes())
        for name in LICENSES:
            put(z, f'{APP}/docs/licenses/{name}', (ROOT / 'licenses' / name).read_bytes())
        put(z, f'{APP}/docs/files.sha256.json', json.dumps(files, indent=1).encode() + b'\n')

    with zipfile.ZipFile(out) as check:
        if check.testzip():
            raise SystemExit('ZIP CRC validation failed')
        for name in check.namelist():
            low = name.lower()
            if low.endswith(('.assets', '.bundle', '.ress', 'gameassembly.dll', 'global-metadata.dat', 'fmod.dll')):
                raise SystemExit('Forbidden distribution file: ' + name)
    digest = sha(out.read_bytes())
    (dest / 'SHA256SUMS.txt').write_text(f'{digest}  {out.name}\n', encoding='utf-8', newline='\n')
    print(out.name, out.stat().st_size, 'bytes', len(files), 'files')
    print('sha256', digest)


if __name__ == '__main__':
    main()
