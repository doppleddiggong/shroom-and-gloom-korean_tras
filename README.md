# Shroom and Gloom 얼리 액세스 한국어 패치

Windows Steam **0.7.3 / 빌드 27063374**(0.7.4 패치 노트 시점)용 비공식 유저 한글화입니다. 현재 버전은 **v0.2.0-beta.1**입니다.

카드 이름과 효과, 키워드 툴팁, 적, 대화, UI를 번역합니다. 번역 문구 3,151개를 수록했으며, 제작진 이름·기호·키 이름·의도적인 글자 깨짐 연출 등 92개는 원문을 유지합니다. 모든 카드 조합과 후반 이벤트를 실기 검증한 것은 아닙니다.

> **임시 패치 안내:** 개발사는 0.7.4 패치 노트에서 한국어 등 추가 언어 요청을 확인했으며, 정식 출시(1.0)까지 가능한 많은 언어를 지원하겠다고 밝혔습니다. 이 패치는 **공식 한국어 지원 전까지 쓰는 비공식 임시 패치**입니다. 공식 한국어가 나오면 이 패치를 제거하고 공식 번역을 사용하세요.
>
> “For all the players that have requested other translations, we've heard you, and have been so happy to hear that we have dedicated communities around the world waiting to play the game in their native languages. Special shout out to the French, Korean, Spanish and Italian Shroomers that have been showing their support for the project. We appreciate you all, and thank you for your patience. We hope we will be able to support as many languages as we possibly can by the time Shroom and Gloom reaches 1.0.” — Shroom and Gloom 0.7.4 패치 노트 중

> **v0.2.0부터 설치 방식이 바뀌었습니다.** 게임 0.7.3부터 메타데이터가 암호화되어 BepInEx 기반 패치(v0.1.x)가 동작하지 않습니다. 이번 버전은 로더 없이 **게임의 영어 문구 데이터와 보조 글꼴을 직접 한국어로 교체**합니다. 기존 v0.1.x를 설치했다면 먼저 아래 ‘이전 버전 정리’를 진행하세요.

## 설치

1. 게임을 완전히 종료합니다.
2. Releases에서 `ShroomAndGloom-Korean-v0.2.0-beta.1-win-x64.zip`을 받습니다. GitHub의 `Source code (zip)`은 설치 파일이 아닙니다.
3. Steam 라이브러리 → 게임 우클릭 → 관리 → 로컬 파일 탐색을 엽니다.
4. ZIP 안의 `ShroomKorean` 폴더를 `Shroom and Gloom.exe`가 있는 폴더에 그대로 풀어 넣습니다.
5. `ShroomKorean\한글패치 설치.bat`을 실행합니다. ‘설치 완료’가 나오면 창을 닫습니다.
6. 게임을 실행하고 언어를 **English**로 설정합니다. 영어 문구 자리에 한국어가 들어가는 방식입니다.

Python 등 별도 프로그램을 설치할 필요가 없습니다(패처 실행용 Python이 동봉되어 있습니다). 설치 과정에 인터넷 연결이 필요하지 않습니다.

```text
Shroom and Gloom.exe
ShroomKorean/
  한글패치 설치.bat
  한글패치 제거.bat
  patcher.py, translations-data.json, shroom-korean-jua
  python/            (패처 실행용 Python 3.12)
  docs/
ShroomKorean-backup/  (설치 시 자동 생성되는 원본 백업)
```

## 수정하는 게임 파일

설치 시 아래 4개 파일의 원본을 `ShroomKorean-backup/`에 보관한 뒤 수정합니다. 저장 파일은 건드리지 않습니다.

| 파일 | 변경 내용 |
|---|---|
| `StreamingAssets/aa/StandaloneWindows64/localization-string-tables-english(en)_assets_all.bundle` | 영어 문구 → 한국어 (원문 해시가 일치하는 항목만) |
| `StreamingAssets/aa/catalog.json` | 수정한 번들이 로드되도록 로컬 번들 CRC 검사 해제 |
| `resources.assets` | 중국어 보조 글꼴(NotoSansSC-Bold)을 한글 글꼴로 교체, 보조 글꼴 연결 정리 |
| `sharedassets1.assets` | 보조 글꼴 연결을 한글 글꼴로 변경 |

