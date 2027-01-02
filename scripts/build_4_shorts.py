#!/usr/bin/env python3
import json, os, subprocess, wave
import numpy as np
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel

KOKORO_DIR = os.path.expanduser("~/.faceless-shorts/kokoro")
OUT_DIR = "/home/antigravity/DixitB/doc-video-assets/daily_shorts/2027-01-02"
os.makedirs(OUT_DIR, exist_ok=True)

SHORTS = [
    {
        "slug": "01_human_bridge",
        "sceneId": "bridge",
        "theme": "neon_alley",
        "accent": "#fbbf24",
        "seed": 101,
        "voice": "am_adam",
        "title": "They All Walked Over Him… Until He Stood Up",
        "ig_caption": "Being nice without boundaries just makes you a bridge for people who never look back. Are you being kind—or easy to use? Comment 1 or 2. 👇\n\n#stickmananimation #psychology #boundaries #mindset #selfrespect",
        "tags": ["stickman animation", "psychology shorts", "boundaries", "self respect", "human behavior", "mindset", "shorts"],
        "starter_comment": "Be honest: are you being kind, or just easy to use? Comment 1 (Kind) or 2 (Working on boundaries) 👇",
        "script": (
            "Every time you say yes when you mean no, you lay down as someone else's bridge. "
            "At first, they thank you. Then they walk faster. Soon they expect you to stay flat in the rain, "
            "just so their shoes stay clean. They call it loyalty, until the day you finally stand up. "
            "The second you protect your peace, the people who used you call you selfish. "
            "So tell me—are you being kind, or just easy to use? Comment one or two."
        ),
    },
    {
        "slug": "02_dropped_the_brick",
        "sceneId": "bricks",
        "theme": "golden_stairs",
        "accent": "#fbbf24",
        "seed": 202,
        "voice": "am_michael",
        "title": "Everyone Dropped It. He Didn't.",
        "ig_caption": "Most people quit the exact habit that was building their future. Would you carry the weight—or drop it? Tell me below. 👇\n\n#discipline #consistency #stickmananimation #mindset #motivation",
        "tags": ["consistency", "discipline", "stickman animation", "psychology", "mindset", "habits", "shorts"],
        "starter_comment": "Day 12 is where 90% drop the brick. What's the one habit you refuse to quit? 👇",
        "script": (
            "Four people started climbing the same mountain, each carrying one heavy brick. "
            "On day three, the first person laughed and dropped theirs to move faster. "
            "By day twelve, two more quit because their arms hurt and nobody was clapping. "
            "Only one kept carrying the weight, step after quiet step, in the dark. "
            "When they reached the edge, the three who quit were trapped—while the one who held on used his bricks to cross. "
            "What is the one brick you refuse to drop? Tell me below."
        ),
    },
    {
        "slug": "03_cage_inside",
        "sceneId": "cage",
        "theme": "mirror_cage",
        "accent": "#e879f9",
        "seed": 303,
        "voice": "am_adam",
        "title": "The Cage Only Locks From the Inside",
        "ig_caption": "Overthinking makes a prison out of an open room. What's the invisible cage you're still sitting inside? 👇\n\n#overthinking #psychology #mentalhealth #stickmananimation #mindset",
        "tags": ["overthinking", "psychology", "mindset", "self sabotage", "stickman animation", "mental clarity", "shorts"],
        "starter_comment": "What's one fear that only existed in your head until you walked out? 👇",
        "script": (
            "You are begging people to unlock a door you are holding shut yourself. "
            "For months, you rattle the same bars—waiting for permission, waiting for an apology, waiting to feel ready. "
            "You stare so hard at the lock in front of you that you never look behind you. "
            "The back wall has been open the entire time. "
            "Most cages are not built out of iron—they are built out of excuses you repeat until they feel safe. "
            "What is the invisible cage you are walking out of today?"
        ),
    },
    {
        "slug": "04_who_escapes_pit",
        "sceneId": "pit",
        "theme": "deep_pit",
        "accent": "#22d3ee",
        "seed": 404,
        "voice": "am_michael",
        "title": "Motivation vs Ego vs Obsession vs Discipline — Who Escapes?",
        "ig_caption": "Four mindsets trapped in a 100-foot pit. Only one makes it to the top. Which one is driving your life right now—1, 2, 3, or 4? 👇\n\n#discipline #motivation #ego #obsession #psychology",
        "tags": ["motivation vs discipline", "ego", "obsession", "mindset", "psychology", "stickman animation", "shorts"],
        "starter_comment": "Which one is driving your life right now: 1 (Motivation), 2 (Ego), 3 (Obsession), or 4 (Discipline)? 👇",
        "script": (
            "Four mindsets fell into a hundred-foot pit. "
            "Motivation sprinted up the wall on pure hype—and burned out halfway. "
            "Ego wasted its energy fighting the others, slipped, and blamed the dark. "
            "Obsession climbed blind without looking, and slammed straight into a dead end. "
            "Discipline never rushed. One grip, one breath, one inch at a time—until it stepped into the light. "
            "Which one is driving your life right now—one, two, three, or four?"
        ),
    },
]

