# 건강 릴스 편집 도구

| 파일 | 하는 일 |
|---|---|
| `prep.py` | `out/<편>/plan/shots.json` → AI 생성 요청(sheets·scenes·videos·voices), 편집 설정(`edit/episode.json`, 캡션) |
| `record.py` | 생성 job id를 `ai/jobs.json`에 기록 |
| `overrides.py` | `edit/overrides.json`(컷 비율·자막 위치·구간 속도 등)을 `episode.json`에 덮어쓰기 |
| `build_ep.py` | 자막·워터마크·게이지·효과음·줌·배경음악을 넣어 1080×1920 최종 렌더 (무료, 로컬 ffmpeg) |
| `contact.py` | 이미지·영상 프레임 모아보기 (확인용) |

작업 순서는 `../generation-runbook.md`, 기준은 `../production-standard.md`.

## 글꼴 준비 (처음 한 번, 무료)
글꼴 파일은 크기가 커서 GitHub에 올리지 않는다. Windows에 기본 설치된 Noto Sans KR 가변 글꼴에서 가장 두꺼운 굵기를 뽑아 만든다.
```bash
"$HOME/.venvs/rea-video/Scripts/python.exe" -m pip install fonttools
"$HOME/.venvs/rea-video/Scripts/python.exe" -m fontTools varLib.instancer "C:/Windows/Fonts/NotoSansKR-VF.ttf" wght=900 -o content/health/series/tools/fonts/NotoSansKR-Black.ttf --update-name-table
```
(Noto Sans KR은 SIL Open Font License라 이렇게 바꿔 써도 된다.)
