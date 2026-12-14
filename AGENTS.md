# AGENTS.md — 바로논문 (baro-paper)

> 작업자 전역 규칙은 각 작업 PC의 `~/.claude/CLAUDE.md` 에 있습니다. 진행 상황은 `STATUS.md` 를 보세요.
>
> **이 저장소는 공개입니다.** 커밋하는 모든 글·코드·문서에 실명, 학교·학급, 이메일·계정, 개인 PC 경로, 개인 대화 일화, 비공개 저장소 이름, 비밀값(API 키 등)을 넣지 않습니다.

## 한 줄 소개
연구 아이디어(또는 관심 분야) 하나로 문헌 조사 → 대화로 방향·RQ 함께 정하기 → 연구 세팅 → 판단 카드까지 돕고, 그 뒤 계획서·집필·분석·학교 양식 한글(hwpx)은 대화로 돕는 Claude Code 플러그인. 한글 표시 이름은 '바로논문'. 개인 연구용·비상업(CC BY-NC 4.0).

## 기술 스택
- Claude Code 플러그인: `.claude-plugin/plugin.json`·`marketplace.json`, 스킬(`skills/*/SKILL.md`), 에이전트(`agents/`), MCP 서버(`.mcp.json`)
- MCP 서버 `baro-scholar`: `mcp/kci_mcp.py`(파이썬 표준 라이브러리만) — KCI·OpenAlex·Crossref 검색, `verify_reference`(DOI는 doi.org로 확인), `fetch_abstract`, 트렌드 도구. 키는 사용자 PC의 `~/.baro-paper/config.json`, 7일 캐시 `~/.baro-paper/cache`
- 파이썬 3.9+ 스크립트(카드·RQ 점검·hwpx 조판·문체 통계·그림)
- 함께 쓰는 외부 플러그인은 묶지 않고 setup 이 원본 저장소에서 설치: insane-research(넓은 조사), academic-research-skills(집필·심사)

## 폴더 구조
- `skills/start` 전체 흐름(A 자동 구간 + B 대화 구간), `card_schema.md`, `design_checks.md`(설계 점검표), `scripts/make_card.py`(판단·아이디어 카드), `scripts/rq_check.py`
- `skills/ideate` 0단계 브레인스토밍(트렌드·빈틈 4갈래·후보), `skills/idea-review` 8기준 판단·반론
- `skills/setup` 점검·설치(`scripts/setup.py check/install-python/install-plugins/install-hancom/set-kci-key`)
- `skills/thesis-format` hwpx 조판(`scripts/hwpx_tool.py profile/build/verify/spec/render/convert`, `assets/blank.hwpx` 개인정보 제거본)
- `skills/style-learning`(문체 프로필, 자료를 줄 때만), `skills/data-analysis`(`kplot.py`), `skills/thesis-writing-ko`
- `agents/lit-scout.md` 문헌 찾기 담당(가벼운 모델, 검색·확인만)
- `docs/검증기준.md` 효과 검증 기준(A1~A8, 교수 심사 2명)
- `.gitignore`: 사용자 연구 자료(`연구/`)·`config.json`·`*.jsonl`·`.omc/` 는 저장소에 넣지 않음

## 아키텍처(사용 흐름)
- **A 자동 구간**: 실제 조건 묻기(모르면 '미정', 가정 금지) → 5분 중복 거름망(lit-scout) → 문헌 조사(키워드별 동시 검색 + 넓은 조사, 모든 문헌 실재 확인, 핵심 문헌 초록 확보) → **함께 좁히기(대화로 질문)** → **RQ 함께 만들기(사용자가 확정해야 다음으로)** → 연구 세팅(RQ 대응표·도구·주별 일정·수집·분석·윤리) → 판단 카드 한 장(브라우저) + 대화창 5줄 요약.
- **B 대화 구간**: 계획서·장별 집필·분석·심사·학교 양식은 부를 때만. md 는 숨기고 hwpx·PDF 는 원할 때만. `02_RQ대응표.md` 와 `진행상태.md` 가 이후 모든 단계의 기준.
- 산출물은 사용자 연구 폴더의 `자료/` 아래. 결정할 곳(다섯 곳 안팎)에서만 멈추고 묻는다.
- OpenAlex 하루 한도 오류 → 멈추지 말고 `crossref_search` 로 대신, 키 등록 한 줄 권유. KCI 키가 없으면 OpenAlex 로 국내 학술지 일부.

