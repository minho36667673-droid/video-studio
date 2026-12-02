"""생성 job id를 ai/jobs.json에 기록.
python -I -X utf8 record.py <ep폴더> <scenes|videos|voices|chars> '<{"index": "job_id", ...}>' [index 더하기 offset]
index는 ai/req-<kind>.json의 map으로 이름(S01a, seg01 ...)에 연결된다 (chars는 req-sheets.json).
"""
import json, sys, pathlib

ep, kind, pairs = pathlib.Path(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3])
off = int(sys.argv[4]) if len(sys.argv) > 4 else 0
req = json.loads((ep / f"ai/req-{'sheets' if kind == 'chars' else kind}.json").read_text(encoding="utf-8"))
jp = ep / "ai/jobs.json"
jobs = json.loads(jp.read_text(encoding="utf-8")) if jp.exists() else {}
for i, job in pairs.items():
    name = req["map"][str(int(i) - off)]
    jobs.setdefault(kind, {})[name] = job
jp.write_text(json.dumps(jobs, ensure_ascii=False, indent=1), encoding="utf-8")
print(kind, len(jobs[kind]), "기록됨")
