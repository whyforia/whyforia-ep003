"""Render candidate narrator voices on CPU with the official ZONOS3 ggml CLI and its steering bundle.

Usage: python3 scripts/voice_design.py <candidates.json> <zonos_checkout> <models_dir> <out_dir>
For each candidate: zonos3-cli with the base voice's speaker embedding (assets/default_voices/English/<base>.embedding.npy)
and the Voice Studio controls as --control set.direction=dose. Every take is checked (duration vs the text, and a
faster-whisper transcript vs the text); a failed take is retried with the next seed. Writes <id>.wav/.mp3 and report.md.
"""
import json, os, re, subprocess, sys, time
import soundfile as sf

cfg_path, zonos, models, out = sys.argv[1:5]
cfg = json.load(open(cfg_path))
os.makedirs(out, exist_ok=True)
cli = os.path.join(zonos, "servers/ggml/build/zonos3-cli")
backbone = os.path.join(models, "gguf/backbone-ptq.gguf")
voices = os.path.join(zonos, "assets/default_voices/English")
text = cfg["text"]
words = re.findall(r"[a-z']+", text.lower())
expect_s = len(words) / 2.6          # ~156 words/min

from faster_whisper import WhisperModel
asr = WhisperModel("small.en", device="cpu", compute_type="int8")

import numpy as np

def check(wav):
    a, sr = sf.read(wav, dtype="float32")
    if a.ndim > 1:
        a = a.mean(axis=1)
    dur = len(a) / sr
    # faster-whisper takes a 16 kHz float32 array (its own file decoder needs a PyAV it may not get along with)
    x16 = np.interp(np.arange(0, len(a), sr / 16000.0), np.arange(len(a)), a).astype(np.float32)
    segs, _ = asr.transcribe(x16, language="en", beam_size=5)
    heard = " ".join(s.text for s in segs)
    hw = re.findall(r"[a-z']+", heard.lower())
    hit = sum(1 for w in words if w in hw) / len(words)
    extra = len(hw) / len(words)      # > 1.3: the model kept talking past the text
    ok = (0.6 * expect_s <= dur <= 1.8 * expect_s) and hit >= 0.85 and extra <= 1.3
    return ok, dur, hit, heard.strip()

rows = []
for c in cfg["candidates"]:
    emb = os.path.join(voices, c["base"] + ".embedding.npy")
    best = None
    for seed in c.get("seeds", cfg["seeds"]):
        wav = os.path.join(out, f"{c['id']}_s{seed}.wav")
        # zonos3-cli --tts takes no --language (text normalization is en_us; --language is for --phonemize only)
        cmd = [cli, backbone, "--tts", text, wav, "--speaker-embedding", emb, "--seed", str(seed), "--cpu"]
        for k, v in c["controls"].items():
            cmd += ["--control", f"{k}={v}"]
        t = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True)
        gen = time.time() - t
        if p.returncode != 0 or not os.path.exists(wav):
            print(c["id"], seed, "FAILED", p.stderr[-2000:], flush=True)
            rows.append((c, seed, False, 0, 0, "cli error: " + p.stderr.strip().splitlines()[-1][:200] if p.stderr.strip() else "cli error", gen))
            continue
        ok, dur, hit, heard = check(wav)
        print(c["id"], seed, "ok" if ok else "BAD", f"{dur:.1f}s", f"{hit:.0%}", f"gen {gen:.0f}s", flush=True)
        rows.append((c, seed, ok, dur, hit, heard, gen))
        if ok:
            best = wav
            break
    if best:
        final = os.path.join(out, c["id"] + ".wav")
        os.replace(best, final)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-c:a", "libmp3lame", "-q:a", "2",
                        final[:-4] + ".mp3"], check=True)

lines = ["# Voice design run", "", f"Text ({len(words)} words, expected ~{expect_s:.0f} s): {text}", "",
         "| candidate | base | controls | seed | ok | duration | words heard | gen time | transcript |",
         "|---|---|---|---|---|---|---|---|---|"]
for c, seed, ok, dur, hit, heard, gen in rows:
    ctl = ", ".join(f"{k}={v}" for k, v in c["controls"].items())
    lines.append(f"| {c['id']} | {c['base']} | {ctl} | {seed} | {'yes' if ok else 'NO'} | {dur:.1f} s | {hit:.0%} | {gen:.0f} s | {heard} |")
open(os.path.join(out, "report.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
