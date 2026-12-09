"""Natural female Urdu voiceover for the reel, and a timing file so the video follows the voice.

Voice: Google Translate's Urdu voice through gTTS (an online service, so the script text is sent to Google).
Each phrase is spoken as a whole for natural intonation, then given its own pace and pitch so the read
rises and falls with the script. The start time of every caption is worked out from the audio and written
to timing.js, which reel.html picks up.

Usage: python3 voiceover_natural.py   -> out/voice-natural.wav and timing.js
"""
import json, os, subprocess, wave
import numpy as np
from gtts import gTTS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
TMP = os.path.join(OUT, "vo-natural")
os.makedirs(TMP, exist_ok=True)
RATE = 24000

# Each phrase: (caption chunks in order, tempo, pitch ratio, loudness, pause after in seconds).
# One chunk = one caption in reel.html's CAPS, in the same order (40 captions).
PHRASES = [
    (["ایکسکیوز می؟"], 1.12, 1.06, 1.10, 0.22),
    (["تم وہی ہو نا،"], 1.18, 1.03, 1.00, 0.10),
    (["جس نے اپنے فون میں", "دس ایپ آئیڈیاز", "لکھ کر رکھے ہوئے ہیں؟"], 1.22, 1.02, 1.00, 0.16),
    (["اور ابھی تک", "ایک بھی لائیو نہیں ہوا!"], 1.14, 0.985, 1.08, 0.42),
    (["دیکھو،", "آئیڈیاز ہر کسی کے پاس ہیں۔"], 1.20, 1.02, 1.00, 0.18),
    (["چائے پیتے ہوئے", "ہر دوسرا تیسرا بندہ"], 1.24, 1.03, 1.00, 0.08),
    (["اپنے دماغ میں", "ساس پہ ایپ بنا رہا ہوتا ہے۔"], 1.24, 1.01, 1.00, 0.34),
    (["مسئلہ تب آتا ہے،", "جب باری آتی ہے"], 1.14, 0.98, 1.06, 0.08),
    (["اِسے ایکچولی", "بِلڈ کرنے کی۔"], 1.10, 0.97, 1.08, 0.45),
    (["چیٹ جی پی ٹی اور وائب کوڈنگ", "ٹرائی کر لی،"], 1.24, 1.03, 1.00, 0.10),
    (["چھوٹے موٹے پروجیکٹس", "بھی بنا لیے؟"], 1.22, 1.04, 1.00, 0.22),
    (["پر اب آگے کیا؟"], 1.10, 1.05, 1.08, 0.24),
    (["پروڈکشن ریڈی پروڈکٹ", "کیسے بنتا ہے؟"], 1.12, 1.00, 1.04, 0.50),
    (["ڈونٹ وری!"], 1.06, 0.97, 1.06, 0.26),
    (["دیٹس وائے، اے آئی بیٹھک پاکستان", "اِز بیک"], 1.18, 1.03, 1.06, 0.14),
    (["وِد سیشن ایٹ،", "بیونڈ وائب کوڈنگ!"], 1.10, 1.05, 1.12, 0.95),
    (["مجھے پتا ہے", "تمہیں لیکچر پسند نہیں،"], 1.20, 1.00, 1.00, 0.12),
    (["اس لیے یہاں", "لیکچر سے زیادہ", "ہینڈز آن کام ہوگا۔"], 1.16, 1.03, 1.06, 0.42),
    (["ارے ارے!"], 1.12, 1.07, 1.10, 0.14),
    (["اپنے اُس دوست کو", "تو ٹیگ کر دو،"], 1.20, 1.03, 1.02, 0.10),
    (["جس کے آئیڈیاز", "صرف نوٹس میں ہی", "پڑے رہتے ہیں۔"], 1.16, 0.99, 1.00, 0.45),
]
END_CARD = 3.8


def run(*a):
    subprocess.run(list(a), check=True)


def read(path):
    with wave.open(path, "rb") as w:
        assert w.getframerate() == RATE and w.getnchannels() == 1
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)


def letters(s):
    return max(1, sum(1 for c in s if c.isalpha()))


clips, cap_times, t = [], [], 0.0
for i, (chunks, tempo, pitch, gain, pause) in enumerate(PHRASES):
    text = " ".join(chunks)
    mp3 = os.path.join(TMP, "p%02d.mp3" % i)
    if not os.path.exists(mp3):
        gTTS(text, lang="ur").save(mp3)
    wav = os.path.join(TMP, "p%02d.wav" % i)
    trim = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse"
    run("ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-af",
        "%s,rubberband=tempo=%.3f:pitch=%.3f,volume=%.2f" % (trim, tempo, pitch, gain), "-ar", str(RATE), "-ac", "1", wav)
    x = read(wav)
    dur = len(x) / RATE
    total = sum(letters(c) for c in chunks)
    acc = 0
    for c in chunks:
        cap_times.append(round(t + dur * acc / total, 3))
        acc += letters(c)
    clips.append((t, x))
    t += dur + pause

speech_end = t
total = speech_end + END_CARD
track = np.zeros(int(total * RATE) + RATE, dtype=np.float32)
for start, x in clips:
    a = int(start * RATE)
    track[a:a + len(x)] += x
track = track[: int(total * RATE)]
track = (track * (27000.0 / max(1.0, float(np.abs(track).max())))).astype(np.int16)
with wave.open(os.path.join(OUT, "voice-natural.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(track.tobytes())

assert len(cap_times) == 40, len(cap_times)
cap_times.append(round(speech_end, 3))   # the end card
with open(os.path.join(HERE, "timing.js"), "w", encoding="utf-8") as f:
    f.write("// Written by voiceover_natural.py: when each caption starts, following the recorded voice.\n")
    f.write("window.TIMING = " + json.dumps({"caps": cap_times, "endCard": END_CARD}) + ";\n")
print("phrases", len(PHRASES), "| speech ends %.2fs | total %.2fs" % (speech_end, total))
