# 스킬·플러그인 보안 검사 결과 (2026-12-01)

도구: **NVIDIA SkillSpector 2.13.7**, `skillspector scan <폴더> --no-llm` (LLM 없이 정적 패턴 검사만).
검사한 커밋은 `skills-lock.json` 참고.

> `--no-llm` 정적 검사는 "`.env`라는 단어가 있다", "`curl | sh`가 문서에 있다" 같은 **패턴만** 봅니다.
> 그래서 점수(Risk score)와 `DO_NOT_INSTALL` 권고는 매우 보수적으로 나옵니다.
> 아래는 Critical/High 항목을 **해당 파일을 직접 열어 읽고** 판단한 결과입니다.

## 요약

| 대상 | 판정(도구) | Critical | High | Medium | 직접 확인 결과 |
|---|---|---|---|---|---|
| find-skills | LOW / SAFE | 0 | 0 | 12 | 문제 없음 |
| skill-inspector | HIGH | 0 | 3 | 0 | 전부 오탐 |
| hyperframes | CRITICAL | 0 | 14 | 60 | 전부 오탐 |
| hyperframes-cli | CRITICAL | 0 | 4 | 183 | 오탐 (유료 클라우드 기능 문서는 주의 대상) |
| rea-video (저장소 전체) | CRITICAL | 0 | 113 | 2 | 커버리지 16% — 아래 정밀 재검사로 대체 |
| rea-video `skills/rea-video` | HIGH | 0 | 3 | 2 | 오탐 (ChatCut 설치는 팀 규칙으로 차단) |
| rea-video `rea_video/` (CLI 코드) | CRITICAL | 2 | 4 | 40 | 정상 동작 (키를 해당 API에만 전송) |
| rea-video `scripts/` | MEDIUM / CAUTION | 0 | 0 | 9 | — |

**결론: 악성 코드·숨은 데이터 유출은 발견되지 않았습니다.** 다만 rea-video에는 "유료 외부 API로 영상 업로드"와 "ChatCut 설치 안내(`curl | sh`)"가 있으므로 CLAUDE.md 2번 규칙과 `.claude/settings.json` 의 `ask` 규칙으로 막아 두었습니다.

## 항목별 설명

### skill-inspector (High 3)
- **Rogue Agent / Self-Modification — `SKILL.md:42`**: "생성기가 런타임에 만들어 내는 텍스트는 파일 스캔이 못 보니 직접 검토하라, **생성기를 실행하지 말라**"는 *보안 검토 지침* 문장입니다. 스스로를 수정하는 코드가 아닙니다. → 오탐
- **Incomplete referenced artifact analysis — `SKILL.md:103, 207`**: 문서 안에 "`SKILL.md` 를 확인하라" 같은 체크리스트 문구가 있어 자기 자신을 참조로 잡았고, 파일이 길어 정적 파서 한도(`static_parse_limit`)에 걸린 것. → 오탐 (커버리지 한계)

### hyperframes (High 14)
- **Prompt Injection / Hidden Instructions ×3 — `assets/frame-presets/*/caption-skin.html:1`**: HTML 주석(`<!-- … -->`)에 "이 자막 스킨의 토큰 규칙, 훅 이름을 바꾸지 말 것" 같은 **개발자용 설명**이 들어 있습니다. 에이전트에게 몰래 다른 일을 시키는 문장은 없습니다. → 오탐
- **Privilege Escalation / Credential Access ×10 — `.npmrc` 언급**: `scripts/plugin-cli.mjs`, `scripts/lib/trusted-package.mjs`, `references/plugin-installation.md`, `scripts/bake-basemap.mjs`, 테스트 파일들. 내용은 정반대로 **"프로젝트 폴더의 `.npmrc`가 CLI 선택을 바꾸지 못하게 홈 폴더에서 npx를 실행한다"** 는 *방어* 코드·주석입니다. `.npmrc` 를 읽거나 전송하지 않습니다. → 오탐
- **Anti-Refusal ×1 — `references/skill-lifecycle.md:50`**: "고정된 구버전 CLI는 **경고를 출력하지 않는다(no warning)**" 라는 사실 설명에 반응. → 오탐
- 참고: SKILL.md가 `media-use`, `hyperframes-registry`, `reverse-any-video`, `style-sampling`, `figma`, `slideshow` 같은 **형제 스킬**을 "있으면 쓰라"고 언급합니다. 이번에는 요청 범위(`hyperframes`, `hyperframes-cli`)만 설치했습니다. 필요하면 같은 방식으로 검사 후 추가하세요.

