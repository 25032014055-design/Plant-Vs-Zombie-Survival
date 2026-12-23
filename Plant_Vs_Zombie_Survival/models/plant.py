from .entity import Entity

class Plant:
    def __init__(self, name, cost, hp, damage=0):
        self.name = name
        self.cost = cost
        self.hp = hp
        self.damage = damage


class SunFlower(Plant):
    def __init__(self):
        super().__init__("SunFlower", cost=50, hp=80, damage=0)

    def special_ability(self):
        return 25


class Shooter(Plant):
    def __init__(self):
        super().__init__("Peashooter", cost=100, hp=100, damage=20)


class Wall(Plant):
    def __init__(self):
        super().__init__("Wall-nut", cost=50, hp=400, damage=0)


class Torchwood(Plant):
    def __init__(self):
        super().__init__("Torchwood", cost=175, hp=150, damage=0)


class Jalapeno(Plant):
    def __init__(self):
        super().__init__("Jalapeno", cost=125, hp=100, damage=500)


class CherryBomb(Plant):
    """Meledakkan area 3x3 petak di sekitarnya secara instan."""
    def __init__(self):
        super().__init__("Cherry Bomb", cost=150, hp=100, damage=600)


class PuffShroom(Plant):
    """Jamur gratis (0 Sun) penembak spora jarak dekat (3 petak)."""
    def __init__(self):
        super().__init__("Puff-shroom", cost=0, hp=70, damage=15)
        self.range_cells = 3


class PotatoMine(Plant):
    """Ranjau bawah tanah: aktif setelah beberapa detik dan meledak saat terinjak zombie."""
    def __init__(self):
        super().__init__("Potato Mine", cost=25, hp=80, damage=600)
        self.arm_ticks = 30  # 3 detik (30 tick x 100ms) sampai siap meledak
        self.is_armed = False