"""건강 릴스 시리즈 편집 도구 (무료, 로컬).

사용:  python -I build_ep.py <episode.json>
episode.json (경로는 episode.json 기준 상대경로):
{
  "out": "final/ep02_1080x1920.mp4",
  "title": "같이 먹으면 손해 보는 조합",          # 화면 위 고정 제목
  "bgm": "../../../media/music/bgm-playful-01.mp3",  # 없으면 null
  "segments": [
    {"voice": "../ai/voice/seg01.mp3",
     "clips": ["../ai/clips/S01a.mp4", "../ai/clips/S01b.mp4"],
     "split": 0.45,                 # 첫 컷 비율 (생략 0.5)
     "counter": "1/5",              # 생략 가능
     "sub_y": 1250,                 # 생략 1250
     "chunks": [["빈속에 물만", [], false], ["기름기 조금 있는 밥이랑", ["기름기"], true]]}
  ]
}
chunks: [자막 글자, 노랑 강조할 말 목록, 효과음+줌 여부]. 자막 시간은 음성 인식으로 글자 위치를 맞춰 정한다.
"""
import json, os, re, subprocess, sys, pathlib, shutil

FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin")
FFMPEG = shutil.which("ffmpeg") or os.path.join(FF, "ffmpeg.exe")
FFPROBE = shutil.which("ffprobe") or os.path.join(FF, "ffprobe.exe")
TOOLS = pathlib.Path(__file__).resolve().parent
FONTS = TOOLS / "fonts"
GAP = 0.18  # 구간 사이 숨 쉬는 틈
HL = "&H3BD4FF&"


