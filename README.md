# 바로논문 (baro-paper)

관심 분야의 **연구 트렌드와 빈틈 브레인스토밍**이나 연구 아이디어 하나로 시작해, **구체적인 연구 세팅까지 자동으로 만들고 판단 카드 한 장으로 진행 여부를 정하게** 돕는 Claude Code 플러그인입니다. 진행하기로 하면 계획서·집필·분석·학교 양식 한글(hwpx) 파일은 연구를 하면서 대화로 돕습니다. 연구 시간을 아끼기 위한 도구이고, 결정은 연구자가 합니다. 단계마다 결과 파일을 남기고, 결정할 곳에서 멈추고 묻습니다.

> **0.x 시험판입니다.** 브레인스토밍·문헌·연구 설계·RQ 대응표·판단 보고서 단계는 자동 시험을 거쳤고, 집필·분석·심사 단계와 만든 hwpx를 한글 프로그램으로 직접 여는 확인은 아직 진행 중입니다. 문제를 발견하면 GitHub Issues로 알려 주세요.
>
> 개인 연구용·비상업 도구입니다(CC BY-NC 4.0). 설문 응답·데이터·논문을 지어내지 않습니다. 인용 문헌은 학술 DB에서 실제로 있는지 확인합니다.

## 설치

Claude Code(유료 구독 필요)에서 아래 두 줄을 차례로 입력합니다.

```
/plugin marketplace add yskang918/baro-paper
/plugin install baro-paper@baro-paper
```

Claude Code를 다시 시작한 뒤 이렇게 시작합니다.

```
/baro-paper:start
```

처음 실행하면 필요한 것을 점검하고, 동의를 받아 자동으로 설치합니다(파이썬 패키지, 함께 쓰는 플러그인 2개). 파이썬 3.9 이상이 필요합니다. 없으면 설치 방법을 안내합니다.

## 무엇을 하나요

**A. 연구 세팅까지는 자동으로, 판단은 카드 한 장으로**

| 순서 | 하는 일 |
|---|---|
| (브레인스토밍) | 아이디어가 없으면: 분야의 연도별 논문 수·뜨는 주제·연구 흐름·빈틈 → **아이디어 카드**에서 후보 고르기 |
| 1 실제 조건 | 대상·기간·학급 수·협력 교사·기기·대학원·마감을 묻습니다. **모르는 건 지어내지 않고 '미정'으로** 둡니다 |
| 2 중복 거름망 (5분) | 같거나 아주 비슷한 연구가 이미 있는지 먼저 확인. 있으면 넓은 조사 전에 알려 줍니다 |
| 3 문헌 조사 | KCI·OpenAlex·Crossref 검색(가벼운 모델 에이전트가 키워드별로 동시에), insane-research 넓은 조사, 모든 문헌 실제 존재 확인 |
| 4 연구 세팅 | RQ 대응표(RQ1·RQ2… 자료·도구·분석·결과 위치), 측정 도구 후보, 주별 일정표, 자료 수집·분석 계획, 윤리·승인 점검표 |
| 5 판단 | 8개 기준 점수와 반론 → **판단 카드**(브라우저로 열림) + 대화창 5줄 요약 → 진행 / 고쳐서 다시 / 보류 |

처음에 한 번 묻고 나면 판단 카드까지 멈추지 않습니다. 자세한 파일은 `자료/` 폴더에 있고 카드에서 펼쳐 볼 수 있습니다.

**B. 진행하기로 한 뒤는 연구를 하면서 대화로**

계획서, 장별 집필, 자료 분석, 심사, 학교 양식 hwpx는 자동으로 달리지 않고 필요할 때 부릅니다("계획서 쓰자", "사전 검사 자료 들어왔어", "학교 양식으로 만들어 줘"). 대화창에서 보고 정하며, 한글 파일·PDF는 원할 때만 만듭니다. RQ 대응표와 `진행상태.md`가 기준이라 몇 달 뒤에 이어서 해도 흐름이 이어집니다.

## 다른 AI 교차 점검과 Zotero (0.6.0, 둘 다 선택)

**다른 AI 교차 점검.** 이 컴퓨터에 로그인된 `codex`(ChatGPT 구독)나 `agy`(Google AI 구독의 Antigravity CLI)가 있으면, 세 곳에서만 짧게 의견을 받습니다.

| 언제 | 무엇을 묻나 |
|---|---|
| 브레인스토밍의 빈틈 찾기 | 빠진 연구 대상·방법·이론·분야 간 빈틈 |
| 판단 카드 직전 | 이 설계의 타당도 위협과 대안 설명 |
| 제출 전 심사 | 숫자·인용·RQ 문장 불일치와 논리 비약(오류만) |

- 각 AI는 서로의 답을 보지 않고 따로 답합니다. 의견이 갈린 곳만 원문과 자료로 확인하고, "AI들이 모두 좋다고 했다"는 근거로 쓰지 않습니다.
- `자료/`·`원고/`의 글만 보냅니다. 학생 자료·원자료·`분석/`은 보내지 않습니다(스크립트가 막음).
- 다른 AI가 없으면 건너뛰고 Claude만으로 진행합니다. 부를 때마다 `AI사용기록.md`에 한 줄 남겨, 학위·투고 때 AI 활용을 밝히기 쉽게 합니다.

**Zotero 연결.** 무료 문헌 관리 프로그램 Zotero를 연결하면(`/baro-paper:setup`) 확인된 문헌만 담은 `문헌목록.ris`를 Zotero로 가져올 수 있고, 집필 때 Claude가 Zotero의 원문을 읽어 쪽 번호까지 근거를 `원고/근거.md`에 남깁니다. 없어도 전처럼 동작합니다.

## 명령

