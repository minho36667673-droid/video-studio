# 기획 담당 산출물 양식 (2~7편)

기획 담당(`remake-planner`)은 편마다 두 파일을 만든다.

## 1. `out/epXX/plan/script.md` — 사람이 읽는 대본
- 한 줄 요약, 고정 제목, 구간표(구간·시간·캐릭터·대사·근거 카드 사실 번호), 캡션 초안.

## 2. `out/epXX/plan/shots.json` — 생성·편집에 바로 쓰는 데이터

```json
{
  "title": "같이 먹으면 흡수 방해하는 조합",
  "caption": "업로드 캡션 전체 (요약 목록 + 안내 문구 + 주의 문구 + 참고 기관 + 해시태그)",
  "characters": [
    {"id": "calcium", "reuse": "out/health-goodpair-01/ai/characters/04-calcium.png", "job": "83aeb60f-e491-4910-bf7b-69ed6f1fb4a6"},
    {"id": "black_tea", "design": "a cute glossy teacup of dark black tea with a tea bag string as a little antenna, round friendly face, big glossy eyes, small thin arms and legs"}
  ],
  "segments": [
    {
      "counter": "1/5",
      "voice_text": "구간 음성 대본 (한 문단, 느낌표 1~2개)",
      "chunks": [["자막 덩어리 2~6글자", ["노랑 강조어"], true]],
      "shots": [
        {"chars": ["calcium", "iron"],
         "image_prompt": "장면 첫 화면 (영어). 배경·소품·두 캐릭터 위치와 표정. 캐릭터는 화면 가운데에 크게. 배경은 화면 끝까지 꽉 차게(full-bleed). "위 20% 비우기/아래 35% 비우기"를 쓰지 말 것 — 그림 속 그림·흐린 띠가 생김",
         "motion_prompt": "움직임 (영어). 큰 동작 1개 이상 + 카메라 움직임. 예: sprints in, leaps, spins, high-five, squash-and-stretch, camera pushes in",
         "seconds": 5}
      ]
    }
  ]
}
```

규칙
- 구간 = 캐릭터 1개(항목 1개) + 첫 구간은 훅, 마지막 구간은 마무리. 총 6~7구간, 음성 합계 40~50초.
- 구간마다 `shots` 2개(소개 컷, 짝꿍/설명 컷). 마무리 구간은 1개도 됨. 컷 길이 4~6초.
- `chunks`의 글자를 이으면 `voice_text`와 같은 문장이 되게 (문장 부호 제외).
- 효과음(true)은 구간당 1번, 짝꿍·핵심어가 처음 나올 때.
- 대사의 모든 주장은 `검토 완료` 카드에서 '영상 사용 가능'으로 표시된 사실만.
- 캐릭터 디자인 문장은 1편 시트와 같은 그림체가 되게 "cute stylized 3D animated movie style, round friendly face, big glossy eyes, small thin arms and legs"를 포함.
- 화면에 글자·로고·상표가 생기지 않게 모든 프롬프트 끝에 "No text, no letters, no logos." 
