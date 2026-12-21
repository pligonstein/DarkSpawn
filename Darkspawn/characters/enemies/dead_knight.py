"""Dead Knight enemy used by Level 2."""

import random
import pygame


class DeadKnight:
    display_name = "Dead Knight"

    def __init__(self, position):
        self.position = pygame.Vector2(position)
        self.max_hp = 80
        self.hp = self.max_hp
        self.attack_damage = 12
        self.special_attack_damage = 24
        self.focus_cap = 100
        self.special_focus_required = 75
        self.defend_chance = 0.20
        self.knight_height = 500
        self.wizard_height = self.knight_height  # shared health-bar layout contract
        self.frame_duration = 125
        self.animation_timer = 0
        self.current_frame = 0
        self.attack_duration_ms = 550
        self.vanish_duration_ms = 250
        self.strike_duration_ms = 400
        self.recovery_duration_ms = 250
        self.snap_distance = 600
        self.attack_phase = None
        self.original_position = self.position.copy()
        self.attack_position = self.position.copy()
        self.is_attacking = False
        self.is_special_attack = False
        self.attack_timer = 0
        self.idle_frames = self._load_idle_strip()
        self.attack_image = self._load_frame("Deadknight_attack.png")
        self.special_image = self._load_frame("Deadknight_special.png")

    @property
    def asset_path(self):
        return "assets/images/Enemies/Dead_knight/"

    def _load_idle_strip(self):
        sheet = pygame.image.load(self.asset_path + "Deadknight_idle.png").convert_alpha()
        frame_width = sheet.get_width() // 6
        frames = []
        for index in range(6):
            frame = sheet.subsurface((index * frame_width, 0, frame_width, sheet.get_height())).copy()
            height = self.knight_height
            width = round(frame.get_width() * height / frame.get_height())
            frames.append(pygame.transform.scale(frame, (width, height)))
        return frames

    def _load_frame(self, filename):
        image = pygame.image.load(self.asset_path + filename).convert_alpha()
        width = round(image.get_width() * self.knight_height / image.get_height())
        return pygame.transform.scale(image, (width, self.knight_height))

    def choose_action(self, focus):
        if focus >= self.special_focus_required:
            return "special"
        return "defend" if random.random() < self.defend_chance else "attack"

    def start_attack(self, is_special=False, target_position=None):
        if self.is_attacking or not self.is_alive():
            return False
        self.is_attacking = True
        self.is_special_attack = is_special
        self.attack_phase = "vanishing"
        self.attack_timer = 0
        self.original_position = self.position.copy()
        if target_position is not None:
            direction = 1 if target_position.x > self.position.x else -1
            self.attack_position = pygame.Vector2(
                self.position.x + direction * self.snap_distance,
                self.position.y,
            )
        return True

    def update(self, dt):
        if self.is_attacking:
            self.attack_timer += dt
            if self.attack_phase == "vanishing" and self.attack_timer >= self.vanish_duration_ms:
                self.position = self.attack_position.copy()
                self.attack_phase = "strike"
                self.attack_timer = 0
            elif self.attack_phase == "strike" and self.attack_timer >= self.strike_duration_ms:
                self.position = self.original_position.copy()
                self.attack_phase = "recovery"
                self.attack_timer = 0
            elif self.attack_phase == "recovery" and self.attack_timer >= self.recovery_duration_ms:
                self.is_attacking = False
                self.attack_phase = None
                self.attack_timer = 0
            return
        self.animation_timer += dt
        while self.animation_timer >= self.frame_duration:
            self.animation_timer -= self.frame_duration
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames)

    def draw(self, screen):
        if self.is_attacking and self.attack_phase == "vanishing":
            return
        image = (self.special_image if self.is_special_attack else self.attack_image) if self.is_attacking and self.attack_phase == "strike" else self.idle_frames[self.current_frame]
        rect = image.get_rect(midbottom=self.position)
        if self.is_attacking and self.attack_phase == "strike" and not self.is_special_attack:
            rect.y += 35
        screen.blit(image, rect)

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def is_alive(self):
        return self.hp > 0
