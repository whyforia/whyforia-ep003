"""Join the rendered reference lines into one clip (0.45 s between lines) -> <out>.wav and <out>.mp3.
Usage: python3 scripts/make_reference.py <lines.json> <lines_dir> <out_base>"""
import json, subprocess, sys
import numpy as np
import soundfile as sf

lines, d, base = sys.argv[1:4]
parts, sr = [], None
for ln in json.load(open(lines)):
    a, r = sf.read(f"{d}/{ln['id']}.wav", dtype="float32")
    sr = sr or r
    nz = np.where(np.abs(a) > 0.004)[0]            # trim leading/trailing silence, keep 80 ms of tail
    a = a[max(0, nz[0] - int(0.03 * sr)): min(len(a), nz[-1] + int(0.08 * sr))]
    parts += [a, np.zeros(int(0.45 * sr), np.float32)]
x = np.concatenate(parts[:-1])
x = x / max(1e-6, np.abs(x).max()) * 0.89
sf.write(base + ".wav", x, sr)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base + ".wav", "-c:a", "libmp3lame", "-q:a", "2", base + ".mp3"], check=True)
print(f"reference: {len(x) / sr:.1f} s")
