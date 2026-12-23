"""Drowned Nomad enemy used by Level 3."""

import random

from characters.enemies.dead_knight import DeadKnight


class DrownedNomad(DeadKnight):
    display_name = "Drowned Nomad"
    ASSET_PATH = "assets/images/Enemies/Drowned_nomad/"
    IDLE_FILENAME = "Drownednomad_idle.png"
    ATTACK_FILENAME = "Drownednomad_attack.png"
    SPECIAL_FILENAME = None

    def __init__(self, position):
        super().__init__(position)
        self.max_hp = 80
        self.hp = self.max_hp
        self.attack_damage = 15
        self.special_attack_damage = 0
        self.special_focus_required = 50
        self.special_heal_amount = 25

    def choose_action(self, focus):
        if focus >= self.special_focus_required and self.hp < self.max_hp:
            return "heal"
        return "defend" if random.random() < self.defend_chance else "attack"

    def use_special(self):
        healed = min(self.special_heal_amount, self.max_hp - self.hp)
        self.hp += healed
        return healed
