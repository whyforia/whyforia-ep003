"""English captions (SRT) for ep. 010, from the exact voice timeline + the spoken lines turned back into
written form (digits, names, tickers). Timing: graphics/motion/ep010_full.timeline.json (voice events).
Usage: python3 scripts/make_captions_ep010.py  ->  episodes/publish/010-captions-en.srt
"""
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
R = [("seven point two billion dollars", "$7.2 billion"), ("Seven point two billion dollars", "$7.2 billion"),
     ("Week five.", "Week 5."), ("One thousand dollars.", "$1,000."), ("a hundred and forty.", "$140."),
     ("ten thousand. Then thirty.", "$10,000. Then $30,000."), ("week twelve", "week 12"),
     ("one point two million dollars", "$1.2 million"), ("Week thirteen.", "Week 13."), ("twenty percent", "20%"),
     ("one point two million is", "$1.2 million is"), ("two hundred and forty thousand", "$240,000"),
     ("Week fourteen.", "Week 14."), ("week fourteen", "week 14"), ("Day one,", "Day 1,"), ("Day ten,", "Day 10,"),
     ("Day thirty,", "Day 30,"), ("twenty twenty-five", "2025"), ("twenty twenty-six", "2026"),
     ("at least ten forced-labour", "at least 10 forced-labour"), ("twelve hundred and fifty phones", "1,250 phones"),
     ("thirty million dollars a day", "$30 million a day"),
     ("one hundred and twenty-seven thousand, two hundred and seventy-one bitcoin", "127,271 bitcoin"),
     ("About fifteen billion dollars", "About $15 billion"), ("sixty-one thousand complaints", "61,000 complaints"),
     ("between eighty-eight and a hundred and fourteen billion dollars", "between $88 billion and $114 billion"),
     ("three thousand seven hundred and eighty", "3,780"), ("seventy-eight percent", "78%")]
TEXT = {}
for d in json.load(open(os.path.join(ROOT, "sound/ep010/ep010_written.json"))):
    t = d["text"]
    for a, b in R:
        t = t.replace(a, b)
    TEXT[d["id"]] = t
TL = json.load(open(os.path.join(ROOT, "graphics/motion/ep010_full.timeline.json")))
OUT = os.path.join(ROOT, "episodes/publish/010-captions-en.srt")
MAX = 84


def _balanced(p):
    """Split a long sentence into the fewest pieces <= MAX, cutting at commas/colons when close to the
    balanced point, otherwise at a space; no short widows."""
    words = p.split(" ")
    k = -(-len(p) // MAX)
    while True:
        target = len(p) / k
        out, cur = [], ""
        for w in words:
            cand = (cur + " " + w).strip()
            if cur and len(cand) > target + 12 and len(out) < k - 1:
                out.append(cur)
                cur = w
            elif cur and cur.endswith((",", ":", ";")) and len(cur) >= target * 0.7 and len(out) < k - 1:
                out.append(cur)
                cur = w
            else:
                cur = cand
        out.append(cur)
        if all(len(x) <= MAX for x in out):
            return out
        k += 1


def chunks(text):
    parts = re.split(r"(?<=[.!?\"])\s+(?=[A-Z\"])", text.strip())
    out = []
    for p in parts:
        out += _balanced(p) if len(p) > MAX else [p]
    merged = []
    for c in out:
        if merged and len(merged[-1]) + 1 + len(c) <= MAX and (len(c) < 30 or len(merged[-1]) < 30):
            merged[-1] = merged[-1] + " " + c
        else:
            merged.append(c)
    return merged


def ts(t):
    t = max(0.0, t)
    h, r = divmod(int(round(t * 1000)), 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main():
    voices = [e for e in TL["events"] if e["kind"] == "voice"]
    cues = []
    for e in voices:
        text = TEXT[e["id"]]
        cs = chunks(text)
        total = sum(len(c) for c in cs)
        t = e["t"]
        for c in cs:
            d = e["dur"] * len(c) / total
            cues.append((t, t + d, c))
            t += d
    # no overlaps, small gap
    fixed = []
    for i, (a, b, c) in enumerate(cues):
        if i + 1 < len(cues):
            b = min(b, cues[i + 1][0] - 0.04)
        fixed.append((a, max(b, a + 0.6), c))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        for i, (a, b, c) in enumerate(fixed, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{c}\n\n")
    print(len(fixed), "cues ->", OUT)


if __name__ == "__main__":
    main()
