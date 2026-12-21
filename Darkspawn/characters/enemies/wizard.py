
import pygame
import random


class Wizard:
    display_name = "Wizard"


    def __init__(self, position):

        # Position is controlled by the level
        self.position = pygame.Vector2(position)

        # --------------------------------------------------
        # HEALTH
        # --------------------------------------------------

        self.max_hp = 50
        self.hp = self.max_hp


        # --------------------------------------------------
        # IDLE ANIMATION
        # --------------------------------------------------

        self.idle_frames = []

        self.current_frame = 0
        self.animation_timer = 0
        self.frame_duration = 125

        self.wizard_height = 500
        self.attack_duration_ms = 700
        self.attack_anchor_x_ratio = 0.78
        self.focus_cap = 100
        self.special_focus_required = 75
        self.attack_damage = 10
        self.defend_chance = 0.30
        self.special_heal_amount = 15

        self.is_attacking = False
        self.attack_timer = 0

        self.load_idle_animation()
        self.load_attack_animation()

    # --------------------------------------------------
    # LOAD IDLE ANIMATION
    # --------------------------------------------------

    def load_idle_animation(self):

        wizard_path = "assets/images/Enemies/Wizard/"

        for i in range(1, 7):

            image = pygame.image.load(wizard_path + f"Wizard{i}.png").convert_alpha()

            # Preserve aspect ratio
            original_width, original_height = image.get_size()

            wizard_width = int(
                original_width
                * self.wizard_height
                / original_height
            )

            image = pygame.transform.scale(
                image,
                (
                    wizard_width,
                    self.wizard_height
                )
            )

            self.idle_frames.append(image)

    # --------------------------------------------------
    # UPDATE
    # --------------------------------------------------

    def load_attack_animation(self):

        image = pygame.image.load(
            "assets/images/Enemies/Wizard/Wizard_attack.png"
        ).convert_alpha()

        original_width, original_height = image.get_size()
        attack_width = int(
            original_width * self.wizard_height / original_height
        )
        self.attack_image = pygame.transform.scale(
            image,
            (attack_width, self.wizard_height)
        )

    def start_attack(self):
        if self.is_attacking or not self.is_alive():
            return False

        self.is_attacking = True
        self.attack_timer = 0
        return True

    def choose_action(self, focus):
        if focus >= self.special_focus_required and self.hp < self.max_hp:
            return "heal"
        if random.random() < self.defend_chance:
            return "defend"
        return "attack"

    def use_special(self):
        healed = min(self.special_heal_amount, self.max_hp - self.hp)
        self.hp += healed
        return healed

    def update(self, dt):

        if self.is_attacking:
            self.attack_timer += dt
            if self.attack_timer >= self.attack_duration_ms:
                self.is_attacking = False
                self.attack_timer = 0
            return

        self.animation_timer += dt

        while self.animation_timer >= self.frame_duration:

            self.animation_timer -= self.frame_duration

            self.current_frame += 1

            if self.current_frame >= len(self.idle_frames):

                self.current_frame = 0

    # --------------------------------------------------
    # DRAW
    # --------------------------------------------------

    def draw(self, screen, alpha=255):

        if self.is_attacking:
            image = self.attack_image
            rect = image.get_rect()
            rect.left = round(
                self.position.x - image.get_width() * self.attack_anchor_x_ratio
            )
            rect.bottom = round(self.position.y)
        else:
            image = self.idle_frames[self.current_frame]
            rect = image.get_rect(
                midbottom=self.position
            )

        if alpha < 255:
            image = image.copy()
            image.set_alpha(alpha)
        screen.blit(image, rect)

    # --------------------------------------------------
    # TAKE DAMAGE
    # --------------------------------------------------
    
    def take_damage(self, amount):

        self.hp -= amount

        # Prevent HP from going below zero
        self.hp = max(0, self.hp)


    def is_alive(self):

        return self.hp > 0
