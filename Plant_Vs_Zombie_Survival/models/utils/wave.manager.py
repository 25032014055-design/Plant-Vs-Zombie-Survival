import time


class WaveManager:
    def __init__(self, base_spawn_interval: float = 5.0):
        """
        base_spawn_interval: jeda kemunculan zombie di awal game (dalam detik).
        Misal 5.0 detik sekali di 3 menit pertama.
        """
        self.start_time = time.time()
        self.base_interval = base_spawn_interval
        self.last_spawn_time = time.time()

    def get_elapsed_seconds(self) -> float:
        """Mengembalikan total detik sejak game dimulai."""
        return time.time() - self.start_time

    def get_formatted_time(self) -> str:
        """Mengembalikan format waktu MM:SS untuk ditampilkan di layar (GUI)."""
        total_sec = int(self.get_elapsed_seconds())
        minutes = total_sec // 60
        seconds = total_sec % 60
        return f"{minutes:02d}:{seconds:02d}"

    def get_current_level_and_interval(self) -> tuple[int, float, str]:
        """
        Menghitung level kesulitan dan jeda spawn berdasarkan kelipatan 3 menit:
        - 0 - 3 menit  (Level 1): Normal (5.0 detik)
        - 3 - 6 menit  (Level 2): Lebih Cepat (3.5 detik)
        - 6 - 9 menit  (Level 3): Cepat (2.2 detik)
        - 9 - 12 menit (Level 4): Sangat Cepat (1.3 detik)
        - > 12 menit   (Level 5+): Gelombang Ekstrem (minimal 0.7 detik)
        """
        elapsed_minutes = self.get_elapsed_seconds() / 60.0
        wave_level = int(elapsed_minutes // 3) + 1

        # Setiap naik 1 level (3 menit), jeda spawn berkurang 30% (dikali 0.7)
        # Batas tercepat dikunci di 0.7 detik agar game tidak crash/terlalu penuh
        current_interval = max(0.7, self.base_interval * (0.7 ** (wave_level - 1)))

        if wave_level == 1:
            status = "Normal"
        elif wave_level == 2:
            status = "Mulai Cepat!"
        elif wave_level == 3:
            status = "Cepat!"
        else:
            status = f"Gelombang Ekstrem (Lv.{wave_level})"

        return wave_level, current_interval, status

    def should_spawn_zombie(self) -> bool:
        """Mengembalikan True jika sudah waktunya memunculkan zombie baru."""
        now = time.time()
        _, interval, _ = self.get_current_level_and_interval()

        if now - self.last_spawn_time >= interval:
            self.last_spawn_time = now
            return True
        return False
    
class WaveManager:
    def __init__(self, base_spawn_interval: float = 5.0):
        self.start_time = time.time()
        self.base_interval = base_spawn_interval
        self.last_spawn_time = time.time()

    def get_elapsed_seconds(self) -> float:
        return time.time() - self.start_time

    def get_formatted_time(self) -> str:
        total_sec = int(self.get_elapsed_seconds())
        minutes = total_sec // 60
        seconds = total_sec % 60
        return f"{minutes:02d}:{seconds:02d}"

    def get_current_level_and_interval(self) -> tuple[int, float, str]:
        elapsed_minutes = self.get_elapsed_seconds() / 60.0
        wave_level = int(elapsed_minutes // 3) + 1
        current_interval = max(0.7, self.base_interval * (0.7 ** (wave_level - 1)))

        if wave_level == 1:
            status = "Normal"
        elif wave_level == 2:
            status = "Mulai Cepat!"
        elif wave_level == 3:
            status = "Cepat!"
        else:
            status = f"Gelombang Ekstrem (Lv.{wave_level})"

        return wave_level, current_interval, status

    def should_spawn_zombie(self) -> bool:
        now = time.time()
        _, interval, _ = self.get_current_level_and_interval()
        if now - self.last_spawn_time >= interval:
            self.last_spawn_time = now
            return True
        return False

    def get_zombie_speed_multiplier(self) -> float:
        """
        Mengatur peningkatan kecepatan gerak zombie secara bertahap:
        - 0 - 5 menit  : Kecepatan normal (1.0x)
        - 5 - 10 menit : Naik perlahan sedikit demi sedikit dari 1.0x hingga 1.5x
        - >= 10 menit  : Naik lebih agresif dari 1.5x ke atas (maksimal 2.5x)
        """
        elapsed_minutes = self.get_elapsed_seconds() / 60.0

        if elapsed_minutes < 5.0:
            return 1.0
        elif elapsed_minutes < 10.0:
            # Meningkat bertahap +0.1x setiap 1 menit (menit ke-5 = 1.0x, menit ke-10 = 1.5x)
            extra = (elapsed_minutes - 5.0) * 0.10
            return round(1.0 + extra, 2)
        else:
            # Setelah 10 menit, naik lebih cepat (+0.2x per menit), dibatasi maksimal 2.5x
            extra_after_10 = (elapsed_minutes - 10.0) * 0.20
            return round(min(2.5, 1.5 + extra_after_10), 2)