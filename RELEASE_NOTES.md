# v0.2.1-beta.1 — 게임 0.7.5 대응

## 다운로드

설치 파일은 **`ShroomAndGloom-Korean-v0.2.1-beta.1-win-x64.zip` 하나**입니다. GitHub가 자동으로 표시하는 `Source code (zip)`과 `Source code (tar.gz)`는 설치용이 아닙니다.

## 변경 사항

- 게임 0.7.5(Steam 빌드 27286736)에서 `resources.assets`의 글꼴 오브젝트 번호가 일괄 +30 이동해, v0.2.0 패처는 “이 게임 버전은 지원하지 않습니다”로 중단되었습니다. 패처의 글꼴 번호(`KO_FONT` 43515, `CONDENSED` 43511, `COMICRAFT` 43507·43508)를 0.7.5에 맞게 갱신했습니다. 아틀라스·머티리얼·`sharedassets1` 번호와 외부 참조는 그대로입니다.
- 0.7.5에서 추가된 문구 2개(`PROMPT_GLOOM_CONSUMES_CARD` “소멸”, `PROMPT_GLOOM_EXILES_CARD` “추방”)를 번역했습니다. 영어 테이블은 3,245개이며, 번역 3,153개와 원문 유지 92개로 누락이 없습니다.
- 0.7.3 → 0.7.5에서 원문이 바뀐 문구는 없었습니다(해시 불일치 0).
- 설치·제거 방법은 v0.2.0과 같습니다. 이미 v0.2.0을 설치했다면 Steam 업데이트 후 새 `ShroomKorean` 폴더로 덮어쓰고 `한글패치 설치.bat`을 다시 실행하세요. 패처가 갱신된 원본을 새로 백업합니다.
- 게임 실행은 Steam을 통해야 합니다(실행 파일을 직접 열면 바로 종료됩니다).

---

# 이전 릴리스: v0.2.0-beta.1 — 게임 0.7.3 대응, 데이터 교체 방식으로 전환

## 다운로드

설치 파일은 **`ShroomAndGloom-Korean-v0.2.0-beta.1-win-x64.zip` 하나**입니다. GitHub가 자동으로 표시하는 `Source code (zip)`과 `Source code (tar.gz)`는 설치용이 아닙니다.

> **임시 패치 안내:** 개발사는 0.7.3 패치 노트에서 한국어 등 추가 언어 요청을 확인했으며, 정식 출시(1.0)까지 가능한 많은 언어를 지원하겠다고 밝혔습니다. 이 패치는 **공식 한국어 지원 전까지 쓰는 비공식 임시 패치**입니다. 공식 한국어가 나오면 이 패치를 제거하고 공식 번역을 사용하세요.
>
> “For all the players that have requested other translations, we've heard you, and have been so happy to hear that we have dedicated communities around the world waiting to play the game in their native languages. Special shout out to the French, Korean, Spanish and Italian Shroomers that have been showing their support for the project. We appreciate you all, and thank you for your patience. We hope we will be able to support as many languages as we possibly can by the time Shroom and Gloom reaches 1.0.” — Shroom and Gloom 0.7.3 패치 노트 중

## 이전 버전(v0.1.4-beta.1)의 문제와 수정 내용

