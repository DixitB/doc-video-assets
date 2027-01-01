#!/usr/bin/env python3
"""Generate Kokoro-ONNX (am_michael / ewu_project style) VO + dark true-crime underscore
timed to toi_crime/film.py and mux onto unlocked-door-crime-720p.mp4."""
import json, os, re, subprocess
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

MODEL_PATH = "/home/antigravity/ewu_project/scratch/kokoro/kokoro-v1.0.onnx"
VOICES_PATH = "/home/antigravity/ewu_project/scratch/kokoro/voices-v1.0.bin"
VIDEO_IN = "/home/antigravity/toi_crime/unlocked-door-crime-720p.mp4"
VIDEO_OUT = "/home/antigravity/toi_crime/unlocked-door-crime-720p-ewu-audio.mp4"
SCRATCH = "/home/antigravity/toi_crime/ewu_audio_scratch"
os.makedirs(SCRATCH, exist_ok=True)

# Exact slot start/end times aligned with toi_crime/film.py shots (total 51.60s)
SLOTS = [
    ("l1",  0.10,  6.40, "am_michael", "At ten thirty-five PM, Meera dialed nine one one, screaming that three armed robbers broke in."),
    ("m1",  6.55,  9.75, "af_heart",   "Please hurry! They tied my hands and ran downstairs!"),
    ("l2",  9.90, 12.70, "am_michael", "Sirens flooded the quiet street within minutes."),
    ("l3", 12.85, 18.20, "am_michael", "Inside the study, Inspector Vikram spotted forged college notebooks and a hidden phone."),
    ("l4", 18.35, 22.15, "am_michael", "Even stranger, the front door had zero forced entry marks."),
    ("l5", 22.30, 27.95, "am_michael", "At the hospital, her father survived—and told police he saw Meera whispering to the intruder."),
    ("l6", 28.10, 32.25, "am_michael", "Two weeks later, inside Room Two, Vikram laid the key on the table."),
    ("v1", 32.40, 35.75, "bm_george",  "Our cameras saw the door was unlocked. Why did you lie?"),
    ("m2", 35.90, 38.60, "af_heart",   "I was terrified! I swear I did not know them!"),
    ("v2", 38.75, 41.95, "bm_george",  "Your father woke up, Meera. He heard you talking to them."),
    ("l7", 42.10, 45.60, "am_michael", "Her ten-year web of lies shattered in a single second."),
    ("l8", 45.75, 51.40, "am_michael", "One unlocked door, one surviving witness, and one detective who never bought the script."),
]
TOTAL_DUR = 51.60
SR = 24000
HIT_TIMES = [0.05, 9.85, 22.25, 28.05, 42.05, 45.70]

def main():
    kokoro = Kokoro(MODEL_PATH, VOICES_PATH)
    n_total = int(round(TOTAL_DUR * SR))
    vo_buf = np.zeros(n_total, dtype=np.float32)

    for key, t0, t1, voice, text in SLOTS:
        max_dur = t1 - t0
        speed = 1.05
        samples, sr = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
        dur = len(samples) / sr
        if dur > max_dur:
            speed = min(1.32, speed * (dur / max_dur) * 1.03)
            samples, sr = kokoro.create(text, voice=voice, speed=speed, lang="en-us")
            dur = len(samples) / sr
        idx0 = int(round(t0 * SR))
        idx1 = min(n_total, idx0 + len(samples))
        seg = samples[:idx1 - idx0].astype(np.float32)
        vo_buf[idx0:idx1] += seg
        print(f"  {key} [{voice} @ {speed:.2f}x]: {t0:.2f}s -> {t0+len(seg)/SR:.2f}s (slot end {t1:.2f}s)")

    vo_wav = os.path.join(SCRATCH, "vo_raw.wav")
    sf.write(vo_wav, vo_buf, SR)

    # Dark moody C-minor true-crime underscore (matching ewu_project_ep2/scratch/gen_underscore.py)
    t = np.linspace(0, TOTAL_DUR, n_total, endpoint=False, dtype=np.float32)
    drone = (
        0.35 * np.sin(2 * np.pi * 65.41 * t) +
        0.24 * np.sin(2 * np.pi * 98.00 * t) +
        0.18 * np.sin(2 * np.pi * 130.81 * t) +
        0.10 * np.sin(2 * np.pi * 155.56 * t)
    )
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.09 * t)
    pulse = np.exp(-((t % 0.85) * 6.5)) * 0.22 * np.sin(2 * np.pi * 52.0 * t)
    bg = (drone * lfo + pulse) * 0.09

    for ht_start in HIT_TIMES:
        idx0 = int(ht_start * SR)
        hit_len = min(int(1.2 * SR), n_total - idx0)
        if hit_len > 0:
            ht = np.linspace(0, hit_len / SR, hit_len, endpoint=False, dtype=np.float32)
            freq = 75.0 * np.exp(-ht * 2.2) + 32.0
            bg[idx0:idx0 + hit_len] += 0.28 * np.exp(-ht * 3.5) * np.sin(2 * np.pi * freq * ht)

    bg_wav = os.path.join(SCRATCH, "underscore.wav")
    sf.write(bg_wav, bg.astype(np.float32), SR)

    mix_raw = os.path.join(SCRATCH, "mix_raw.wav")
    mix_final = os.path.join(SCRATCH, "mix_final.m4a")
    subprocess.run([
        "ffmpeg", "-y", "-i", vo_wav, "-i", bg_wav,
        "-filter_complex", "[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0[vo];[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=0.38[bg];[vo][bg]amix=inputs=2:duration=first:dropout_transition=2[out]",
        "-map", "[out]", mix_raw
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    p1 = subprocess.run([
        "ffmpeg", "-y", "-i", mix_raw,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
        "-f", "null", "-"
    ], capture_output=True, text=True, check=True)
    m = re.search(r"\{[\s\S]*?\}", p1.stderr)
    stats = json.loads(m.group(0))

    af2 = (
        f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={stats['input_i']}:"
        f"measured_TP={stats['input_tp']}:measured_LRA={stats['input_lra']}:"
        f"measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:linear=true"
    )
    subprocess.run([
        "ffmpeg", "-y", "-i", mix_raw, "-af", af2,
        "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", mix_final
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run([
        "ffmpeg", "-y", "-i", VIDEO_IN, "-i", mix_final,
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "copy", "-shortest", VIDEO_OUT
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Muxed hybrid audio onto 720p video -> {VIDEO_OUT}")

if __name__ == "__main__":
    main()
