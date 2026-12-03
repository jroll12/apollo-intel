"""Force-align the approved script to a recorded voiceover with an offline speech model.

usage: python3 -I scripts/force-align.py <take.wav> <s14.json> <out-words.json>
Uses pocketsphinx's forced alignment (words come from the script, so recognition errors
cannot change the text; only the timing is estimated). Numbers and symbols are spelled out
for the pronunciation dictionary and mapped back to the written tokens.
"""
import json, re, subprocess, sys, tempfile, os
from pocketsphinx import Decoder, get_model_path

wav, script_path, out = sys.argv[1:4]
script = json.load(open(script_path))["body"]
tokens = script.split()

ONES = "zero one two three four five six seven eight nine".split()
SPOKEN = {
    "$445,000": "four hundred forty five thousand dollars",
    "6.3%": "six point three percent",
    "317-863-9011": " ".join(ONES[int(c)] for c in "3178639011"),
}
def spoken(tok):
    t = tok.strip(",.?:;")
    s = SPOKEN.get(t, t)
    s = re.sub(r"[^A-Za-z' ]", " ", s).lower()
    return s.split()

spoken_words, owner = [], []
for i, tok in enumerate(tokens):
    for w in spoken(tok):
        spoken_words.append(w)
        owner.append(i)

# 16 kHz mono 16-bit raw
with tempfile.TemporaryDirectory() as d:
    raw = os.path.join(d, "a.raw")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", raw], check=True)
    data = open(raw, "rb").read()

model = get_model_path()
dec = Decoder(hmm=os.path.join(model, "en-us/en-us"), dict=os.path.join(model, "en-us/cmudict-en-us.dict"), lm=None, loglevel="FATAL", samprate=16000)
dec.set_align_text(" ".join(spoken_words))
dec.start_utt()
dec.process_raw(data, full_utt=True)
dec.end_utt()

segs = [(s.word, s.start_frame / 100.0, s.end_frame / 100.0) for s in dec.seg()]
# drop silence / noise markers
segs = [s for s in segs if not s[0].startswith("<") and not s[0].startswith("[") and s[0] != "(NULL)"]
print(f"aligned {len(segs)} of {len(spoken_words)} spoken words")
if len(segs) != len(spoken_words):
    print("WARNING: word count mismatch; falling back is advised")

words = {}
for (w, a, b), i in zip(segs, owner):
    words.setdefault(i, [a, b])
    words[i][0] = min(words[i][0], a)
    words[i][1] = max(words[i][1], b)
res = []
for i, tok in enumerate(tokens):
    a, b = words.get(i, [None, None])
    res.append({"i": i, "text": tok, "start": a, "end": b})
json.dump({"words": res, "spoken": len(spoken_words), "aligned": len(segs)}, open(out, "w"), indent=1)
for r in res:
    print(f"{r['start']:6.2f} {r['end']:6.2f}  {r['text']}")
