# out/ — 분석·결과물

rea-video 분석 결과(`out/<이름>/report.md`, `breakdown.json`, `shots/` …)와 편집 결과물이 여기에 쌓입니다.
`.gitignore` 처리되어 **GitHub에 올라가지 않습니다** (이 안내 파일만 올라감).

권장 구조:

```
out/
  <프로젝트>/analysis/   # 분석 담당 (rea-video -o)
  <프로젝트>/plan/       # 기획 담당 (plan.md, script.md, shotlist.md)
  <프로젝트>/edit/       # 편집 담당 (ffmpeg·HyperFrames 렌더)
  <프로젝트>/ai/         # AI 생성 담당 (승인된 생성물만)
```
