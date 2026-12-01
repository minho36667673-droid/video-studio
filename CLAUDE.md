# video-studio — 팀 규칙

레퍼런스 영상을 분석해서 **우리 제품·소재로 리메이크**하는 영상 자동화·편집팀 저장소입니다.

## 1. 언어
- 사용자에게 하는 답은 항상 **한국어**.
- 개발 용어 대신 **쉬운 말**로 설명한다. 꼭 써야 하면 쉬운 말을 먼저 쓰고 괄호에 원래 용어를 적는다.
  - PR → 검토 요청 / 브랜치 → 작업용 사본 / 머지 → 원본에 합치기 / 커밋 → 저장 기록 / 푸시 → GitHub에 올리기 / 저장소 → 프로젝트 폴더
  - 명령어를 알려줄 때는 "무엇을 하는 명령인지"를 한 줄로 먼저 설명한다.
- rea-video 보고서는 항상 `--lang en` 으로 만든다.
- 화면 자막이 한국어인 영상은 `--ocr-lang ko` 를 붙인다. (영어 자막만 있으면 `--ocr-lang en`)

예:
```bash
rea-video decompose media/ref/a.mp4 -o out/a/analysis --lang en --ocr-lang ko
```

## 2. 돈이 드는 작업은 확인 전 실행 금지
아래는 **사용자가 이번 작업·금액을 명시적으로 확인하기 전에는 실행하지 않는다.** 먼저 무엇을, 어디에, 얼마(견적)로 하는지 설명하고 멈춘다.
- rea-video의 `--vlm` / `--env-file` 사용 (Gemini 등 외부 VLM 연결, 영상이 외부로 업로드됨)
- Gemini·OpenAI 등 유료 API 키 연결 설정
- AI 이미지·영상·음성 생성 (Higgsfield `generate_*`, 업스케일, 배치, GPU 대여 등), `rea-video remake-run` / `capsule*`
- ChatCut 설치(`curl … chatcut.io/install.sh | sh` 포함)·사용, capsule-cinema 설치
- HyperFrames 클라우드/Lambda/Cloud Run 렌더
- 무료인 견적 조회(`balance`, `estimate_*_cost`)는 먼저 해도 된다.

### 유료 AI는 Higgsfield 우선
- 팀은 **Higgsfield Ultra** 를 결제해 두었다. 유료 AI 작업(이미지·영상·음성 생성, 영상 수정·연장, 업스케일, 배경 제거, 음원 분리, AI 영상 분석)은 **Higgsfield로 먼저** 한다.
- Ultra여도 생성마다 크레딧이 차감된다. 견적 → 확인 → 실행 규칙은 그대로 지킨다.
- **비싼 모델을 기본으로 쓰지 않는다.** 레퍼런스 영상의 수준(가벼움/보통/고급)에 맞춰 그 등급에서 가장 싼 모델부터 후보를 견적 내 비교해 보여준다. 기준표는 `.claude/agents/ai-generator.md`.
- Higgsfield로 **할 수 없는 일**이면 실행 전에 사용자에게 알린다: "Higgsfield로는 ○○가 안 됩니다. 대신 △△(무료/유료, 예상 비용)를 쓸 수 있어요." 그리고 다른 유료 서비스(Gemini, ChatCut, capsule-cinema 등)는 사용자가 고른 경우에만 쓴다.
- 참고: rea-video의 `--vlm` 은 Gemini/OpenAI 호환 API만 지원해서 Higgsfield와 연결되지 않는다. AI 영상 분석이 더 필요하면 Higgsfield `video_analysis_create` 를 따로 쓴다 (유료, 확인 후).

## 3. 저작권·초상권
- 남의 영상·음악·인물(얼굴·목소리)·로고·고유 카피는 결과물에 **그대로 쓰지 않는다.**
- 레퍼런스에서는 **구조와 편집 방식만** 참고한다: 샷 순서, 컷 길이·리듬, 전환, 자막 배치·애니메이션, BPM·무드.
- 음악은 라이선스가 확보된 음원(`media/music/`)이나 직접 만든 것만 쓴다. 레퍼런스 원곡 금지.
- AI 생성 시 레퍼런스 속 실존 인물이나 남의 프레임을 입력으로 넣지 않는다.

