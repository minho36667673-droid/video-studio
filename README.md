# video-studio

레퍼런스 영상을 분석해서 **우리 제품·소재로 리메이크**하는 영상 콘텐츠 자동화·편집팀 저장소입니다.
Claude Code가 이 폴더를 열면 팀 규칙(`CLAUDE.md`), 역할별 에이전트, 영상 스킬이 자동으로 켜집니다.

## 들어 있는 것

| 경로 | 내용 |
|---|---|
| `CLAUDE.md` | 팀 규칙 (한국어 답변, 유료 작업 사전 확인, 저작권, API 키 관리) |
| `.claude/agents/` | 팀원 4명: `video-analyst`(분석) · `remake-planner`(기획) · `video-editor`(편집) · `ai-generator`(AI 생성) |
| `.claude/skills/` | `hyperframes`, `hyperframes-cli`, `find-skills`, `skill-inspector` |
| `.claude/settings.json` | rea-video 플러그인 자동 등록, 유료 작업 확인 규칙 |
| `media/` | 레퍼런스·원본 영상 넣는 곳 (**GitHub에 안 올라감**) |
| `out/` | 분석 결과·편집 결과물 (**GitHub에 안 올라감**) |
| `docs/security-scan.md` | 설치한 스킬 보안 검사 결과 |
| `skills-lock.json` | 스킬 출처와 검사한 버전 |

---

## 내 컴퓨터에서 쓰기 (처음 하는 분용)

천천히 순서대로 따라 하세요. 한 번만 하면 됩니다.

### 1단계. 필요한 프로그램 설치

| 프로그램 | 왜 필요? | 받는 곳 |
|---|---|---|
| **Claude 데스크톱 앱** | Claude Code를 쓰는 앱 | https://claude.ai/download |
| **Git** | 저장소 내려받기 | https://git-scm.com/downloads (Mac은 터미널에서 `git` 입력하면 설치 안내가 뜸) |
| **ffmpeg** | 영상 자르기·자막 | Mac: `brew install ffmpeg` / Windows: `winget install Gyan.FFmpeg` |
| **Python 3.10~3.12** | rea-video(분석 도구) 실행 | https://www.python.org/downloads/ |
| **Node.js 22 이상** | HyperFrames(모션그래픽) 실행 | https://nodejs.org/ (LTS 버튼) |

> **터미널 여는 법**: Mac은 `Spotlight(⌘+Space)` → "터미널". Windows는 시작 메뉴 → "PowerShell".
> 설치 후에는 터미널을 한 번 껐다 켜야 새 프로그램이 인식됩니다.

설치 확인 (각 줄이 버전 번호를 보여주면 성공):

```bash
git --version
```

```bash
ffmpeg -version
```

```bash
python3 --version
```

```bash
node --version
```

(Windows에서는 `python3` 대신 `python` 또는 `py`)

### 2단계. 저장소 내려받기

**방법 A — GitHub Desktop (클릭만으로)**
1. https://desktop.github.com 에서 GitHub Desktop 설치 → GitHub 계정으로 로그인
2. `File` → `Clone repository` → 목록에서 `video-studio` 선택
3. 저장 위치(예: `문서/video-studio`)를 정하고 `Clone`

**방법 B — 터미널**

```bash
cd ~/Documents
```

```bash
git clone https://github.com/minho36667673-droid/video-studio.git
```

> 비공개 저장소라 로그인 창이 뜨면 GitHub 계정으로 로그인하세요.

### 3단계. 분석 도구(rea-video) 설치

rea-video 플러그인은 Claude가 자동으로 켜지만, 실제 분석 프로그램(CLI)은 한 번 설치해야 합니다.

```bash
pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"
```

`externally-managed-environment` 오류가 나면 (Mac Homebrew 등):

```bash
pipx install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"
```

확인:

```bash
rea-video --help
```

> 이걸 직접 하기 어렵다면 4단계 후 Claude에게 "rea-video 설치해줘"라고 해도 됩니다. Claude가 무엇을 설치하는지 먼저 설명하고 허락을 구합니다.

### 4단계. Claude 데스크톱 앱에서 열기

1. Claude 데스크톱 앱 실행 → 로그인
2. 왼쪽 위에서 **Code** 탭 선택
3. 폴더 선택 버튼을 눌러 2단계에서 받은 **`video-studio` 폴더**를 선택
4. "이 폴더를 신뢰하시겠습니까?" 같은 창이 뜨면 **신뢰(Trust)** 선택
5. **rea-video 플러그인 설치** 안내가 뜨면 승인 (`.claude/settings.json`에 등록돼 있어서 자동으로 물어봅니다)
   - 안 뜨면 채팅창에 `/plugin` 입력 → `rea-video` 마켓플레이스에서 `rea-video` 설치
6. 채팅창에 `/agents` 를 입력하면 팀원 4명이 보이고, `/skills` 로 스킬 목록을 볼 수 있습니다.

### 5단계. 첫 작업 해보기

1. 레퍼런스 영상을 `media/ref/` 폴더에 넣습니다 (예: `media/ref/sample.mp4`).
2. 우리 제품 사진·영상은 `media/product/` 에 넣습니다.
3. Claude에게 이렇게 말해 보세요:

```
media/ref/sample.mp4 를 video-analyst로 분석해서 샷별로 정리해줘.
그다음 remake-planner로 우리 제품(media/product/)으로 리메이크 계획이랑 대본 써줘.
```

4. 결과는 `out/` 폴더에 쌓입니다. 계획을 확인한 뒤:

```
계획대로 video-editor로 편집해줘. AI 장면이 필요하면 ai-generator로 견적부터 보여줘.
```

### 꼭 알아둘 것

- **돈이 드는 작업은 항상 먼저 물어봅니다.** (Gemini 연결, AI 영상 생성, ChatCut 설치 등) 금액을 확인하고 "진행"이라고 답해야 실행됩니다.
- **API 키는 채팅창에 붙여넣지 마세요.** `.env.example` 을 복사해 `.env` 로 이름을 바꾸고 그 안에 적으세요. `.env` 는 GitHub에 올라가지 않습니다.
- **영상은 GitHub에 올라가지 않습니다.** `media/`, `out/` 폴더와 `.mp4`, `.mov`, `.wav` 등은 자동 제외됩니다. 팀원끼리 영상을 나눌 땐 구글 드라이브 등 별도 공유 폴더를 쓰세요.
- **남의 영상·음악·인물은 그대로 쓰지 않습니다.** 컷 리듬·구성·자막 스타일 같은 "만드는 방식"만 참고합니다.

### 최신 내용 받기

GitHub Desktop: 위쪽 `Fetch origin` → `Pull origin`.
터미널:

```bash
git pull
```

---

## 새 스킬 추가할 때

설치 전에 반드시 NVIDIA SkillSpector로 검사합니다 (`docs/security-scan.md` 참고).

```bash
uv tool install git+https://github.com/NVIDIA/skillspector.git
```

```bash
skillspector scan https://github.com/<owner>/<repo> --no-llm
```

Claude에게 "skill-inspector로 이 스킬 검사해줘"라고 해도 됩니다.