## 개발·실행·시험
```
# 로컬 폴더를 마켓플레이스로 시험 설치
/plugin marketplace add <이 저장소 폴더>
/plugin install baro-paper@baro-paper
/baro-paper:start

python skills/setup/scripts/setup.py check
python skills/start/scripts/rq_check.py <RQ대응표.md>
python -m unittest discover tests      # 단위 시험(tests/ 가 있는 가지에서, pytest 없이 unittest)
```
- 흐름 검증은 별도 시험 폴더(저장소 밖)에서 같은 아이디어·같은 가상 사용자 답으로 여러 턴을 돌리고 `docs/검증기준.md` 로 채점한다. 가상 답은 사실표에 있는 것만.
- 한글 보안 모듈 설치는 보안 설정이라 AI가 실행하지 않고 사용자가 직접 `! python .../setup.py install-hancom` 으로 실행한다.

## 배포(공개 릴리스) 절차
- **배포·공개 릴리스(원격 main 에 푸시)는 사용자가 '배포해'라고 할 때만 한다.** 가능 여부 질문이나 선택지 고르기는 승인이 아니다.
- 버전은 세 곳을 함께 올린다: `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `mcp/kci_mcp.py` 의 `SERVER_VERSION`. 안 올리면 기존 사용자에게 업데이트가 가지 않는다.
- 푸시 전 점검: 공개 문서·계획 문서에 개인 경로·이름·계정이 없는지 검색, README 의 0.x 시험판 안내가 실제 확인 범위와 맞는지, 새 사용자 환경 설치 시험.
- 작업 가지 백업은 작업자 드라이브 프로젝트 폴더에 git bundle 로 최신 하나만 둔다(경로는 저장소에 적지 않음).

## 코딩·문서·문구 규칙
- 응답·설문 자료·데이터·논문을 지어내지 않는다. 인용 문헌은 학술 DB에서 실재를 확인하고, 초록을 못 구한 문헌은 결과 근거로 쓰지 않는다(`[초록 미확인]`).
- 주제와 RQ를 AI가 정해서 던지지 않는다. 사용자가 한 말에서 초안을 만들고 출처를 표시한다.
- 다른 사람도 쓰는 배포용이므로 특정 PC·특정 학교에 맞춘 해법이 아니라 일반 해법으로 만든다. 설치하면 자동 세팅·바로 시작.
- 학교 양식은 고정하지 않고 그때 받은 견본·지침을 파싱(견본=값 그대로, 지침=규칙마다 근거, 애매하면 질문, 결과는 값 대조 + 렌더 대조).
- 문체 학습은 사용자가 자료를 줄 때만, 자료는 사용자 PC 에만.
- 사용자에게 보이는 문구는 짧고 쉬운 한국어. 여러 md 를 읽게 하지 말고 카드·짧은 요약으로 보여 준다.
- 이름·문구·README 는 공개 전에 검수한다(임의로 새 이름·문구 추가 금지).
- 라이선스: 라이선스 없는 외부 저장소(예: 라이선스 표기 없는 hwpx 도구·번역기 모음)는 묶지 않는다. 외부 도구는 원본에서 설치하게 하고 README 표에 출처·라이선스를 적는다.

## 하지 말 것
- '배포해' 없이 원격에 푸시·태그·릴리스.
- 다른 마켓플레이스 플러그인을 의존성으로 선언(등록 안 된 환경에서 플러그인 로드 실패 위험) — setup 이 설치한다.
- KCI 웹 화면 스크래핑(키 기반 Open API 와 OpenAlex 만).
- API 키·사용자 이메일·연구 자료를 저장소에 커밋.
- 학생 자료(인용·응답)를 다른 AI 교차 점검에 보내기.
