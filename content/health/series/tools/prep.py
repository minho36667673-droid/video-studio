"""shots.json → AI 생성 요청 / 편집 설정 만들기 (무료, 로컬).

python -I prep.py <ep폴더> sheets          # 새 캐릭터 시트 이미지 요청 JSON 출력
python -I prep.py <ep폴더> scenes          # 장면 첫 화면 이미지 요청 JSON (ai/jobs.json의 캐릭터 job 필요)
python -I prep.py <ep폴더> videos          # 장면 영상 요청 JSON (ai/jobs.json의 장면 job 필요)
python -I prep.py <ep폴더> voices          # 구간 음성 요청 JSON
python -I prep.py <ep폴더> episode         # edit/episode.json 만들기 (+ edit/final/caption.txt)
ai/jobs.json: {"chars": {"id": "job"}, "scenes": {"S01a": "job"}, "videos": {...}, "voices": {...}}
"""
import json, sys, pathlib

STYLE = ("Original character design sheet, cute stylized 3D animated movie style, soft studio lighting, "
         "plain light warm-grey background. Character: {d}. Show 4 poses in a row: front view neutral, "
         "three-quarter view, a surprised or pouty expression, a happy cheering pose. Consistent proportions "
         "and colors across poses. No text, no letters, no logos, no labels.")
SCENE_TAIL = (" Keep each character exactly as in the reference sheets (same shape, colors, face). Vertical 9:16 "
              "full-bleed composition, the background continues naturally to every edge of the frame (no borders, no "
              "inset picture, no blurred bands); characters large in the middle of the frame. Cute stylized "
              "3D animated movie look, warm soft light, shallow depth of field. No text, no letters, no logos.")
MOTION_TAIL = (" Big exaggerated squash-and-stretch cartoon animation, lively Pixar-like timing. Keep characters' "
               "shapes and colors unchanged. No text.")
VOICE = {"model": "qwen_audio_tts", "voice_type": "element", "voice_id": "833c1577-3812-4f07-8290-066126aa986f",
         "language": "ko", "speech_rate": 1.15, "seed": 777,
         "instruction": "밝고 다정한 대화 톤. 친구에게 수다 떨듯 자연스럽게, 억양과 세기를 끝까지 일정하게"}
STYLE_REF = "299d20fe-a5a5-41de-bc7b-d680e3e5ead4"  # 1편 비타민D 시트 (그림체 기준)


def add_marks(chunks, voice):
    """대사에서 물음표·느낌표로 끝나는 자막 덩어리에 그 부호를 붙인다 (질문이 명령처럼 읽히지 않게)."""
    out, cur = [], 0
    for text, hl, fx in chunks:
        t = text.rstrip()
        i = voice.find(t.rstrip("?!~.,"), cur)
        if i >= 0:
            j = i + len(t.rstrip("?!~.,")); cur = j
            nxt = voice[j:j + 1]
            if nxt in "?!" and not t.endswith(nxt):
                t = t.rstrip(".,") + nxt
        out.append([t, hl, fx])
    return out


def main(ep, what):
    ep = pathlib.Path(ep)
    shots = json.loads((ep / "plan/shots.json").read_text(encoding="utf-8"))
    jp = ep / "ai/jobs.json"
    jobs = json.loads(jp.read_text(encoding="utf-8")) if jp.exists() else {}
    chars = {c["id"]: c for c in shots["characters"]}
    reqs = []
    if what == "sheets":
        i = 0
        for c in shots["characters"]:
            if c.get("job"):
                continue
            i += 1
            reqs.append({"index": i, "_id": c["id"], "params": {"model": "nano_banana_2", "aspect_ratio": "1:1", "resolution": "1k",
                         "medias": [{"value": STYLE_REF, "role": "image_references"}],
                         "prompt": STYLE.format(d=c["design"]) + " Match the art style of the reference image, but design a new character."}})
    elif what == "scenes":
        cj = {**{c["id"]: c["job"] for c in shots["characters"] if c.get("job")}, **jobs.get("chars", {})}
        i = 0
        for k, seg in enumerate(shots["segments"], 1):
            for j, sh in enumerate(seg["shots"]):
                i += 1
                sid = f"S{k:02d}{'ab'[j]}"
                reqs.append({"index": i, "_id": sid, "params": {"model": "nano_banana_2", "aspect_ratio": "9:16", "resolution": "1k",
                             "medias": [{"value": cj[c], "role": "image_references"} for c in sh["chars"]],
                             "prompt": sh["image_prompt"].replace("No text, no letters, no logos.", "").strip() + SCENE_TAIL}})
    elif what == "videos":
        i = 0
        for k, seg in enumerate(shots["segments"], 1):
            for j, sh in enumerate(seg["shots"]):
                i += 1
                sid = f"S{k:02d}{'ab'[j]}"
                reqs.append({"index": i, "_id": sid, "params": {"model": "grok_video_v15_lite", "duration": int(sh.get("seconds", 5)),
                             "aspect_ratio": "9:16", "resolution": "720p",
                             "medias": [{"value": jobs["scenes"][sid], "role": "start_image"}],
                             "prompt": sh["motion_prompt"].replace("No text.", "").strip() + MOTION_TAIL}})
    elif what == "voices":
        for k, seg in enumerate(shots["segments"], 1):
            reqs.append({"index": k, "_id": f"seg{k:02d}", "params": {**VOICE, "prompt": seg["voice_text"]}})
    elif what == "episode":
        segs = []
        for k, seg in enumerate(shots["segments"], 1):
            segs.append({"voice": f"../ai/voice/seg{k:02d}.mp3",
                         "clips": [f"../ai/clips/S{k:02d}{'ab'[j]}.mp4" for j in range(len(seg["shots"]))],
                         "split": seg.get("split", 0.5), "counter": seg.get("counter"),
                         "sub_y": seg.get("sub_y", 1380), "chunks": add_marks(seg["chunks"], seg["voice_text"]),
                         **({"badge": seg["badge"]} if seg.get("badge") else {}),
                         **({"gauge": seg["gauge"]} if seg.get("gauge") else {})})
        spec = {"out": f"final/{ep.name}_1080x1920.mp4", "title": shots["title"],
                "bgm": "../../../media/music/bgm-playful-01.mp3", "segments": segs}
        (ep / "edit/final").mkdir(parents=True, exist_ok=True)
        (ep / "edit/episode.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
        (ep / "edit/final/caption.txt").write_text(shots["caption"], encoding="utf-8")
        print("edit/episode.json, edit/final/caption.txt 작성")
        return
    idmap = {r["index"]: r.pop("_id") for r in reqs}
    (ep / "ai").mkdir(parents=True, exist_ok=True)
    (ep / f"ai/req-{what}.json").write_text(json.dumps({"map": idmap, "requests": reqs}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"map": idmap}, ensure_ascii=False))
    print(json.dumps(reqs, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