def write_wav(path, audio, sr):
    pcm = np.clip(audio, -1.0, 1.0)
    pcm16 = (pcm * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())

def main():
    kokoro = Kokoro(
        os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"),
        os.path.join(KOKORO_DIR, "voices-v1.0.bin"),
    )
    whisper = WhisperModel("small.en", device="cpu", compute_type="int8")

    # Generate earshot rain ambience & whoosh once
    rain_wav = os.path.join(OUT_DIR, "rain_bed.wav")
    whoosh_wav = os.path.join(OUT_DIR, "whoosh.wav")
    earshot = os.path.expanduser("~/.local/bin/earshot")
    subprocess.run([earshot, "make", "light rain ambience", "-o", rain_wav], check=True)
    subprocess.run([earshot, "make", "cinematic whoosh", "-o", whoosh_wav], check=True)

    manifest = []
    for item in SHORTS:
        slug = item["slug"]
        vo_wav = os.path.join(OUT_DIR, f"{slug}_vo.wav")
        mix_wav = os.path.join(OUT_DIR, f"{slug}_mix.wav")
        spec_json = os.path.join(OUT_DIR, f"{slug}_spec.json")
        out_mp4 = os.path.join(OUT_DIR, f"{slug}.mp4")
        sheet_jpg = os.path.join(OUT_DIR, f"{slug}_sheet.jpg")

        audio, sr = kokoro.create(item["script"], voice=item["voice"], speed=1.05, lang="en-us")
        # Pad 0.35s lead + 0.6s outro
        pad_lead = np.zeros(int(0.35 * sr), dtype=np.float32)
        pad_tail = np.zeros(int(0.65 * sr), dtype=np.float32)
        full_vo = np.concatenate([pad_lead, audio, pad_tail])
        write_wav(vo_wav, full_vo, sr)
        dur = len(full_vo) / sr

        # Mix voiceover + subtle rain ambience normalized to -14 LUFS
        subprocess.run([
            "ffmpeg", "-y",
            "-i", vo_wav,
            "-stream_loop", "-1", "-i", rain_wav,
            "-filter_complex",
            f"[0:a]aresample=48000,highpass=f=80,acompressor=threshold=-18dB:ratio=3[v];"
            f"[1:a]aresample=48000,volume=0.07,atrim=0:{dur:.3f}[bg];"
            f"[v][bg]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.5:LRA=7[out]",
            "-map", "[out]", "-ar", "48000", "-ac", "1", mix_wav
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        # Transcribe word timings (pass 16kHz float32 numpy array to bypass PyAV open)
        n_16k = int(len(full_vo) * 16000 / sr)
        audio_16k = np.interp(
            np.linspace(0, len(full_vo) - 1, n_16k),
            np.arange(len(full_vo)),
            full_vo,
        ).astype(np.float32)
        segs, _ = whisper.transcribe(audio_16k, word_timestamps=True)
        words = []
        for s in segs:
            if s.words:
                for w in s.words:
                    tok = w.word.strip()
                    if tok:
                        words.append({"word": tok, "start": round(w.start, 3), "end": round(w.end, 3)})

        spec = {
            "sceneId": item["sceneId"],
            "theme": item["theme"],
            "accent": item["accent"],
            "seed": item["seed"],
            "duration": round(dur, 3),
            "audioPath": mix_wav,
            "words": words,
        }
        with open(spec_json, "w") as f:
            json.dump(spec, f, indent=2)

        subprocess.run([
            "node", "/home/antigravity/DixitB/doc-video-assets/scripts/render_cinematic_short.mjs",
            spec_json, out_mp4
        ], check=True)

        # Contact sheet for visual QA
        subprocess.run([
            "ffmpeg", "-y", "-i", out_mp4,
            "-vf", "fps=0.35,scale=270:-1,tile=4x3",
            "-frames:v", "1", sheet_jpg
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        manifest.append({
            "slug": slug,
            "title": item["title"],
            "description": item["ig_caption"].split("\n\n")[0] + "\n\n#shorts",
            "ig_caption": item["ig_caption"],
            "tags": item["tags"],
            "starter_comment": item["starter_comment"],
            "mp4": out_mp4,
            "sheet": sheet_jpg,
            "duration": round(dur, 2),
        })
        print(f"DONE {slug}: {dur:.2f}s -> {out_mp4}")

    with open(os.path.join(OUT_DIR, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)

if __name__ == "__main__":
    main()
