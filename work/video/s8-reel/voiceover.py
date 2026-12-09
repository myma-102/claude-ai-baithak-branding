"""Rough robot voiceover for the reel, one clip per caption, placed at that caption's start time.

Uses espeak-ng (offline). Urdu lines are written in Urdu script for the 'ur' voice; lines that are
English in the script use the 'en' voice. A clip that runs past its slot is sped up to fit.
Usage: python3 voiceover.py   -> out/voiceover.wav and out/session8-reel-draft-voice.mp4
"""
import os, subprocess, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
TMP = os.path.join(OUT, "vo")
os.makedirs(TMP, exist_ok=True)
RATE = 22050
DURATION = 52.0

# (start time, voice, text) - the times match CAPS in reel.html
LINES = [
    (0.0, "en", "Excuse me?"),
    (0.9, "ur", "تم وہی ہو نا"),
    (2.2, "ur", "جس نے اپنے فون میں"),
    (3.4, "ur", "دس ایپ آئیڈیاز"),
    (4.4, "ur", "لکھ کر رکھے ہوئے ہیں"),
    (5.6, "ur", "اور ابھی تک"),
    (6.6, "ur", "ایک بھی لائیو نہیں ہوا"),
    (8.6, "ur", "دیکھو"),
    (9.2, "ur", "آئیڈیاز ہر کسی کے پاس ہیں"),
    (10.6, "ur", "چائے پیتے ہوئے"),
    (11.6, "ur", "ہر دوسرا تیسرا بندہ"),
    (12.8, "ur", "اپنے دماغ میں"),
    (13.8, "ur", "ساس پہ ایپ بنا رہا ہوتا ہے"),
    (15.4, "ur", "مسئلہ تب آتا ہے"),
    (16.8, "ur", "جب باری آتی ہے"),
    (18.0, "ur", "اسے ایکچولی"),
    (19.0, "ur", "بِلڈ کرنے کی"),
    (20.6, "ur", "چیٹ جی پی ٹی اور وائب کوڈنگ"),
    (21.8, "ur", "ٹرائی کر لی"),
    (22.6, "ur", "چھوٹے موٹے پروجیکٹس"),
    (23.6, "ur", "بھی بنا لیے؟"),
    (24.6, "ur", "پر اب آگے کیا؟"),
    (26.0, "en", "Production ready product"),
    (27.5, "ur", "کیسے بنتا ہے"),
    (29.0, "en", "Don't worry."),
    (30.0, "en", "That's why A I Bae-thuk Pakistan"),
    (31.35, "en", "is back"),
    (32.0, "en", "with Session eight"),
    (33.4, "en", "Beyond Vibe Coding"),
    (36.0, "ur", "مجھے پتا ہے"),
    (36.9, "ur", "تمہیں لیکچر پسند نہیں"),
    (38.4, "ur", "اس لیے یہاں"),
    (39.2, "ur", "لیکچر سے زیادہ"),
    (40.2, "ur", "ہینڈز آن کام ہوگا"),
    (42.2, "ur", "ارے ارے"),
    (43.0, "ur", "اپنے اس دوست کو"),
    (44.1, "ur", "تو ٹیگ کر دو"),
    (45.2, "ur", "جس کے آئیڈیاز"),
    (46.1, "ur", "صرف نوٹس میں ہی"),
    (47.2, "ur", "پڑے رہتے ہیں"),
]
END_OF_SPEECH = 48.4


def read(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == RATE and w.getnchannels() == 1, (w.getframerate(), w.getnchannels())
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)


def trim(x, thr=250):
    idx = np.where(np.abs(x) > thr)[0]
    return x if len(idx) == 0 else x[max(0, idx[0] - 200): idx[-1] + 600]


track = np.zeros(int(DURATION * RATE), dtype=np.float32)
report = []
prev_end = 0.0
MAX_LAG = 0.3      # a clip may start or finish this far behind its caption before it gets sped up
MAX_TEMPO = 1.45
for i, (start, voice, text) in enumerate(LINES):
    nxt = LINES[i + 1][0] if i + 1 < len(LINES) else END_OF_SPEECH
    raw = os.path.join(TMP, "c%02d.wav" % i)
    subprocess.run(["espeak-ng", "-v", voice, "-s", "178", "-p", "42", "-a", "120", "-w", raw, text], check=True)
    x = trim(read(raw))
    dur = len(x) / RATE
    begin = max(start, prev_end + 0.03)
    room = nxt + MAX_LAG - begin
    tempo = 1.0
    if dur > room:
        tempo = min(MAX_TEMPO, dur / room)
        tin, tout = os.path.join(TMP, "t%02d_in.wav" % i), os.path.join(TMP, "t%02d.wav" % i)
        with wave.open(tin, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(x.astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tin, "-filter:a", "atempo=%.3f" % tempo, "-ar", str(RATE), "-ac", "1", tout], check=True)
        x = read(tout)
    a = int(begin * RATE)
    x = x[: len(track) - a]
    track[a: a + len(x)] += x
    prev_end = begin + len(x) / RATE
    report.append((start, voice, round(begin - start, 2), round(prev_end - nxt, 2), round(tempo, 2)))

track = (track * (26000.0 / max(1.0, float(np.abs(track).max())))).astype(np.int16)   # normalise, no clipping
wav = os.path.join(OUT, "voiceover.wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(track.tobytes())
video = os.path.join(OUT, "session8-reel-draft.mp4")
final = os.path.join(OUT, "session8-reel-draft-voice.mp4")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", final], check=True)
print("clips", len(report), "| sped up", sum(1 for r in report if r[4] > 1.0), "| max tempo", max(r[4] for r in report),
      "| latest start behind its caption %.2fs" % max(r[2] for r in report), "| peak", int(np.abs(track).max()))
