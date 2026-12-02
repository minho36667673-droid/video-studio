# AI 생성 담당 작업 순서 (2~7편)

작업 폴더: `C:\Users\조민호\Documents\GitHub\video-studio\out` (아래 명령은 여기서 실행)
파이썬: `PY="$HOME/.venvs/rea-video/Scripts/python.exe -I -X utf8"`, 도구: `T=../content/health/series/tools`
Higgsfield 도구 이름 앞부분: `mcp__94196b4f-b448-40cb-b528-c1e01874d4b2__` (generate_image_batch, generate_video_batch, generate_audio_batch, jobs_wait, balance)

## 규칙
- 이 일은 가벼운 모델(haiku)의 ai-generator 팀원에게 맡긴다. 기다릴 때는 묶음 전체를 jobs_wait 한 번으로, 결과 확인은 모아보기 한 장으로.
- **동시에 진행 중인 작업은 8개까지** (넘으면 "Rate limit reached: max 8 concurrent"). 한 번에 최대 8개만 제출하고, jobs_wait로 끝난 만큼 다음을 넣는다. 제출 실패(submission_failed)한 index는 나중에 다시 넣는다.
- 예산: 2~7편 전체 상한 1,100크레딧 중 남은 한도 안에서. 시작 전 balance를 기록하고, 잔액이 **1,600 아래로 내려가면 멈추고 보고**한다.
- 같은 요청을 이유 없이 두 번 넣지 않는다. 실패(failed/nsfw)만 다시 넣고, 다시 넣은 사실을 log에 적는다.
- 생성 결과에 글자·로고가 보이거나 캐릭터가 크게 틀어지면 그 1장만 다시 만든다(편당 다시 만들기 4개까지).

## 편마다 순서
1. 요청 만들기: `$PY $T/prep.py epXX sheets|scenes|videos|voices` → `epXX/ai/req-<kind>.json` 에 `map`(index→이름)과 `requests`가 생긴다. 이 `requests`를 그대로 제출한다(최대 8개씩 나눠서).
2. job 기록: `$PY $T/record.py epXX <chars|scenes|videos|voices> '{"index":"job_id",...}'` → `epXX/ai/jobs.json`
   - scenes는 jobs.json의 chars가, videos는 scenes가 있어야 prep가 된다.
3. 끝난 결과 내려받기: jobs_wait의 result_url을
   - 캐릭터 → `epXX/ai/characters/<이름>.png`
   - 장면 → `epXX/ai/scenes/<S01a>.png`
   - 영상 → `epXX/ai/clips/<S01a>.mp4`
   - 음성 → `epXX/ai/voice/<seg01>.mp3`
   에 `curl -sfo` 로 저장.
4. 장면 이미지는 다 받은 뒤 `$PY $T/contact.py epXX/ai/scenes-contact.jpg 270 480 7 epXX/ai/scenes/*.png` 로 모아 직접 보고(Read), 글자·로고·엉뚱한 캐릭터가 있는 장면만 다시 만든다. 그다음 videos.
5. `epXX/ai/log.md`에 단계별 개수·모델·비용(전후 balance)·다시 만든 것을 적는다.
6. 편 하나의 voices + clips가 모두 받아지면 PD에게 "epXX 생성 완료"를 SendMessage로 알린다(편집은 PD가 한다).

## 진행 순서
ep05 → ep06 → ep07 → ep04 → ep02 → ep03 (앞 편 영상을 기다리는 동안 다음 편 이미지·음성을 넣어 8칸을 꽉 채운다)