def run(args):
    r = subprocess.run([str(a) for a in args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit(f"명령 실패: {' '.join(map(str, args))[:300]}\n{r.stderr[-2000:]}")
    return r.stdout


def dur(p):
    return float(run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def norm(s):
    return re.sub(r"[^0-9A-Za-z가-힣]", "", s)


_model = None
def words_of(audio, work):
    global _model
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = work / (pathlib.Path(audio).stem + ".pcm")
    run([FFMPEG, "-v", "error", "-y", "-i", audio, "-ac", "1", "-ar", "16000", "-f", "s16le", pcm])
    a = np.fromfile(pcm, dtype=np.int16).astype(np.float32) / 32768.0
    if _model is None:
        _model = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = _model.transcribe(a, language="ko", word_timestamps=True, beam_size=5)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]


def chunk_times(chunks, words, seg_len):
    """자막 덩어리별 (시작, 끝) — 대본 글자 위치를 인식된 글자 위치에 비례로 맞춤."""
    wchars, acc = [], 0
    for w, s, e in words:
        n = max(1, len(norm(w)))
        wchars.append((acc, acc + n, s, e)); acc += n
    total_w = max(acc, 1)
    total_c = sum(len(norm(c[0])) for c in chunks) or 1

    def t_at(pos):  # 대본 글자 비율 -> 시간
        p = pos / total_c * total_w
        for a0, a1, s, e in wchars:
            if p <= a1:
                f = 0 if a1 == a0 else (p - a0) / (a1 - a0)
                return s + (e - s) * min(max(f, 0), 1)
        return wchars[-1][3] if wchars else seg_len

    out, pos = [], 0
    for c in chunks:
        n = len(norm(c[0]))
        st = t_at(pos + 0.01) if pos else (wchars[0][2] if wchars else 0)
        en = t_at(pos + n)
        out.append([st, en]); pos += n
    for i in range(len(out) - 1):
        out[i][1] = out[i + 1][0]
    out[-1][1] = min(seg_len, out[-1][1] + 0.4)
    return out


def ts(t):
    t = max(0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def styled(text, hls):
    for h in hls:
        text = text.replace(h, "{\\c" + HL + "}" + h + "{\\c&HFFFFFF&}", 1)
    return text


def fit_clip(src, d, dst, front=False):
    L = dur(src)
    r = d / L
    if front and r <= 1:
        f = "setpts=PTS"  # 앞부분만 그대로 잘라 쓰기
    elif 0.7 <= r <= 1.12:
        f = f"setpts=PTS*{r:.4f}"
    elif r < 0.7:
        f = "setpts=PTS*0.7"  # 너무 짧으면 조금 빠르게 + 앞부분만
    else:
        f = f"setpts=PTS*1.12,tpad=stop_mode=clone:stop_duration={d - L * 1.12 + 0.1:.3f}"
    run([FFMPEG, "-v", "error", "-y", "-i", src, "-an", "-vf",
         f"{f},scale=1080:-2:flags=lanczos,crop=1080:1920,fps=30,setsar=1,trim=duration={d:.3f},setpts=PTS-STARTPTS",
         "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", dst])


def main(spec_path):
    spec_path = pathlib.Path(spec_path).resolve()
    base = spec_path.parent
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    work = base / "_work"; work.mkdir(exist_ok=True)
    P = lambda p: str((base / p).resolve())

    events, punches, t0 = [], [], 0.0
    parts, voice_list, seg_spans, spans, gauges = [], [], [], [], []
    for k, seg in enumerate(spec["segments"]):
        v = P(seg["voice"]); sp = seg.get("speed", spec.get("speed", 1.0)); vlen = dur(v) / sp
        seg_len = vlen + spec.get("gap", GAP)
        ws = [(w, st / sp, en / sp) for w, st, en in words_of(v, work)]
        times = chunk_times(seg["chunks"], ws, vlen)
        y = seg.get("sub_y", 1380)
        for (text, hls, fx), (s, e) in zip(seg["chunks"], times):
            anim = "{\\fscx86\\fscy86\\t(0,90,\\fscx100\\fscy100)}" if (fx or hls) else ""
            events.append(f"Dialogue: 1,{ts(t0 + s)},{ts(t0 + e - 0.03)},Main,,0,0,0,,{{\\pos(540,{y})}}{anim}{styled(text, hls)}")
            if fx:
                punches.append(round(t0 + s, 2))
        b = seg.get("badge")  # {"text": "...", "chunk": 2, "dur": 2.0, "y": 1430}
        if b:
            bs = t0 + times[min(b.get("chunk", 0), len(times) - 1)][0]
            events.append(f"Dialogue: 2,{ts(bs)},{ts(bs + b.get('dur', 2.0))},Badge,,0,0,0,,{{\\pos(540,{b.get('y', 1500)})}}{b['text']}")
        seg_spans.append((t0, t0 + seg_len, seg.get("counter") or ""))
        g = seg.get("gauge")  # {"total": 누적값, "max": 400, "unit": "mg", "label": "오늘 카페인", "chunk": 2}
        if g:
            gs = t0 + times[min(g.get("chunk", 0), len(times) - 1)][0]
            gauges.append((gs, g))
        # 컷 나누기
        clips = seg["clips"]; split = seg.get("split", 0.5)
        lens = [seg_len] if len(clips) == 1 else [round(seg_len * split, 3), round(seg_len * (1 - split), 3)]
        use = seg.get("use", {})  # {"a": 최대초, "b": 최대초} -> 그 컷은 앞에서부터 그 길이까지만
        if len(clips) == 2 and "b" in use and lens[1] > use["b"]:
            lens = [round(seg_len - use["b"], 3), use["b"]]
        if len(clips) == 2 and "a" in use and lens[0] > use["a"]:
            lens = [use["a"], round(seg_len - use["a"], 3)]
        if len(clips) == 1 and "a" in use:
            lens = [seg_len]
        for j, (c, d) in enumerate(zip(clips, lens)):
            front = c.endswith("#front"); c = c.removesuffix("#front")
            front = front or ("ab"[j] in use)
            dst = work / f"p{k:02d}{j}.mp4"; fit_clip(P(c), d, dst, front); parts.append(dst)
            spans.append([f"S{k+1:02d}{'ab'[j]}", round(t0 + sum(lens[:j]), 2), round(t0 + sum(lens[:j + 1]), 2)])
        voice_list.append((v, t0, sp))
        t0 += seg_len
    total = round(t0 + spec.get("tail", 0.5), 2)

    # 영상 잇기 (+ 마지막 0.5초 멈춤)
    lst = work / "parts.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    raw = work / "raw.mp4"
    run([FFMPEG, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "tpad=stop_mode=clone:stop_duration=0.6",
         "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", raw])

    # 제목 (전체 고정)
    if spec.get("title"):  # 순서 표시(2/5)는 제목 줄 끝에 주황색으로 붙인다 (캐릭터 얼굴과 안 겹치게)
        for i, (a, b2, cnt) in enumerate(seg_spans):
            end = total if i == len(seg_spans) - 1 else b2
            tail = f"  {{\\c&H0055E0&}}{cnt}" if cnt else ""
            events.insert(0, f"Dialogue: 2,{ts(a)},{ts(end)},Title,,0,0,0,,{{\\pos(540,320)}}{spec['title']}{tail}")
    # 게이지: 화면 위쪽(제목 아래)에 누적 막대. 값이 바뀔 때 0.6초 동안 차오른다.
    W, H, X, Y = 820, 66, 130, 470
    prev = 0
    for i, (gs, g) in enumerate(gauges):
        end = gauges[i + 1][0] if i + 1 < len(gauges) else total
        mx = g.get("max", 400); cur = min(g["total"], mx * 1.25)
        if i > 0 and g.get("label") != gauges[i - 1][1].get("label"):
            prev = 0  # 라벨이 바뀌면(예: "아메리카노만 3잔") 누적이 아니라 0부터 다시 채운다
        p0, p1 = min(prev / mx, 1.25), min(cur / mx, 1.25)
        col = "&H3BD4FF&" if cur <= mx else "&H3030FF&"
        box = f"m 0 0 l {W} 0 l {W} {H} l 0 {H}"
        events.append(f"Dialogue: 2,{ts(gs)},{ts(end)},Gauge,,0,0,0,,{{\\an7\\pos({X},{Y})\\1c&H404040&\\1a&H40&\\p1}}{box}")
        fx0, fx1 = int(p0 * 100), int(p1 * 100)
        events.append(f"Dialogue: 3,{ts(gs)},{ts(end)},Gauge,,0,0,0,,{{\\an7\\pos({X},{Y})\\1c{col}\\fscx{fx0}\\t(0,600,\\fscx{fx1})\\p1}}{box}")
        events.append(f"Dialogue: 4,{ts(gs)},{ts(end)},GaugeText,,0,0,0,,{{\\an4\\pos({X + 16},{Y + H // 2})}}{g.get('label', '오늘 카페인')} {g['total']} / {mx}{g.get('unit', 'mg')}")
        prev = cur
    wm = spec.get("watermark", "@health_media_info")  # 계정 워터마크 (반투명, 제목 아래 + 화면 가운데 오른쪽)
    if wm:
        events.append(f"Dialogue: 3,{ts(0)},{ts(total)},Mark,,0,0,0,,{{\\pos(540,410)}}{wm}")
        events.append(f"Dialogue: 3,{ts(0)},{ts(total)},Mark,,0,0,0,,{{\\pos(860,1060)\\frz90\\alpha&H80&}}{wm}")
    ass = work / "subs.ass"
    ass.write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Noto Sans KR Black,98,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,9,3,5,60,60,0,1
Style: Title,Noto Sans KR Black,66,&H00111111,&H00111111,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,18,0,5,60,60,0,1
Style: Badge,Noto Sans KR Black,54,&H00111111,&H00111111,&H003BD4FF,&H003BD4FF,0,0,0,0,100,100,0,0,3,16,0,5,60,60,0,1
Style: Mark,Noto Sans KR Black,48,&H50FFFFFF,&H50FFFFFF,&H90000000,&HA0000000,0,0,0,0,100,100,0,0,1,3,0,5,60,60,0,1
Style: Gauge,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: GaugeText,Noto Sans KR Black,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,5,0,4,0,0,0,1
Style: Counter,Noto Sans KR Black,50,&H00111111,&H00111111,&H003BD4FF,&H003BD4FF,0,0,0,0,100,100,0,0,3,12,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(events) + "\n", encoding="utf-8")

    # 줌 펀치 (효과음 순간 0.3초 동안 8% 확대) + 4.5초 넘게 변화 없는 구간엔 소리 없는 줌을 자동으로 넣음
    cuts = sorted(set([0.0] + [p[1] for p in spans] + punches + [total]))
    zooms = list(punches)
    for a, b2 in zip(cuts, cuts[1:]):
        if b2 - a > 4.5:
            zooms.append(round((a + b2) / 2, 2))
    zexpr = "1" + "".join(f"+0.08*max(0,1-abs(t-{p})/0.15)" for p in sorted(zooms))
    sub_path = ass.as_posix().replace(":", "\\:")
    font_path = FONTS.as_posix().replace(":", "\\:")
    vf = (f"scale=w='trunc(1080*({zexpr})/2)*2':h='trunc(1920*({zexpr})/2)*2':eval=frame,crop=1080:1920,"
          f"subtitles='{sub_path}':fontsdir='{font_path}'")

    # 소리: 구간 음성 + 효과음 + 배경음악
    pop = work / "pop.wav"
    run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "aevalsrc='0.9*sin(2*PI*(900-5200*t)*t)*exp(-38*t)':s=48000:d=0.14", "-ac", "2", pop])
    ins, flt, mix, n = [], [], [], 0
    for v, st, vsp in voice_list:
        ins += ["-i", v]; ms = int(st * 1000)
        flt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={vsp},loudnorm=I=-15:TP=-2:LRA=7,adelay={ms}|{ms}[a{n}]"); mix.append(f"[a{n}]"); n += 1
    for p in punches:
        ins += ["-i", pop]; ms = int(p * 1000)
        flt.append(f"[{n}:a]adelay={ms}|{ms},volume=0.35[a{n}]"); mix.append(f"[a{n}]"); n += 1
    if spec.get("bgm"):
        ins += ["-stream_loop", "-1", "-i", P(spec["bgm"])]
        flt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total},volume=0.11,afade=t=out:st={total - 1.2}:d=1.2[a{n}]"); mix.append(f"[a{n}]"); n += 1
    flt.append(f"{''.join(mix)}amix=inputs={n}:normalize=0,apad=whole_dur={total},atrim=0:{total},loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    mixwav = work / "mix.wav"
    run([FFMPEG, "-v", "error", "-y", *ins, "-filter_complex", ";".join(flt), "-map", "[aout]", "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", mixwav])

    out = base / spec["out"]; out.parent.mkdir(parents=True, exist_ok=True)
    run([FFMPEG, "-v", "error", "-y", "-i", raw, "-i", mixwav, "-vf", vf,
         "-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "18", "-maxrate", "10M", "-bufsize", "20M",
         "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart",
         "-t", f"{total}", out])
    json.dump({"total": total, "punches": punches, "parts": spans}, open(work / "timeline.json", "w"), indent=1)
    print(f"완성: {out} ({total:.1f}초, 줌·효과음 {len(punches)}번)")


if __name__ == "__main__":
    main(sys.argv[1])
