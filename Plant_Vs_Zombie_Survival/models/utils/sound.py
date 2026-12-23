import os
import pygame
from .generate_sound import generate_all_sounds


def create_sound():
    return SoundSystem()


class SoundSystem:
    def __init__(self):
        self.sounds = {}
        self.ready = False
        self.bgm_path = None

        paths = generate_all_sounds()
        self.bgm_path = paths.get("bgm")

        try:
            pygame.mixer.pre_init(44100, -16, 1, 512)
            pygame.init()
            if not pygame.mixer.get_init():
                pygame.mixer.init(44100, -16, 1, 512)
            pygame.mixer.set_num_channels(16)

            for key, path in paths.items():
                if key != "bgm" and os.path.exists(path):
                    snd = pygame.mixer.Sound(path)
                    snd.set_volume(0.95)
                    self.sounds[key] = snd

            self.ready = True
            self.start_bgm()
            print("[SUARA] Sistem audio & musik latar aktif!")
        except Exception as e:
            print(f"[SUARA ERROR] {e}")

    def start_bgm(self):
        """Memutar musik latar secara berulang (loop)."""
        if self.ready and self.bgm_path and os.path.exists(self.bgm_path):
            try:
                pygame.mixer.music.load(self.bgm_path)
                pygame.mixer.music.set_volume(0.45)  # Volume pas agar SFX tetap jelas
                pygame.mixer.music.play(-1)  # -1 = ulang terus tanpa henti
            except Exception as e:
                print(f"[BGM ERROR] {e}")

    def stop_bgm(self):
        """Menghentikan musik latar (misal saat Game Over)."""
        if self.ready:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass

    def play(self, name: str):
        if self.ready and name in self.sounds:
            self.sounds[name].play()