그래서 이 패치를 설치한 상태에서는 **중국어(간체) 표시가 깨집니다.** 중국어로 플레이하려면 패치를 제거하세요.

## 제거와 업데이트

- **제거:** 게임을 종료하고 `ShroomKorean\한글패치 제거.bat`을 실행합니다. 백업해 둔 원본으로 되돌린 뒤 백업 폴더를 지웁니다. 이후 `ShroomKorean` 폴더도 지워도 됩니다. Steam의 ‘게임 파일 무결성 확인’으로도 원본을 복구할 수 있습니다.
- **게임 업데이트 후:** Steam이 수정된 파일을 새 원본으로 덮어쓰면 한글이 사라집니다. `한글패치 설치.bat`을 다시 실행하면 새 파일을 원본으로 백업하고 다시 적용합니다. 원문이 바뀐 문구는 해시 검사에 따라 영어로 남습니다. 게임 구조가 크게 바뀌어 글꼴 위치가 다르면 패처가 아무 파일도 쓰지 않고 중단하므로, 새 패치를 기다려 주세요.
- **패치 업데이트:** 새 ZIP의 `ShroomKorean` 폴더로 덮어쓴 뒤 `한글패치 설치.bat`을 다시 실행합니다.
- 제거는 패처가 쓴 그대로인 파일만 되돌립니다. 그 사이 Steam 업데이트로 바뀐 파일은 건드리지 않습니다.

### 이전 버전(v0.1.x, BepInEx) 정리

게임 폴더에서 `winhttp.dll`, `doorstop_config.ini`, `.doorstop_version`, `dotnet/`, `BepInEx/`, `ShroomKorean-docs/`를 삭제합니다. 다른 BepInEx 모드를 쓰고 있다면 `BepInEx/plugins/ShroomKorean`만 지우세요.

## 알려진 제한

- 단일 대상 효과에는 v0.1.x가 표시하던 ‘대상에게’가 붙지 않습니다. 예: `대상에게 5 피해` → `5 피해`. 전체 대상은 `모든 적 5 피해`처럼 조사 없이 표시합니다. 플러그인이 실행 중에 하던 조사 처리를 정적 데이터로 옮길 수 없기 때문입니다.
- 수량을 생략하는 ‘1장 생성’류 문구는 수량 단위(장)를 빼고 표시합니다.
- 한글은 중국어 보조 글꼴 자리를 빌려 표시하므로 중국어 표시가 깨집니다.

## 글꼴과 번역

원래 영문 글꼴은 유지하고, 둥글고 두꺼운 손글씨 분위기의 **배달의민족 주아체(Jua)**를 한국어 보조 글꼴로 사용합니다. 주아체에 없는 한글 음절은 **Noto Sans KR**로 보완했습니다. 현대 한글 11,172자를 포함한 SDF 글꼴을 수록합니다.

용어는 [GLOSSARY.md](GLOSSARY.md), 검증 범위는 [TESTING.md](TESTING.md)를 참고하세요. 잘못된 번역을 제보할 때는 카드 이름, 화면의 문장, 게임 버전을 적어 주세요.

## 직접 수정하기

`translations/`의 표별 JSON을 수정한 뒤 빌드합니다. 자세한 절차는 [BUILDING.md](BUILDING.md)를 참고하세요. 대괄호 안의 토큰과 `<link=...>`의 ID는 게임이 사용하는 값이므로 유지해야 합니다. 공개 저장소와 배포 ZIP에는 원본 게임 실행 파일, 데이터 번들, 에셋 파일, 저장 파일을 넣지 않습니다.

`src/ShroomKorean/`의 BepInEx 플러그인(v0.1.x 방식)은 로더가 다시 동작할 때를 위해 보존합니다. 현재 배포에는 포함하지 않습니다.

## 이전 버전(v0.1.4-beta.1)의 문제와 수정 내용

