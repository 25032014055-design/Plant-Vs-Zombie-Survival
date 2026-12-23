import math
import os
import random
import struct
import wave


def _save_wav(filepath, samples, sample_rate=44100):
    with wave.open(filepath, "w") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for sample in samples:
            clamped = max(-1.0, min(1.0, sample))
            wav_file.writeframes(struct.pack("<h", int(clamped * 32767.0)))


def generate_all_sounds():
    """Membuat semua file suara .wav di folder models/utils/sounds/."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sound_dir = os.path.join(base_dir, "sounds")
    os.makedirs(sound_dir, exist_ok=True)

    paths = {
        "shoot": os.path.join(sound_dir, "plant_shoot.wav"),
        "hit": os.path.join(sound_dir, "zombie_hit.wav"),
        "bite": os.path.join(sound_dir, "zombie_bite.wav"),
        "game_over": os.path.join(sound_dir, "game_over.wav"),
    }

    sample_rate = 44100

    # 1. Suara Tanaman Menembak (Pop/Pew)
    if not os.path.exists(paths["shoot"]):
        duration = 0.13
        samples = []
        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            freq = 780 - (520 * (t / duration))
            env = (1.0 - (t / duration)) ** 1.3
            samples.append(math.sin(2 * math.pi * freq * t) * env * 0.9)
        _save_wav(paths["shoot"], samples, sample_rate)

    # 2. Suara Peluru Mengenai Zombie (Plop/Splat)
    if not os.path.exists(paths["hit"]):
        duration = 0.11
        samples = []
        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            freq = 280 + (180 * math.sin(2 * math.pi * 25 * t))
            env = (1.0 - (t / duration)) ** 1.6
            noise = random.uniform(-0.3, 0.3)
            val = (math.sin(2 * math.pi * freq * t) * 0.7 + noise) * env * 0.9
            samples.append(val)
        _save_wav(paths["hit"], samples, sample_rate)

    # 3. Suara Zombie Menggigit Tanaman (Nyam)
    if not os.path.exists(paths["bite"]):
        duration = 0.20
        samples = []
        for i in range(int(sample_rate * duration)):
            t = i / sample_rate
            env = abs(math.sin(2 * math.pi * 8 * t)) * (1.0 - (t / duration))
            noise = random.uniform(-1.0, 1.0)
            low = math.sin(2 * math.pi * 115 * t)
            samples.append((noise * 0.55 + low * 0.45) * env * 0.9)
        _save_wav(paths["bite"], samples, sample_rate)

    # 4. Suara Game Over Kalah
    if not os.path.exists(paths["game_over"]):
        notes = [(392.0, 0.22), (370.0, 0.22), (349.2, 0.22), (329.6, 0.6)]
        samples = []
        for idx, (freq, dur) in enumerate(notes):
            for i in range(int(sample_rate * dur)):
                t = i / sample_rate
                f = freq - (40 * (t / dur)) if idx == 3 else freq
                env = (1.0 - (t / dur)) ** 0.8
                samples.append(math.sin(2 * math.pi * f * t) * env * 0.9)
        _save_wav(paths["game_over"], samples, sample_rate)

    return paths