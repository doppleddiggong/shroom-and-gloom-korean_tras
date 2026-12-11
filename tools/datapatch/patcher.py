"""Shroom and Gloom Korean data patcher.

Modifies the user's own game files in place (no code injection), keeping a
backup of every original file so the change can be reverted:

* English string tables -> Korean (only where the original text hash matches)
* Chinese fallback TMP font in resources.assets -> Korean SDF font
* Fallback links that pointed at the other Chinese font -> the Korean font
* Addressables catalog CRC of the modified bundle -> 0 (disabled check)

Usage: patcher.py install|restore [--game PATH] [--data DIR]
"""
import argparse, hashlib, json, os, re, shutil, sys
from pathlib import Path

import UnityPy

HERE = Path(__file__).resolve().parent
VERSION = '0.2.1'
BACKUP_DIR = 'ShroomKorean-backup'
STATE_FILE = 'ShroomKorean-state.json'

AA = 'Shroom and Gloom_Data/StreamingAssets/aa'
EN_BUNDLE = AA + '/StandaloneWindows64/localization-string-tables-english(en)_assets_all.bundle'
SHARED_BUNDLE = AA + '/StandaloneWindows64/localization-assets-shared_assets_all.bundle'
CATALOG = AA + '/catalog.json'
RESOURCES = 'Shroom and Gloom_Data/resources.assets'
SHARED1 = 'Shroom and Gloom_Data/sharedassets1.assets'
MODIFIED = [EN_BUNDLE, CATALOG, RESOURCES, SHARED1]

# resources.assets object ids (game 0.7.5)
KO_FONT = 43515          # NotoSansSC-Bold SDF -> Korean
KO_ATLAS = 4061          # its atlas texture
KO_MATERIAL = 1          # its material
CONDENSED = 43511        # falls back to sharedassets0 NotoSansSC-Regular (2, 27)
COMICRAFT = (43507, 43508)  # fall back to WDXLLubrifontSC only
SHARED1_CONDENSED_OUTLINE = 299  # falls back to (5, 27); (4, x) is resources.assets

MULT_JOINER = re.compile(r'(\[MULTIPLICITY_[A-Z_]+\])(\[JOINER=WORD_[A-Z_]+\])')
JOINER_WORD = re.compile(r'\[JOINER=(WORD_[A-Z_]+)\]')
COUNTER = re.compile(r'(\[P[0-9]*NUM\])(장|마리|회)')


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def log(*a):
    print(*a, flush=True)


# ---------------------------------------------------------------- strings
def adapt_for_data_mode(translations, english):
    """Bake the old plugin's runtime grammar handling into static text.

    The game resolves [JOINER=W][MULTIPLICITY_X] English-style: the joiner
    word appears before the target, only when the target is not empty.
    Korean particles follow the noun, so the joiner word is blanked and
    the particle is carried by the target text itself where possible.
    """
    joiners = set()
    for key, entry in translations.items():
        text = entry['Text']
        text = MULT_JOINER.sub(lambda m: m.group(2) + m.group(1), text)
        joiners.update(JOINER_WORD.findall(text))
        entry['Text'] = text
    for key, entry in translations.items():
        src_en = english.get(key, '')
        # "Make [PNUM][HEXCODE]..." hides a count of one: no orphan counter.
        if re.search(r'\[P[0-9]*NUM\]\[', src_en):
            entry['Text'] = COUNTER.sub(r'\1', entry['Text'])
    for word in joiners:
        k = 'Card/' + word
        if k in translations:
            translations[k]['Text'] = ' '
    return joiners