[YU-Kangg/shroom-and-gloom-korean v0.1.4-beta.1](https://github.com/YU-Kangg/shroom-and-gloom-korean/releases/tag/v0.1.4-beta.1)은 게임 0.6.41 / 빌드 25442225용 BepInEx 플러그인입니다. 게임 0.7.3(Steam 빌드 27063374) 업데이트 후 다음 문제가 생겼습니다.

| 문제 | 원인 | 수정 |
|---|---|---|
| 설치해도 한국어가 전혀 표시되지 않음 | 게임 0.7.3부터 `global-metadata.dat`가 암호화됨. BepInEx가 `Invalid or corrupt metadata (magic number check failed)`로 interop 생성에 실패해 플러그인이 로드되지 않음. 최신 BepInEx 개발판(be.793)에서도 해결되지 않음(BepInEx 이슈 #853) | 로더 없이 게임의 영어 문구 번들과 보조 글꼴을 직접 교체하는 패처로 전환. 원본 자동 백업과 제거 기능 포함 |
| 새 콘텐츠가 영어로 표시됨 | 0.7.3에서 문구 421개 추가, 100개 변경, 4개 삭제 | 신규 406개 번역 + 기호·키 이름 15개 원문 유지, 변경 100개 검토 후 27개 수정, 삭제 키 정리 |
| 직업명이 실제와 다름 | 원문이 Mechanist → “Lab Tech”로 변경 | “기계공” → “실험실 기술자” |
| 일부 카드 링크·토큰 불일치 | 원문 변경으로 링크 대상(`Taste for Gunk`)과 토큰(`[CLASS_NAME]` 삭제, `[JOINER]` 추가)이 바뀜 | 번역 문장과 링크·토큰을 새 원문에 맞춤 |

방식 전환으로 v0.1.x의 ‘대상에게 5 피해’ 같은 실행 중 조사 처리는 쓸 수 없게 되어, 조사 없이 표시합니다(알려진 제한 참고).

## 기여자

- **[YU-Kangg](https://github.com/YU-Kangg)** — 얼리 액세스 한국어 패치 원작자. v0.1.0-beta.1 ~ v0.1.4-beta.1 번역·글꼴·플러그인 제작 ([YU-Kangg/shroom-and-gloom-korean](https://github.com/YU-Kangg/shroom-and-gloom-korean)). 이 저장소는 그 작업을 이어받아 게임 0.7.3에 맞게 갱신했습니다.
- **[doppleddiggong](https://github.com/doppleddiggong)** — v0.2.0-beta.1: 0.7.3 신규·변경 문구 번역, 데이터 교체 방식 패처 전환.
- **[팀 글냥이(oatone-textcat)와 기여자](https://github.com/oatone-textcat/shroom-and-gloom-demo-korean)** — 데모 한국어 패치. 번역 일부와 글꼴 직렬화 템플릿의 출처.

## 원작·라이선스

원작 게임의 권리는 해당 권리자에게 있습니다. 공식 한국어 지원이나 개발사의 공식 배포물이 아닙니다.

이 패치는 [YU-Kangg의 얼리 액세스 한국어 패치](https://github.com/YU-Kangg/shroom-and-gloom-korean)를 기반으로 합니다. 원 패치는 [팀 글냥이의 데모 한국어 패치](https://github.com/oatone-textcat/shroom-and-gloom-demo-korean)를 참고했으며, 번역 일부를 계승·교정하고 얼리 액세스의 새 문구를 번역했습니다. 참조 커밋은 `5f5e1001d9ed34c43334ea5bf97c847db2246e5b`입니다. 해당 패치의 글꼴 번들을 직렬화 템플릿으로 사용하고 글리프·아틀라스·글꼴 정보를 새로 생성했습니다. 기존 데모용 번역 플러그인은 배포하지 않습니다.

번역과 위 템플릿 기반 번들의 이용 조건은 **CC BY-NC-SA 4.0**입니다. 새로 작성한 패처·플러그인·도구 코드는 **MIT**, 글꼴 원본은 **SIL OFL 1.1**입니다. 동봉한 Python과 라이브러리는 각각의 라이선스를 따릅니다. 자세한 출처와 사본은 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)와 `licenses/`를 참고하세요.