[YU-Kangg/shroom-and-gloom-korean v0.1.4-beta.1](https://github.com/YU-Kangg/shroom-and-gloom-korean/releases/tag/v0.1.4-beta.1)은 게임 0.6.41 / 빌드 25442225용 BepInEx 플러그인입니다. 게임 0.7.3(Steam 빌드 27063374) 업데이트 후 다음 문제가 생겼습니다.

| 문제 | 원인 | 수정 |
|---|---|---|
| 설치해도 한국어가 전혀 표시되지 않음 | 게임 0.7.3부터 `global-metadata.dat`가 암호화됨. BepInEx가 `Invalid or corrupt metadata (magic number check failed)`로 interop 생성에 실패해 플러그인이 로드되지 않음. 최신 BepInEx 개발판(be.793)에서도 해결되지 않음(BepInEx 이슈 #853) | 로더 없이 게임의 영어 문구 번들과 보조 글꼴을 직접 교체하는 패처로 전환. 원본 자동 백업과 제거 기능 포함 |
| 새 콘텐츠가 영어로 표시됨 | 0.7.3에서 문구 421개 추가, 100개 변경, 4개 삭제 | 신규 406개 번역 + 기호·키 이름 15개 원문 유지, 변경 100개 검토 후 27개 수정, 삭제 키 정리 |
| 직업명이 실제와 다름 | 원문이 Mechanist → “Lab Tech”로 변경 | “기계공” → “실험실 기술자” |
| 일부 카드 링크·토큰 불일치 | 원문 변경으로 링크 대상(`Taste for Gunk`)과 토큰(`[CLASS_NAME]` 삭제, `[JOINER]` 추가)이 바뀜 | 번역 문장과 링크·토큰을 새 원문에 맞춤 |

방식 전환으로 v0.1.x의 ‘대상에게 5 피해’ 같은 실행 중 조사 처리는 쓸 수 없게 되어, 조사 없이 표시합니다(알려진 제한 참고).

## 설치 방식 변경

게임 0.7.3부터 IL2CPP 메타데이터가 암호화되어 BepInEx가 동작하지 않습니다. v0.2.0은 로더를 쓰지 않고, 동봉된 패처가 **사용자의 게임 파일(영어 문구 번들, 보조 글꼴)을 직접 한국어로 교체**합니다.

- `ShroomKorean` 폴더를 게임 폴더에 풀고 `한글패치 설치.bat`을 실행합니다. 제거는 `한글패치 제거.bat`입니다.
- 원본 파일은 `ShroomKorean-backup/`에 자동 백업되며, 제거 시 복원됩니다.
- 기존 v0.1.x(BepInEx) 파일은 README의 ‘이전 버전 정리’에 따라 삭제하세요.

## 번역 갱신

- 게임 0.7.3(Steam 빌드 27063374)의 영어 테이블 3,243개 기준으로 갱신했습니다.
- 신규 문구 421개 번역: 과성장(Overgrowth), 어둠 단계·고난, 어둠의 왜곡, 프로토콜 카드, 조작 키 설정, 그래픽 설정, 살펴보기 안내, 새 퀘스트·카드·로버트 대사 등
- 원문 변경 100개를 개별 검토해 27개 수정. 직업명 “Lab Tech”는 “실험실 기술자”로 변경
- 게임에서 삭제된 키 4개 정리

## 알려진 제한

- 단일 대상 효과에 ‘대상에게’가 붙지 않고, 전체 대상 효과도 조사 없이 표시됩니다(예: `모든 적 5 피해`).
- 패치 설치 중에는 중국어(간체) 표시가 깨집니다.
- 게임 업데이트 후에는 `한글패치 설치.bat`을 다시 실행해야 합니다.

번역 카탈로그 누락 0, 구조 오류 0. 설치·제거·재설치와 원본 해시 복원을 실제 게임에서 확인했습니다. 모든 카드 조합과 장시간 플레이를 검증한 것은 아닙니다.

## 기여자

- **[YU-Kangg](https://github.com/YU-Kangg)** — 얼리 액세스 한국어 패치 원작자. v0.1.0-beta.1 ~ v0.1.4-beta.1 번역·글꼴·플러그인 제작 ([YU-Kangg/shroom-and-gloom-korean](https://github.com/YU-Kangg/shroom-and-gloom-korean)). 이 저장소는 그 작업을 이어받아 게임 0.7.3에 맞게 갱신했습니다.
- **[doppleddiggong](https://github.com/doppleddiggong)** — v0.2.0-beta.1: 0.7.3 신규·변경 문구 번역, 데이터 교체 방식 패처 전환.
- **[팀 글냥이(oatone-textcat)와 기여자](https://github.com/oatone-textcat/shroom-and-gloom-demo-korean)** — 데모 한국어 패치. 번역 일부와 글꼴 직렬화 템플릿의 출처.
