import unittest
from models import BasicZombie, Shooter

class TestGameLogic(unittest.TestCase):
    def test_zombie_damage(self):
        zombie = BasicZombie()
        zombie.take_damage(50)
        self.assertEqual(zombie.hp, 150)

    def test_shooter_attack(self):
        shooter = Shooter()
        zombie = BasicZombie()
        shooter.attack(zombie)
        self.assertEqual(zombie.hp, 180)

if __name__ == '__main__':
    unittest.main()