def patch_strings(game: Path, src_bundle: Path, translations, out: Path):
    shared = UnityPy.load(str(game / SHARED_BUNDLE))
    keys = {}
    for obj in shared.objects:
        if obj.type.name == 'MonoBehaviour':
            t = obj.read_typetree()
            if 'm_Entries' in t and 'm_TableCollectionName' in t:
                keys[t['m_TableCollectionName']] = {e['m_Id']: e['m_Key'] for e in t['m_Entries']}
    env = UnityPy.load(str(src_bundle))
    applied = skipped = 0
    for obj in env.objects:
        if obj.type.name != 'MonoBehaviour':
            continue
        t = obj.read_typetree()
        if 'm_TableData' not in t:
            continue
        table = t['m_Name'][:-3] if t['m_Name'].endswith('_en') else t['m_Name']
        for e in t['m_TableData']:
            en = e['m_Localized']
            if not en:
                continue
            key = table + '/' + (keys.get(table, {}).get(e['m_Id']) or '@' + str(e['m_Id']))
            tr = translations.get(key)
            if not tr:
                continue
            if sha(en.encode('utf-8')) != tr['SourceHash']:
                skipped += 1
                continue
            e['m_Localized'] = tr['Text']
            applied += 1
        obj.save_typetree(t)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(env.file.save(packer='lz4'))
    return applied, skipped


def zero_catalog_crc(src: Path, out: Path, bundle_name: str):
    import base64
    c = json.loads(src.read_text('utf-8'))
    ids = c['m_InternalIds']
    target = next(i for i, x in enumerate(ids) if x.endswith(bundle_name))
    ex = bytearray(base64.b64decode(c['m_ExtraDataString']))
    # Each bundle's options JSON is UTF-16; replace the digits in place with
    # "0" + spaces so no length prefix or offset changes. All local bundles
    # are covered: only the one we rewrite needs it, but the CRC of a bundle
    # is only meaningful for downloads and a mismatch hard-fails loading.
    text = ex.decode('latin-1')
    count = 0
    pat = re.compile('"\x00m\x00_\x00C\x00r\x00c\x00"\x00:\x00((?:[0-9]\x00)+)')
    def repl(m):
        nonlocal count
        count += 1
        digits = m.group(1)
        return m.group(0)[:-len(digits)] + '0\x00' + ' \x00' * (len(digits) // 2 - 1)
    text = pat.sub(repl, text)
    ex = text.encode('latin-1')
    c['m_ExtraDataString'] = base64.b64encode(ex).decode()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(c, separators=(',', ':')), encoding='utf-8')
    return count


# ---------------------------------------------------------------- fonts
def load_font_bundle(path: Path):
    env = UnityPy.load(str(path))
    font = tex = mat = node = None
    for o in env.objects:
        if o.type.name == 'MonoBehaviour':
            font = o.read_typetree(); node = o.serialized_type.node
        elif o.type.name == 'Texture2D':
            tex = o.read()
        elif o.type.name == 'Material':
            mat = o.read_typetree()
    return font, tex, mat, node


