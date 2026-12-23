import pygame
import sys
import random
import time
import numpy as np
from models import Plant, Shooter, Wall, SunFlower, Zombie, BasicZombie, ConeheadZombie, BucketheadZombie
from utils import create_sound

# Di bagian atas file (import)
from models.utils.sound import SoundManager

SCREEN_WIDTH = 950
SCREEN_HEIGHT = 650
FPS = 60
ROWS, COLS = 5, 9
GRID_X_OFFSET, GRID_Y_OFFSET = 180, 100
CELL_WIDTH, CELL_HEIGHT = 75, 90

COLOR_BG = (50, 168, 82)
COLOR_GRID = (40, 138, 68)
COLOR_PANEL = (40, 40, 40)
COLOR_WHITE = (255, 255, 255)
COLOR_YELLOW = (255, 220, 30)
COLOR_RED = (220, 50, 50)
COLOR_ORANGE = (255, 140, 0)
COLOR_PLANT_PEA = (30, 215, 96)
COLOR_PLANT_WALL = (160, 110, 40)
COLOR_PLANT_SUN = (245, 215, 66)
COLOR_ZOMBIE_BASIC = (145, 75, 185)
COLOR_ZOMBIE_CONE = (230, 120, 20)
COLOR_ZOMBIE_BUCKET = (120, 130, 140)
COLOR_BULLET = (200, 255, 50)
COLOR_SUN = (255, 230, 50)

class SunManager:
    def __init__(self, initial_sun: int = 200):
        self.sun_balance = initial_sun
    def add_sun(self, amount: int): 
        self.sun_balance += amount
    def spend_sun(self, amount: int) -> bool:
        if self.sun_balance >= amount:
            self.sun_balance -= amount
            return True
        return False

class PlantCooldownTracker:
    def __init__(self): 
        self.last_planted_time = {}
    def is_ready(self, plant_class) -> bool:
        if plant_class not in self.last_planted_time: 
            return True
        return (time.time() - self.last_planted_time[plant_class]) >= plant_class().cooldown
    def record_plant(self, plant_class):
        self.last_planted_time[plant_class] = time.time()

class SunItem:
    def __init__(self, x, y):
        self.x, self.y, self.radius, self.lifetime = x, y, 20, 360
    def update(self): 
        self.lifetime -= 1
    def draw(self, surface):
        pygame.draw.circle(surface, COLOR_SUN, (int(self.x), int(self.y)), self.radius)

class Bullet:
    def __init__(self, x, y, row, damage):
        self.x, self.y, self.row, self.damage, self.speed, self.radius = x, y, row, damage, 7, 6
    def update(self): 
        self.x += self.speed
    def draw(self, surface):
        pygame.draw.circle(surface, COLOR_BULLET, (int(self.x), int(self.y)), self.radius)

class VisualPlantNode:
    def __init__(self, plant_data: Plant, grid_x: int, grid_y: int):
        self.data, self.grid_x, self.grid_y = plant_data, grid_x, grid_y
        self.x = GRID_X_OFFSET + grid_x * CELL_WIDTH + CELL_WIDTH // 2
        self.y = GRID_Y_OFFSET + grid_y * CELL_HEIGHT + CELL_HEIGHT // 2
        self.shoot_timer, self.sun_timer = 0, 0

    def update(self, bullets, suns, sound_shoot, sound_sun):
        if isinstance(self.data, Shooter):
            self.shoot_timer += 1
            if self.shoot_timer >= 90:
                bullets.append(Bullet(self.x + 15, self.y - 5, self.grid_y, self.data.damage))
                sound_shoot.play()
                self.shoot_timer = 0
        elif isinstance(self.data, SunFlower):
            self.sun_timer += 1
            if self.sun_timer >= 300:
                suns.append(SunItem(self.x + random.randint(-15, 15), self.y + random.randint(-15, 15)))
                sound_sun.play()
                self.sun_timer = 0

    def draw(self, surface):
        color = COLOR_PLANT_PEA if isinstance(self.data, Shooter) else (COLOR_PLANT_WALL if isinstance(self.data, Wall) else COLOR_PLANT_SUN)
        pygame.draw.circle(surface, color, (self.x, self.y), 28)

class VisualZombieNode:
    def __init__(self, zombie_data: Zombie, row: int):
        self.data, self.row = zombie_data, row
        self.x = SCREEN_WIDTH + 20
        self.y = GRID_Y_OFFSET + row * CELL_HEIGHT + CELL_HEIGHT // 2
        self.width, self.height, self.is_eating = 40, 65, False
    def update(self):
        if not self.is_eating: 
            self.x -= self.data.speed
    def draw(self, surface):
        color = COLOR_ZOMBIE_BUCKET if isinstance(self.data, BucketheadZombie) else (COLOR_ZOMBIE_CONE if isinstance(self.data, ConeheadZombie) else COLOR_ZOMBIE_BASIC)
        pygame.draw.rect(surface, color, pygame.Rect(int(self.x - 20), int(self.y - 32), self.width, self.height), border_radius=8)

