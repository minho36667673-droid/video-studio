"""여러 이미지/영상 프레임을 한 장으로 모아 보기 (확인용).
python -I contact.py <out.jpg> <w> <h> <cols> <파일...>   (영상이면 파일:초 로 프레임 지정)
"""
import os, shutil, subprocess, sys

FF = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin")
FFMPEG = shutil.which("ffmpeg") or os.path.join(FF, "ffmpeg.exe")

out, w, h, cols, files = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5:]
args, filt = [], ""
for i, f in enumerate(files):
    if ":" in f[2:]:
        p, t = f.rsplit(":", 1); args += ["-ss", t, "-i", p]
    else:
        args += ["-i", f]
    filt += f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1[v{i}];"
n = len(files)
lay = "|".join(f"{(i % cols) * w}_{(i // cols) * h}" for i in range(n))
filt += "".join(f"[v{i}]" for i in range(n)) + (f"xstack=inputs={n}:layout={lay}:fill=white" if n > 1 else "null")
subprocess.run([FFMPEG, "-v", "error", "-y", *args, "-filter_complex", filt, "-frames:v", "1", out], check=True)
print(out)