def patch_fonts(src_res: Path, src_shared1: Path, font_bundle: Path, out_res: Path, out_shared1: Path):
    kfont, ktex, kmat, node = load_font_bundle(font_bundle)
    env = UnityPy.load(str(src_res))
    objs = {o.path_id: o for o in env.objects}

    # Font asset: take Korean glyph data, keep identity and references.
    t = objs[KO_FONT].read_typetree(node)
    for k in ('m_FaceInfo', 'm_GlyphTable', 'm_CharacterTable', 'm_UsedGlyphRects', 'm_FreeGlyphRects',
              'm_AtlasWidth', 'm_AtlasHeight', 'm_AtlasPadding', 'm_AtlasRenderMode',
              'm_KerningTable', 'm_FontFeatureTable', 'm_CreationSettings', 'm_fontInfo', 'm_glyphInfoList'):
        if k in kfont:
            t[k] = kfont[k]
    t['m_AtlasPopulationMode'] = 0
    t['m_FallbackFontAssetTable'] = []
    objs[KO_FONT].save_typetree(t, node)

    # Atlas texture: Korean Alpha8 SDF, stored inline.
    tex = objs[KO_ATLAS].read()
    tex.m_Width, tex.m_Height = ktex.m_Width, ktex.m_Height
    tex.m_TextureFormat = ktex.m_TextureFormat
    tex.m_CompleteImageSize = len(ktex.image_data)
    tex.m_MipCount = 1
    tex.image_data = ktex.image_data
    tex.m_StreamData.offset = 0
    tex.m_StreamData.size = 0
    tex.m_StreamData.path = ''
    tex.save()

    # Material: SDF scale/size must match the new atlas.
    m = objs[KO_MATERIAL].read_typetree()
    kf = dict(kmat['m_SavedProperties']['m_Floats'])
    floats = m['m_SavedProperties']['m_Floats']
    for i, (name, value) in enumerate(floats):
        if name in ('_GradientScale', '_TextureWidth', '_TextureHeight', '_WeightNormal', '_WeightBold',
                    '_ScaleRatioA', '_ScaleRatioB', '_ScaleRatioC'):
            if name in kf:
                floats[i] = (name, kf[name])
    m['m_SavedProperties']['m_Floats'] = floats
    objs[KO_MATERIAL].save_typetree(m)

    # Fallback links.
    def relink(o, replace=None, append=True):
        ft = o.read_typetree(node)
        table = ft['m_FallbackFontAssetTable']
        new = []
        for x in table:
            if replace and (x['m_FileID'], x['m_PathID']) == replace[0]:
                x = {'m_FileID': replace[1][0], 'm_PathID': replace[1][1]}
            if (x['m_FileID'], x['m_PathID']) not in [(y['m_FileID'], y['m_PathID']) for y in new]:
                new.append(x)
        if append and not any(y['m_PathID'] == KO_FONT for y in new):
            new.append({'m_FileID': 0, 'm_PathID': KO_FONT})
        ft['m_FallbackFontAssetTable'] = new
        o.save_typetree(ft, node)

    relink(objs[CONDENSED], replace=((2, 27), (0, KO_FONT)))
    for pid in COMICRAFT:
        relink(objs[pid])
    out_res.parent.mkdir(parents=True, exist_ok=True)
    out_res.write_bytes(env.file.save())

    env1 = UnityPy.load(str(src_shared1))
    sf = list(env1.files.values())[0]
    res_index = 1 + [e.path for e in sf.externals].index('resources.assets')
    o = {x.path_id: x for x in env1.objects}[SHARED1_CONDENSED_OUTLINE]
    ft = o.read_typetree(node)
    seen, new = set(), []
    for x in ft['m_FallbackFontAssetTable']:
        if (x['m_FileID'], x['m_PathID']) == (5, 27):
            x = {'m_FileID': res_index, 'm_PathID': KO_FONT}
        if (x['m_FileID'], x['m_PathID']) not in seen:
            seen.add((x['m_FileID'], x['m_PathID'])); new.append(x)
    ft['m_FallbackFontAssetTable'] = new
    o.save_typetree(ft, node)
    out_shared1.write_bytes(env1.file.save())


# ---------------------------------------------------------------- commands
def backup_path(game, rel):
    return game / BACKUP_DIR / rel


def read_state(game):
    path = game / BACKUP_DIR / STATE_FILE
    return json.loads(path.read_text('utf-8')) if path.exists() else None


def is_running():
    try:
        import subprocess
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Shroom and Gloom.exe'],
                             capture_output=True, text=True, errors='ignore').stdout
        return 'Shroom and Gloom.exe' in out
    except Exception:
        return False


def check_layout(game: Path, data: Path):
    """Refuse to write anything if the game files are not the layout this patch targets."""
    node = load_font_bundle(data / 'shroom-korean-jua')[3]
    objs = {o.path_id: o for o in UnityPy.load(str(game / RESOURCES)).objects}
    expected = {KO_FONT: 'NotoSansSC-Bold SDF', CONDENSED: 'Tom Chalky - BobbyJonesSoft-Condensed',
                COMICRAFT[0]: 'Comicraft - CCDuskTillDawnOutline', COMICRAFT[1]: 'Comicraft - CCDuskTillDawnBuried'}
    for pid, name in expected.items():
        try:
            actual = objs[pid].read_typetree(node)['m_Name']
        except Exception:
            actual = None
        if actual != name:
            raise SystemExit(f'이 게임 버전은 지원하지 않습니다 (글꼴 {pid}: {actual!r}). 최신 한글 패치를 확인하세요.')


