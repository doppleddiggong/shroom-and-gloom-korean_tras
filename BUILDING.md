# 소스 빌드와 배포

일반 설치에는 소스 빌드가 필요하지 않습니다. `README.md`의 설치 ZIP을 사용하세요.

## 번역만 수정

Python 3.12 이상에서 `python tools/build_catalog.py`를 실행합니다. 원문 텍스트 없이 공개된 키·해시·토큰 규칙으로 검사하고 `artifacts/translations.json`을 생성합니다. `translations/upstream.json`은 출처 확인용이며 빌드에 병합하지 않습니다.

## 데이터 패치 ZIP 빌드 (v0.2.x, 현재 배포 방식)

게임 0.7.3부터 메타데이터가 암호화되어 BepInEx 플러그인 대신 게임 데이터를 교체합니다. 저장소 루트에서 실행합니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/bootstrap-tools.ps1   # .work/python.zip (Python 3.12.10 embeddable, 해시 고정)
python -m venv .work/venv; .work/venv/Scripts/python -m pip install UnityPy==1.25.3
$env:SHROOM_GAME_PATH='C:\게임경로'
.work/venv/Scripts/python tools/inspect_assets.py; .work/venv/Scripts/python tools/catalog.py   # .work/inventory/ (원문 포함, 커밋 금지)
python tools/build_catalog.py
.work/venv/Scripts/python tools/datapatch/build_data.py                  # artifacts/translations-data.json
pip wheel --no-deps -w .work/wheels tpk_ar==0.2.4                        # 소스 배포만 있는 순수 Python 패키지
.work/venv/Scripts/python -m pip install --target .work/pylib --python-version 3.12 --platform win_amd64 --only-binary=:all: --implementation cp --find-links .work/wheels -r tools/datapatch/requirements.txt
.work/venv/Scripts/python tools/datapatch/package.py                     # dist/ShroomAndGloom-Korean-<버전>-win-x64.zip
```

- `build_data.py`는 v0.1.x 플러그인이 실행 중에 처리하던 조사 규칙을 정적 문장으로 바꿉니다. `[MULTIPLICITY_*][JOINER=*]` 순서를 게임의 영어식 순서로 되돌리고 조사 단어를 공백으로 만들며, 게임이 수량 1을 생략하는 문장에서는 수량 단위를 뺍니다.
- `package.py`는 명시한 파일만 모읍니다. 게임 에셋·번들·실행 파일과 FMOD 바이너리(`fmod.dll`, 재배포 불가)는 넣지 않으며, 들어 있으면 실패합니다.
- 패처(`tools/datapatch/patcher.py`)는 게임 0.7.3의 `resources.assets` 오브젝트 ID에 맞춰져 있습니다. 설치 전에 글꼴 이름을 확인하고, 다르면 파일을 쓰지 않고 중단합니다. 게임 업데이트로 ID가 바뀌면 `patcher.py` 상단의 상수를 갱신해야 합니다.
- 개발 중 테스트: `.work/venv/Scripts/python tools/datapatch/patcher.py install --game <게임경로> --data <translations-data.json과 shroom-korean-jua가 있는 폴더>`. 제거는 `restore`.

## BepInEx 플러그인 빌드 (v0.1.x 방식, 현재 보류)

로더가 현재 게임에서 동작하지 않아 배포하지 않습니다. 동작하는 게임 버전에서는 다음으로 빌드합니다.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File tools/build.ps1 -BepInExRoot 'C:\게임경로\BepInEx' -Package
```

부트스트랩이 받는 .NET SDK 8.0.425와 BepInEx 755를 사용하며, `BepInExRoot`는 BepInEx를 한 번 실행해 현재 버전의 `interop/`이 생성된 경로입니다.

## 새로운 게임 버전 검토

`tools/inspect_assets.py`와 `tools/catalog.py`는 저장소가 게임 폴더 안에 있을 때 소유한 게임의 영어 테이블을 `.work/inventory/`로 읽습니다. UnityPy 1.25.3이 필요합니다. `catalog.py`의 기존 데모 번역 후보 읽기는 선택 사항입니다. 추출 결과에는 원문이 있으므로 커밋하지 마세요.

새 원문과 기존 번역을 비교·교정한 뒤에만 `tools/export_schema.py`로 키·해시·토큰 구조를 갱신합니다. 해시만 바꾸면 오래된 번역을 새 버전에 억지로 적용할 수 있으므로 문구 검토 없이 실행하지 마세요. `preserved.json`의 해시가 바뀌어도 개별 검토가 필요합니다.

## 글꼴 재생성

일반 빌드는 이미 생성된 `assets/shroom-korean-jua`를 사용합니다. 재생성 도구는 `tools/build_font.py`이며 UnityPy 1.25.3, Pillow 12.3.0, fonttools 4.65.0, freetype-py 2.5.1, scipy 1.18.1, numpy 2.5.3을 사용했습니다. 템플릿은 데모 패치 v1.0.0의 `hakgyoansimnadeuri`를 `.work/upstream-package/`에 준비합니다. 글꼴 원본과 OFL 사본은 저장소에 포함되어 있습니다.

## GitHub 첫 배포

1. 빈 공개 저장소를 만들고 소스 ZIP의 **내용물**을 저장소 루트에 업로드합니다. `.work/`, 게임 폴더 전체, 로그와 interop DLL은 업로드하지 않습니다.
2. 릴리스 버전 태그로 **Pre-release**를 만듭니다. 제목과 본문에는 `RELEASE_NOTES.md`를 사용합니다.
3. 설치 ZIP 하나만 릴리스 첨부 파일로 올립니다. GitHub가 자동 생성하는 Source code ZIP과 TAR은 설치 파일이 아니라고 안내합니다.
4. 공개 페이지에서 설치 ZIP을 다시 받아 파일 해시와 설치 구조를 확인합니다.

실제 게시에는 게시할 GitHub 계정·저장소와 인증이 필요합니다. 로컬 패키지 생성만으로 GitHub에 게시되지는 않습니다.
