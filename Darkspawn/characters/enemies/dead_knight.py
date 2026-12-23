"""Dead Knight enemy used by Level 2."""

import random
from characters.enemies.enemy_base import EnemyBase


class DeadKnight(EnemyBase):
    display_name = "Dead Knight"
    ASSET_PATH = "assets/images/Enemies/Dead_knight/"
    IDLE_FILENAME = "Deadknight_idle.png"
    ATTACK_FILENAME = "Deadknight_attack.png"
    SPECIAL_FILENAME = "Deadknight_special.png"

    def __init__(self, position):
        self.max_hp = 80
        self.hp = self.max_hp
        self.attack_damage = 12
        self.special_attack_damage = 24
        self.focus_cap = 100
        self.special_focus_required = 75
        self.defend_chance = 0.20
        super().__init__(position)

    def choose_action(self, focus):
        if focus >= self.special_focus_required:
            return "special"
        return "defend" if random.random() < self.defend_chance else "attack"

