"""Shared sprite animation and attack movement for enemy characters."""

import pygame


class EnemyBase:
    ASSET_PATH = ""
    IDLE_FILENAME = ""
    ATTACK_FILENAME = ""
    SPECIAL_FILENAME = None
    SPRITE_HEIGHT = 500
    FRAME_DURATION = 125
    SNAP_DISTANCE = 600
    VANISH_DURATION_MS = 250
    STRIKE_DURATION_MS = 400
    RECOVERY_DURATION_MS = 250

    def __init__(self, position):
        self.position = pygame.Vector2(position)
        self.knight_height = self.SPRITE_HEIGHT
        self.wizard_height = self.SPRITE_HEIGHT  # health-bar layout contract
        self.frame_duration = self.FRAME_DURATION
        self.animation_timer = 0
        self.current_frame = 0
        self.vanish_duration_ms = self.VANISH_DURATION_MS
        self.strike_duration_ms = self.STRIKE_DURATION_MS
        self.recovery_duration_ms = self.RECOVERY_DURATION_MS
        self.snap_distance = self.SNAP_DISTANCE
        self.attack_phase = None
        self.original_position = self.position.copy()
        self.attack_position = self.position.copy()
        self.is_attacking = False
        self.is_special_attack = False
        self.attack_timer = 0
        self.idle_frames = self._load_idle_strip()
        self.attack_image = self._load_frame(self.ATTACK_FILENAME)
        self.special_image = (
            self._load_frame(self.SPECIAL_FILENAME)
            if self.SPECIAL_FILENAME else self.attack_image
        )

    @property
    def asset_path(self):
        return self.ASSET_PATH

    def _load_idle_strip(self):
        sheet = pygame.image.load(self.asset_path + self.IDLE_FILENAME).convert_alpha()
        frame_width = sheet.get_width() // 6
        frames = []
        for index in range(6):
            frame = sheet.subsurface((index * frame_width, 0, frame_width, sheet.get_height())).copy()
            width = round(frame.get_width() * self.SPRITE_HEIGHT / frame.get_height())
            frames.append(pygame.transform.scale(frame, (width, self.SPRITE_HEIGHT)))
        return frames

    def _load_frame(self, filename):
        image = pygame.image.load(self.asset_path + filename).convert_alpha()
        width = round(image.get_width() * self.SPRITE_HEIGHT / image.get_height())
        return pygame.transform.scale(image, (width, self.SPRITE_HEIGHT))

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
                self.position.x + direction * self.snap_distance, self.position.y
            )
        return True

    def update(self, dt):
        if self.is_attacking:
            self.attack_timer += dt
            if self.attack_phase == "vanishing" and self.attack_timer >= self.vanish_duration_ms:
                self.position = self.attack_position.copy()
                self.attack_phase, self.attack_timer = "strike", 0
            elif self.attack_phase == "strike" and self.attack_timer >= self.strike_duration_ms:
                self.position = self.original_position.copy()
                self.attack_phase, self.attack_timer = "recovery", 0
            elif self.attack_phase == "recovery" and self.attack_timer >= self.recovery_duration_ms:
                self.is_attacking, self.attack_phase, self.attack_timer = False, None, 0
            return
        self.animation_timer += dt
        while self.animation_timer >= self.frame_duration:
            self.animation_timer -= self.frame_duration
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames)

    def draw(self, screen):
        if self.is_attacking and self.attack_phase == "vanishing":
            return
        if self.is_attacking and self.attack_phase == "strike":
            image = self.special_image if self.is_special_attack else self.attack_image
        else:
            image = self.idle_frames[self.current_frame]
        rect = image.get_rect(midbottom=self.position)
        if self.is_attacking and self.attack_phase == "strike" and not self.is_special_attack:
            rect.y += 35
        screen.blit(image, rect)

    def take_damage(self, amount):
        self.hp = max(0, self.hp - amount)

    def is_alive(self):
        return self.hp > 0