### hyperframes-cli (High 4)
- **Credential Access ×2 — `references/lambda.md:37`, `references/unattended.md:15`**: AWS Lambda 렌더의 전제조건으로 "AWS 자격 증명이 설정돼 있어야 함(`~/.aws/credentials` 등)"이라는 문서 문장. 파일을 읽는 코드가 없습니다. → 오탐. 단, **Lambda/Cloud 렌더는 유료이므로 팀 규칙상 확인 전 금지.**
- **Tool Parameter Abuse ×1 — `references/cloud.md:150`**: `hyperframes cloud delete … (--no-confirm to skip the prompt)` 옵션 설명. 에이전트에게 확인을 건너뛰라고 지시하지 않습니다. → 오탐
- **Incomplete analysis ×1 — `references/doctor-browser.md`**: 파서 한도. 직접 읽어 본 결과 브라우저/환경 진단 명령 설명뿐. → 오탐(커버리지 한계)

### rea-video
처음에 저장소 전체를 검사했더니 `docs/`(다국어 SVG·예시 영상), `eval/`, `.git/` 때문에 **용량 한도로 16%만 검사**되었고, High 113건 대부분이 "검사 못 한 파일이 있음"(`Excluded Artifact Inspection Incomplete` 28건 = `.git/`, `Concealed Executable Artifact` 84건 = 한도 때문에 못 읽은 `rea_video/*.py` 67개, `scripts/` 5개, `docs/flow/*.svg` 12개) 경고였습니다. `docs/`·`eval/` 에 `<script>`/`onload`/`javascript:` 가 없는 것은 직접 확인했습니다. 그래서 **실제로 쓰이는 3개 폴더를 따로 100% 검사**했습니다.

`skills/rea-video` (High 3)
- **External Script Fetching ×2 — `references/chatcut.md:23`**: macOS에서 ChatCut 데스크톱 앱 설치 안내 `curl -fsSL 'https://chatcut.io/install.sh?source=rea_video' | sh`. ChatCut은 rea-video의 스폰서인 **유료 서비스**입니다. 악성은 아니지만 "검증 안 된 원격 스크립트 실행 + 유료" 이므로 → **실제 위험으로 취급해 차단**: CLAUDE.md 2번 규칙, settings.json `ask: Bash(curl *chatcut*)`.
- **Credential Access ×1 — `references/setup.md:59`**: "`--env-file` 로 키를 읽고, **키를 대화·저장소에 쓰지 말고 .env 를 열어보지 말라**"는 *안전 지침*. → 오탐

`rea_video/` CLI 코드 (Critical 2, High 4)
- **Critical: Tainted flow `os.getenv` → `urlopen` — `gemini.py:62`, `vlm.py:224`**: 환경 변수의 API 키가 네트워크 요청 헤더로 들어간다는 경고. 직접 확인 결과 `gemini.py` 는 `https://generativelanguage.googleapis.com`(Google 공식)에 `x-goog-api-key` 헤더로, `vlm.py` 는 사용자가 설정한 `REA_VLM_BASE_URL` 에 `Authorization: Bearer` 로 보냅니다. **키를 그 API 자체에 쓰는 정상 동작**이며 제3자 전송은 없습니다. → 오탐(정상 기능). 단, 이 경로는 **영상을 외부로 업로드하고 요금이 발생**하므로 `--vlm` 은 `ask` 규칙으로 막았습니다.
- **High: Credential Access ×4 — `cli.py:22`, `cli_en.py:15`, `integrations/run_remake.py:4`, `util.py:230`**: `.env` 로더와 도움말 문구. `cli.py` 는 오히려 "**현재 폴더의 .env 는 읽지 않는다**(남의 저장소에서 VLM 주소를 바꾸는 공격 방지)"는 방어 주석이 있고, 명시한 `--env-file` 과 패키지 폴더의 `.env` 만 읽어 `os.environ` 에 넣습니다(외부 전송 없음). → 오탐
- 그 밖에 외부 접속: GitHub Releases / ModelScope 에서 음원 분리·얼굴 검출·음성 인식 **모델 파일 다운로드**(최초 1회, `~/.cache/rea-video/models`). 무료.

### find-skills (Medium 12만)
`npx skills add <패키지> -g -y` 처럼 **검사 없이 바로 설치**하라는 예시가 있습니다. 팀 규칙(CLAUDE.md 7번)대로 `skills add` 전에 SkillSpector 검사를 하도록 settings.json 에 `ask: Bash(npx skills add *)` 를 걸어 두었습니다.

## 다시 검사하는 방법
```bash
uv tool install git+https://github.com/NVIDIA/skillspector.git
skillspector scan .claude/skills/hyperframes --no-llm
skillspector scan https://github.com/JuneYaooo/rea-video --no-llm
```
