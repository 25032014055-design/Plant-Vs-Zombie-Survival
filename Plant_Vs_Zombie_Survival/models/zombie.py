from abc import abstractmethod
from .entity import Entity

class Zombie(Entity):
    def __init__(self, name: str, hp: int, damage: int, speed: float):
        super().__init__(name, hp, damage)
        self.speed = speed

    def attack(self, target: Entity):
        if target and target.is_alive:
            target.take_damage(self.damage)

    @abstractmethod
    def special_ability(self):
        pass

class BasicZombie(Zombie):
    def __init__(self):
        super().__init__(name="Basic Zombie", hp=200, damage=1, speed=0.5)

    def special_ability(self):
        pass

class ConeheadZombie(Zombie):
    def __init__(self):
        super().__init__(name="Conehead Zombie", hp=560, damage=1, speed=0.5)

    def special_ability(self):
        pass

class BucketheadZombie(Zombie):
    def __init__(self):
        super().__init__(name="Buckethead Zombie", hp=1300, damage=1, speed=0.4)

    def special_ability(self):
        pass

class Entity:
    def __init__(self, nama, hp, damage):
        if hp <= 0:
            raise ValueError("HP awal entitas harus lebih besar dari 0!")
        self.nama = nama
        self.hp = hp
        self.damage = damage
        
