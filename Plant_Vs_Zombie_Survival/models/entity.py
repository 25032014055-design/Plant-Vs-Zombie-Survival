from __future__ import annotations
from abc import ABC, abstractmethod

class Entity(ABC):
    """Base class utama untuk entitas Tanaman dan Zombie."""
    def __init__(self, name: str, hp: int, damage: int):
        if hp <= 0:
            raise ValueError("HP awal entitas harus lebih besar dari 0!")
        self.name = name
        self.hp = hp
        self.max_hp = hp
        self.damage = damage
        self.is_alive = True

    def take_damage(self, amount: int):
        if amount < 0:
            raise ValueError("Damage tidak boleh bernilai negatif!")
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False

    @abstractmethod
    def attack(self, target: Entity):
        pass

    @abstractmethod
    def special_ability(self):
        pass
        
        