class PvZApplication:
    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=2)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Plants vs. Zombies - PBO Final Project")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 14, bold=True)
        self.big_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 48, bold=True)

        self.sfx_shoot = create_sound(freq=600, duration=0.08, wave_type='square')
        self.sfx_eat = create_sound(freq=180, duration=0.1, wave_type='noise')
        self.sfx_sun = create_sound(freq=900, duration=0.15, wave_type='sine')
        self.sfx_hit = create_sound(freq=300, duration=0.05, wave_type='square')
        self.sfx_gameover = create_sound(freq=120, duration=0.6, wave_type='sawtooth')

        self.sun_manager = SunManager(initial_sun=200)
        self.cooldown_tracker = PlantCooldownTracker()
        self.reset_game()

    def reset_game(self):
        self.grid = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.zombies, self.bullets, self.suns = [], [], []
        self.sun_manager.sun_balance = 200
        self.score = 0
        self.selected_plant_class = Shooter
        self.game_time_frames = 0
        self.zombie_spawn_timer = 0
        self.sun_spawn_timer = 0
        self.is_game_over = False
        self.spawn_interval = 200
        self.phase_name = "Normal Mode"

    def handle_click(self, pos):
        if self.is_game_over: return
        mx, my = pos
        if 15 <= my <= 65:
            if 150 <= mx <= 240: self.selected_plant_class = Shooter
            elif 250 <= mx <= 340: self.selected_plant_class = SunFlower
            elif 350 <= mx <= 440: self.selected_plant_class = Wall
            return

        for sun in self.suns[:]:
            if np.hypot(mx - sun.x, my - sun.y) <= sun.radius:
                self.sun_manager.add_sun(25)
                self.sfx_sun.play()
                self.suns.remove(sun)
                return

        if GRID_X_OFFSET <= mx < GRID_X_OFFSET + COLS * CELL_WIDTH and GRID_Y_OFFSET <= my < GRID_Y_OFFSET + ROWS * CELL_HEIGHT:
            gx, gy = int((mx - GRID_X_OFFSET) // CELL_WIDTH), int((my - GRID_Y_OFFSET) // CELL_HEIGHT)
            if self.grid[gy][gx] is None and self.cooldown_tracker.is_ready(self.selected_plant_class):
                temp = self.selected_plant_class()
                if self.sun_manager.spend_sun(temp.cost):
                    self.grid[gy][gx] = VisualPlantNode(temp, gx, gy)
                    self.cooldown_tracker.record_plant(self.selected_plant_class)

    def update(self):
        if self.is_game_over: return
        self.game_time_frames += 1
        sec = self.game_time_frames // FPS
        self.spawn_interval = 45 if sec >= 900 else (80 if sec >= 600 else (120 if sec >= 300 else 200))

        self.zombie_spawn_timer += 1
        if self.zombie_spawn_timer >= self.spawn_interval:
            self.zombies.append(VisualZombieNode(BasicZombie(), random.randint(0, ROWS - 1)))
            self.zombie_spawn_timer = 0

        for r in range(ROWS):
            for c in range(COLS):
                if self.grid[r][c]: self.grid[r][c].update(self.bullets, self.suns, self.sfx_shoot, self.sfx_sun)

        for b in self.bullets: b.update()

        for z in self.zombies[:]:
            z.is_eating = False
            z.update()
            if z.x <= GRID_X_OFFSET - 10:
                self.is_game_over = True
                self.sfx_gameover.play()
                break
            z_col = int((z.x - GRID_X_OFFSET) // CELL_WIDTH)
            if 0 <= z_col < COLS:
                p = self.grid[z.row][z_col]
                if p and abs(z.x - p.x) < 25:
                    z.is_eating = True
                    z.data.attack(p.data)
                    if not p.data.is_alive: self.grid[z.row][z_col] = None

        for b in self.bullets[:]:
            for z in self.zombies[:]:
                if b.row == z.row and abs(b.x - z.x) < 20:
                    z.data.take_damage(b.damage)
                    if b in self.bullets: self.bullets.remove(b)
                    if not z.data.is_alive:
                        if z in self.zombies: self.zombies.remove(z)
                        self.score += 10
                    break

    def draw(self):
        self.screen.fill(COLOR_BG)
        for r in range(ROWS):
            for c in range(COLS):
                pygame.draw.rect(self.screen, COLOR_GRID, (GRID_X_OFFSET + c * CELL_WIDTH, GRID_Y_OFFSET + r * CELL_HEIGHT, CELL_WIDTH, CELL_HEIGHT), 1)
        pygame.draw.line(self.screen, COLOR_RED, (GRID_X_OFFSET, GRID_Y_OFFSET), (GRID_X_OFFSET, GRID_Y_OFFSET + ROWS * CELL_HEIGHT), 4)

        for r in range(ROWS):
            for c in range(COLS):
                if self.grid[r][c]: self.grid[r][c].draw(self.screen)
        for b in self.bullets: b.draw(self.screen)
        for z in self.zombies: z.draw(self.screen)
        for s in self.suns: s.draw(self.screen)

        pygame.draw.rect(self.screen, COLOR_PANEL, (0, 0, SCREEN_WIDTH, 80))
        txt = self.big_font.render(f"Sun: {self.sun_manager.sun_balance} | Score: {self.score}", True, COLOR_YELLOW)
        self.screen.blit(txt, (20, 25))

        pygame.display.flip()

    def run(self):
        while True:
            self.clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT: 
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN: 
                    self.handle_click(event.pos)
            self.update()
            self.draw()
    
class GameService:
    def __init__(self):
        # Sesuaikan nama atribut ini dengan milik Anda
        self.sun = 100
        self.daftar_harga = {"Peashooter": 100, "Sunflower": 50}
        self.grid = [[None for _ in range(9)] for _ in range(5)]

    def tanam_plant(self, nama_plant, baris, kolom):
        try:
            harga = self.daftar_harga[nama_plant]
            if self.sun < harga:
                raise ValueError("Jumlah Sun tidak mencukupi!")

            self.grid[baris][kolom] = nama_plant
            self.sun -= harga
            print(f"Berhasil menanam {nama_plant} di ({baris}, {kolom})")

        except KeyError:
            print(f"Plant '{nama_plant}' tidak terdaftar!")
        except IndexError:
            print("Posisi koordinat tanam di luar batas halaman!")
        except ValueError as e:
            print(f"Gagal menanam: {e}")

