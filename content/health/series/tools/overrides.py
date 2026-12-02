"""edit/overrides.json 을 edit/episode.json 에 덮어쓰기. {"<구간번호 1부터>": {"split": 0.75, "front": ["b"], "sub_y": 1200}}"""
import json, sys, pathlib
ep = pathlib.Path(sys.argv[1]); o = ep / "edit/overrides.json"
if not o.exists(): sys.exit(0)
spec = json.loads((ep / "edit/episode.json").read_text(encoding="utf-8"))
for k, v in json.loads(o.read_text(encoding="utf-8")).items():
    seg = spec["segments"][int(k) - 1]
    for ab in v.pop("front", []):
        i = "ab".index(ab); seg["clips"][i] = seg["clips"][i].removesuffix("#front") + "#front"
    seg.update(v)
(ep / "edit/episode.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
print("overrides 적용", ep)