## 4. 비밀 값(API 키)
- API 키는 **환경 변수로만** 다룬다 (`.env` 파일 또는 셸/앱 환경 변수). 대화창에 키를 붙여넣게 하거나 출력하지 않는다.
- `.env` 내용은 열어보지 않는다. rea-video에는 `--env-file .env` 로 경로만 넘긴다 (단, 2번 규칙에 따라 확인 후).
- 키·토큰을 커밋하지 않는다. `.env.example` 에는 이름만 적는다.

## 5. 폴더
- `media/` : 레퍼런스·원본 소재 (`ref/`, `product/`, `footage/`, `music/`)
- `out/` : 분석·결과물 (`<프로젝트>/analysis|plan|edit|ai`)
- 두 폴더와 모든 영상·음원 파일은 `.gitignore` 처리됨. 영상 파일을 다른 곳에 만들거나 `git add -f` 하지 않는다.

## 6. 팀(서브에이전트) — `.claude/agents/`
| 역할 | 에이전트 | 하는 일 |
|---|---|---|
| 분석 | `video-analyst` | rea-video로 샷 단위 분해 (무드·컷·자막·BPM) → `out/<p>/analysis/brief.md` |
| 기획 | `remake-planner` | 리메이크 계획·샷리스트·대본 → `out/<p>/plan/` |
| 편집 | `video-editor` | ffmpeg 컷·자막·믹스, HyperFrames 모션그래픽 → `out/<p>/edit/` |
| 팩트 | `health-researcher` | 건강 주제 후보·근거 카드(출처 2개 이상) → `content/health/` |
| AI 생성 | `ai-generator` | Higgsfield 등 AI 장면 생성. **항상 견적 → 확인 → 생성** |

기본 흐름: 분석 → 기획 → (사용자 검토) → 편집 / AI 생성(견적 확인 후) → 최종 렌더.

## 6-1. 건강 정보 콘텐츠 규칙
- 목적: 팔로워 모으기. 특정 제품을 팔거나 홍보하지 않는다 (제품명·브랜드 대신 성분명 사용).
- **근거 카드가 `검토 완료`(사람 확인) 상태일 때만** 대본·영상으로 만든다.
- 영상에는 근거 강도 `확실` 인 사실만. "치료·예방·완치·100%·약 대신" 같은 표현 금지.
- 모든 영상의 **업로드 캡션**에 "개인차가 있어요. 복용 중인 약이 있다면 약사·의사와 상담하세요." 를 넣는다. 약과 관련된 주의 문구(예: 와파린 복용자)도 캡션에 넣는다. 화면 자막·음성에는 넣지 않아도 된다. 캡션은 `out/<p>/edit/final/caption.txt` 로 만든다.
- AI 음성은 Higgsfield 음성 모델 사용 (견적 → 확인). 대본 1편 음성은 보통 1크레딧 안팎.

## 7. 스킬·플러그인
- 프로젝트 스킬(`.claude/skills/`, 검사한 커밋 그대로 들어 있음): `hyperframes`, `hyperframes-cli`, `find-skills`, `skill-inspector`
- 플러그인(`.claude/settings.json` 에 등록): `rea-video@rea-video` (JuneYaooo/rea-video)
- 출처·커밋·검사 결과: `skills-lock.json`, `docs/security-scan.md`
- **새 스킬을 추가하기 전에 반드시** SkillSpector로 검사한다:
  ```bash
  uv tool install git+https://github.com/NVIDIA/skillspector.git
  skillspector scan <스킬 폴더 또는 GitHub URL> --no-llm
  ```
  Critical/High는 해당 파일을 직접 읽고 오탐인지 판단한 뒤 사용자에게 설명하고, 확인을 받고 설치한다.

## 8. 클라우드 세션에서 스킬 검색
Claude Code 클라우드(웹) 세션에서 `npx skills find/add` 를 쓸 때는 프록시 설정이 필요하다:
```bash
NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt npx skills find <검색어>
```
(데스크톱/내 컴퓨터에서는 필요 없음)
