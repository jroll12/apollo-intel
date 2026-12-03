"""Clean a roomy phone recording and thin the music bed. Timing is preserved (no latency), so the
existing timeline stays valid.

Voice:  single-channel WPE dereverberation (removes the late room tail) ->
        high-pass 100 Hz -> cut low-mid boxiness -> add presence/air -> de-ess -> compress ->
        loudnorm -16 LUFS -> gentle downward expander to keep what is left of the tail down.
Music:  high-pass 100 Hz (the generated track is mostly sub bass) -> small low-mid cut ->
        gentle top-end lift -> loudness matched to the original track.

usage: python3 -I scripts/voice-clean.py
"""
import os, subprocess, sys
import numpy as np
import soundfile as sf
from nara_wpe.wpe import wpe_v8
from nara_wpe.utils import stft, istft

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW = os.path.join(ROOT, "audio", "raw")
os.chdir(ROOT)

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# ---- 1. same take window as swap-vo.py used (starts 1.15 s into the memo) ----
full = os.path.join(RAW, "jarret-full.wav")
trim = os.path.join(RAW, "take0-dry-in.wav")
run(["ffmpeg", "-v", "error", "-y", "-ss", "1.15", "-to", "40.95", "-i", full, "-c:a", "pcm_f32le", trim])
x, sr = sf.read(trim)
assert sr == 48000

# ---- 2. dereverberation (WPE) ----
size, shift = 1024, 256
Y = stft(x[None, :], size=size, shift=shift).transpose(2, 0, 1)  # (F, D, T)
Z = wpe_v8(Y, taps=12, delay=3, iterations=4, statistics_mode="full")
z = istft(Z.transpose(1, 2, 0), size=size, shift=shift)[0]
z = z[: len(x)]
if len(z) < len(x):
    z = np.pad(z, (0, len(x) - len(z)))
dry = os.path.join(RAW, "take0-wpe.wav")
sf.write(dry, z.astype(np.float32), sr, subtype="FLOAT")

# ---- 3. tone, dynamics, loudness ----
chain = ",".join([
    "highpass=f=100:poles=2",
    "equalizer=f=320:t=q:w=1.0:g=-2.5",   # boxy low-mids
    "equalizer=f=3000:t=q:w=0.9:g=3",      # presence
    "highshelf=f=7500:g=2.5",              # air
    "deesser=i=0.4",
    "acompressor=threshold=-21dB:ratio=3:attack=8:release=160:makeup=3",
    "loudnorm=I=-16:TP=-2:LRA=7",
    "compand=attacks=0.004:decays=0.10:points=-90/-90|-62/-78|-46/-56|-36/-36|0/0",
    "alimiter=limit=0.89",
    "aresample=48000",
])
out = os.path.join(RAW, "take0-clean.wav")
run(["ffmpeg", "-v", "error", "-y", "-i", dry, "-af", chain, out])
os.makedirs("public/audio", exist_ok=True)
run(["ffmpeg", "-v", "error", "-y", "-i", out, "-c:a", "libmp3lame", "-b:a", "192k", "public/audio/vo.mp3"])

# ---- 4. music: thin the bass, add top end, keep the same loudness ----
orig = "audio/music.mp3"
def lufs(path, af=""):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", (af + "," if af else "") + "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    import re
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(m[-1])
tone = "highpass=f=100:poles=2,equalizer=f=250:t=q:w=1.0:g=-3,equalizer=f=4500:t=q:w=0.7:g=3,highshelf=f=9000:g=3"
l0 = lufs(orig)
l1 = lufs(orig, tone)
gain = l0 - 1.0 - l1
print(f"music loudness {l0:.1f} LUFS -> filtered {l1:.1f}; makeup {gain:+.1f} dB")
run(["ffmpeg", "-v", "error", "-y", "-i", orig, "-af", f"{tone},volume={gain}dB,alimiter=limit=0.89", "-c:a", "libmp3lame", "-b:a", "192k", "public/audio/music.mp3"])
print("done")