| 명령 | 용도 |
|---|---|
| `/baro-paper:start` | 처음부터 또는 이어서 |
| `/baro-paper:ideate` | 트렌드·빈틈으로 연구 아이디어 브레인스토밍 |
| `/baro-paper:setup` | 세팅 점검·설치, KCI 키 등록 |
| `/baro-paper:idea-review` | 할지 말지 판단 보고서만 |
| `/baro-paper:thesis-format` | 학교 양식으로 hwpx 만들기만 |
| `/baro-paper:style-learning` | 내 글·대화 기록으로 문체 프로필 만들기 |
| `/baro-paper:data-analysis` | 자료 분석·그림만 |
| `/baro-paper:thesis-writing-ko` | 한국어 논문 문체·인용·표기 규칙 |

## 학교 양식 (hwpx)

정해 둔 양식이 없습니다. 그때그때 주는 양식을 읽습니다.
- **견본 파일**(그 양식으로 쓴 hwpx/hwp)을 주면 파일 안의 실제 값(용지·여백·글꼴·크기·줄간격·들여쓰기·쪽번호)을 그대로 읽고, 장·절·본문·표 제목 같은 역할을 표본 글로 추천한 뒤 확인을 받습니다.
- **지침 문서**만 주면 규칙을 하나씩 뽑아 출처(쪽·원문)와 함께 규칙표로 만들고, 지침에 없거나 애매한 값은 묻습니다.
- 조판 뒤 값 대조 보고서(맞춘 항목 / 사용자가 정한 항목 / 확인 못 한 항목)를 남깁니다. Windows에 한글이 있으면 PDF·쪽 그림으로 견본과 눈으로도 대조합니다.
- 아직 안 되는 것: 표지·인준서·목차(한글에서 마지막에 붙이기), 각주, 수식, 셀 병합 표.

## 문체 학습

자기 원고(hwpx·hwp·docx·pdf·md)나 논문 작업 대화 기록을 **직접 주면** 끝맺음·문장 길이·연결어·인용 방식·자주 고친 표현을 분석해 `문체프로필.md`를 만들고 집필에 적용합니다. 주지 않으면 만들지 않으며, 자료는 내 컴퓨터에만 남습니다.

## 선택 설정

- **OpenAlex 키**(강력 권장, 무료): 키가 없으면 같은 인터넷을 쓰는 사람 모두가 작은 하루 한도를 나눠 써서 조사 도중 막힐 수 있습니다. `/baro-paper:setup`에서 동의하면 이메일로 무료 키를 요청해 줍니다(메일의 링크를 누르면 켜짐). 직접 받기: https://help.openalex.org/api/authentication/
- **KCI API 키**(국내 논문 검색 권장): https://open.kci.go.kr 에서 OPEN API 키를 신청하고 `/baro-paper:setup`에서 붙여 넣으면 `~/.baro-paper/config.json`에 저장됩니다. 없으면 OpenAlex로 국내 학술지 일부를 찾습니다.
- **한글 보안 모듈**(Windows + 한글, 쪽 그림 대조용): 한글이 자동화로 파일을 열 때 뜨는 허용 창을 생략해 주는 한컴 공식 모듈입니다. 보안 설정이라 사용자가 직접 실행합니다. Claude Code 입력창에 아래처럼 입력합니다(경로는 setup이 알려 줌).
  ```
  ! python "<플러그인 경로>/skills/setup/scripts/setup.py" install-hancom
  ```
- macOS에서 `python` 명령이 없고 `python3`만 있으면 학술 검색 도구가 켜지지 않을 수 있습니다. `/baro-paper:setup`에서 안내합니다.

## 함께 쓰는 도구와 라이선스

바로논문은 아래 도구를 **묶어서 나눠 주지 않고**, 세팅 때 각 원본 저장소에서 설치합니다.

| 도구 | 쓰는 곳 | 라이선스 |
|---|---|---|
| [insane-research](https://github.com/fivetaku/gptaku_plugins) (fivetaku) | 넓은 문헌·근거 조사 | MIT |
| [academic-research-skills](https://github.com/Imbad0202/academic-research-skills) (Cheng-I Wu) | 집필·인용 점검·심사 | CC BY-NC 4.0 |
| [OpenAlex](https://openalex.org), [Crossref](https://www.crossref.org), [KCI Open API](https://open.kci.go.kr) | 문헌 검색·존재 확인 | 각 서비스 이용 조건 |
| [Zotero](https://www.zotero.org), [Better BibTeX](https://retorque.re/zotero-better-bibtex/), [zotero-mcp](https://github.com/54yyyu/zotero-mcp) | (선택) 문헌 서재·원문 읽기 | 각 라이선스 |
| Codex CLI, Antigravity CLI(`agy`) | (선택) 교차 점검 — 사용자 본인 구독으로 실행 | 각 서비스 이용 조건 |
| [한컴 보안 모듈](https://github.com/hancom-io/devcenter-archive) | 한글 자동화(선택) | 한컴 배포 조건 |
| markitdown, pandas, scipy, statsmodels, matplotlib, PyMuPDF | 문서 읽기·분석·그림 | 각 라이선스 |

설계 참고: Stanford NLP AI-Researcher(MIT)의 아이디어 생성→중복 합치기→순위 흐름, Chain-of-Ideas(DAMO-NLP-SG, Apache-2.0)의 연구 흐름 사슬, research-gap-finder(MIT)의 빈틈 네 갈래, PaperOrchestra(Google Research)의 문헌 확인·개요 우선 방식, AI-Scientist(Sakana AI)의 새로움 판정 방식(코드는 쓰지 않음).

## 라이선스

바로논문 자체 코드와 문서: [CC BY-NC 4.0](LICENSE) — 출처를 밝히면 비상업 목적으로 자유롭게 쓰고 고칠 수 있습니다.
