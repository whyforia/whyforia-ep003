"""English captions (.srt) from the mix timeline: one cue per sentence chunk, timed on the spoken words.
Usage: python3 scripts/make_captions.py <timeline.json> <out.srt>
Numbers are written as people read them (2027, 65%), not as spoken words."""
import json
import re
import sys

tl = json.load(open(sys.argv[1]))
WRITE = [
    (r"\btwo thousand and thirty-five\b", "2035"), (r"\btwenty thirty-five\b", "2035"), (r"\btwenty thirty\b", "2030"),
    (r"\btwenty twenty-(one|five|six|seven|eight|nine)\b", lambda m: "202" + {"one": "1", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9"}[m.group(1)]),
    (r"\bAgent (One|Two|Three|Four|Five)\b", lambda m: "Agent-" + {"One": "1", "Two": "2", "Three": "3", "Four": "4", "Five": "5"}[m.group(1)]),
    (r"\bAI twenty twenty-seven\b", "AI 2027"),
    (r"\bsixty-five percent\b", "65%"), (r"\bfifty percent\b", "50%"), (r"\bthirty percent\b", "30%"),
    (r"\btwelve percent\b", "12%"), (r"\bfour percent\b", "4%"), (r"\bSixty percent\b", "60%"),
    (r"\bseventy-five\b", "75%"), (r"\btwo hundred thousand\b", "200,000"), (r"\bthree hundred thousand\b", "300,000"),
    (r"\bfour hundred thousand\b", "400,000"), (r"\bfifty thousand\b", "50,000"), (r"\bTen thousand\b", "10,000"),
    (r"\bthree terabytes\b", "3 terabytes"), (r"\bsix to four\b", "6 to 4"), (r"\bSix to four\b", "6 to 4"),
]


def written(s):
    for a, b in WRITE:
        s = re.sub(a, b, s, flags=re.I)
    return s


def ts(x):
    h, r = divmod(max(0.0, x), 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}".replace(",1000", ",999")


cues = []
for l in tl["lines"]:
    text = written(l["text"])
    parts = [p.strip() for p in re.split(r"(?<=[.?!])\s+", text) if p.strip()]
    words = l.get("words") or []
    n_total = max(1, len(re.findall(r"\S+", l["text"])))
    t0, t1 = l["start"], l["end"]
    spoken = re.split(r"(?<=[.?!])\s+", l["text"])
    k = 0
    for i, p in enumerate(parts):
        nw = len(re.findall(r"\S+", spoken[i] if i < len(spoken) else p))
        a = t0 + (t1 - t0) * k / n_total
        b = t0 + (t1 - t0) * (k + nw) / n_total
        if words:
            wi = min(len(words) - 1, k)
            wj = min(len(words) - 1, k + nw - 1)
            a, b = words[wi][1], words[wj][2]
        k += nw
        # wrap to <= 42 chars per line, max 2 lines
        lines, cur = [], ""
        for w in p.split():
            if len(cur) + len(w) + 1 > 42 and cur:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        cues.append((a, max(b, a + 0.9), "\n".join(lines[:2]) if len(lines) <= 2 else "\n".join([" ".join(lines[:len(lines) // 2]), " ".join(lines[len(lines) // 2:])])))
out = []
for n, (a, b, s) in enumerate(cues, 1):
    if n < len(cues):
        b = min(b, cues[n][0] - 0.02)
    out.append(f"{n}\n{ts(a)} --> {ts(b)}\n{s}\n")
open(sys.argv[2], "w").write("\n".join(out))
print(len(cues), "cues")
