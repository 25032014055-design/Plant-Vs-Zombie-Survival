class GameService:
    def __init__(self):
        self.reset_game()

    def reset_game(self):
        """Mengatur ulang semua data permainan ke kondisi awal."""
        self.is_game_over = False
        self.plants = []
        self.zombies = []
        self.projectiles = []
        self.sun_points = 50  # Sesuaikan dengan matahari awal di game Anda
        # Jika memakai WaveManager dari langkah sebelumnya:
        # self.wave_manager = WaveManager(base_spawn_interval=5.0)

    def update(self):
        # Hentikan semua pergerakan jika sudah Game Over
        if self.is_game_over:
            return

        # ... logika update tanaman, peluru, dan zombie Anda ...

        # Cek kondisi kalah: jika ada zombie melewati batas kiri layar (misal x <= 0)
        for zombie in self.zombies:
            if zombie.x <= 0:  # Sesuaikan dengan koordinat rumah/batas kiri di game Anda
                self.is_game_over = True
                break
            
    def remove_plant(self, row: int, col: int) -> bool:
        """
        Mencabut tanaman pada posisi (row, col) tertentu.
        Mengembalikan True jika tanaman berhasil dicabut, False jika kotak kosong.
        """
        # OPSI A: Jika tanaman disimpan dalam list (misal self.plants)
        if hasattr(self, 'plants') and isinstance(self.plants, list):
            for plant in self.plants:
                # Mendukung atribut row/col maupun grid_x/grid_y
                p_row = getattr(plant, 'row', getattr(plant, 'grid_y', None))
                p_col = getattr(plant, 'col', getattr(plant, 'grid_x', None))
                
                if p_row == row and p_col == col:
                    self.plants.remove(plant)
                    # Mengembalikan 50% biaya sun (opsional, hapus 2 baris di bawah jika tidak mau refund)
                    cost = getattr(plant, 'cost', 0)
                    if hasattr(self, 'sun'):
                        self.sun += int(cost * 0.5)
                    return True

        # OPSI B: Jika tanaman disimpan dalam grid 2D (misal self.grid[row][col])
        if hasattr(self, 'grid') and isinstance(self.grid, list):
            if 0 <= row < len(self.grid) and 0 <= col < len(self.grid[0]):
                plant = self.grid[row][col]
                if plant is not None:
                    cost = getattr(plant, 'cost', 0)
                    if hasattr(self, 'sun'):
                        self.sun += int(cost * 0.5)
                    self.grid[row][col] = None
                    return True

        return False