def install(game: Path, data: Path):
    if is_running():
        raise SystemExit('게임을 완전히 종료한 뒤 다시 실행하세요.')
    state = read_state(game)
    # A file is "original" unless it is exactly what this patcher wrote last time.
    # After a Steam update the new game file becomes the new original.
    for rel in MODIFIED:
        current = sha((game / rel).read_bytes())
        b = backup_path(game, rel)
        if state and current == state['patched'].get(rel) and b.exists():
            continue
        b.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(game / rel, b)
        log('원본 백업:', rel)
    tmp_game = game / BACKUP_DIR
    check_layout(tmp_game, data)
    original = {rel: sha(backup_path(game, rel).read_bytes()) for rel in MODIFIED}

    # Prepared by build_data.py: grammar already adapted for static text.
    translations = json.loads((data / 'translations-data.json').read_text('utf-8'))
    tmp = game / BACKUP_DIR / 'build'
    applied, skipped = patch_strings(game, backup_path(game, EN_BUNDLE), translations, tmp / EN_BUNDLE)
    log(f'문구: {applied}개 적용, {skipped}개는 원문이 바뀌어 영어로 유지')
    if applied == 0:
        shutil.rmtree(tmp, ignore_errors=True)
        raise SystemExit('적용할 수 있는 번역이 없습니다. 게임 버전에 맞는 패치인지 확인하세요.')
    n = zero_catalog_crc(backup_path(game, CATALOG), tmp / CATALOG, 'english(en)_assets_all.bundle')
    log(f'카탈로그: 번들 CRC 검사 {n}개 해제')
    patch_fonts(backup_path(game, RESOURCES), backup_path(game, SHARED1), data / 'shroom-korean-jua',
                tmp / RESOURCES, tmp / SHARED1)
    log('글꼴: 한글 보조 글꼴 설치')
    patched = {}
    for rel in MODIFIED:
        shutil.copyfile(tmp / rel, game / rel)
        patched[rel] = sha((game / rel).read_bytes())
    shutil.rmtree(tmp)
    (game / BACKUP_DIR / STATE_FILE).write_text(
        json.dumps({'version': VERSION, 'original': original, 'patched': patched}, indent=2), encoding='utf-8')
    log(f'설치 완료 (한글 패치 {VERSION}). 게임 언어를 English로 설정하세요.')


def restore(game: Path):
    if is_running():
        raise SystemExit('게임을 완전히 종료한 뒤 다시 실행하세요.')
    state = read_state(game)
    if not state:
        raise SystemExit('설치된 한글 패치 기록이 없습니다. (이미 제거되었거나 설치되지 않음)')
    for rel in MODIFIED:
        b = backup_path(game, rel)
        current = sha((game / rel).read_bytes())
        if current == state['patched'].get(rel) and b.exists():
            shutil.copyfile(b, game / rel)
            log('원본 복원:', rel)
        elif current == state['original'].get(rel):
            log('이미 원본:', rel)
        else:
            # Steam replaced it after patching: it is newer than our backup.
            log('게임 업데이트로 이미 교체됨 (유지):', rel)
    shutil.rmtree(game / BACKUP_DIR, ignore_errors=True)
    log('제거 완료. 게임이 원래 상태로 돌아갔습니다.')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('command', choices=['install', 'restore'])
    ap.add_argument('--game', default=str(HERE.parent))
    ap.add_argument('--data', default=str(HERE))
    a = ap.parse_args()
    game = Path(a.game)
    if not (game / 'Shroom and Gloom.exe').exists():
        raise SystemExit('Shroom and Gloom.exe를 찾을 수 없습니다: ' + str(game))
    if a.command == 'install':
        install(game, Path(a.data))
    else:
        restore(game)


if __name__ == '__main__':
    main()
