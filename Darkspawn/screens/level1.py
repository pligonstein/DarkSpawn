
import pygame

from ui.health_bar import HealthBar
from ui.combat_hud import CombatHUD, ENEMY_GUARD_COLOR, PLAYER_GUARD_COLOR
from characters.player import Player
from characters.enemies.wizard import Wizard
from gameplay.battle_session import BattleSession
from gameplay.player_profile import PlayerProfile


class Level1:

    def __init__(self, screen, player_profile=None):

        self.player_profile = player_profile or PlayerProfile()

        self.screen = screen
        self.WIDTH, self.HEIGHT = screen.get_size()
        self.combat_hud = CombatHUD(self.WIDTH, self.HEIGHT)

        # --------------------------------------------------
        # BACKGROUND
        # --------------------------------------------------

        self.background = pygame.image.load(
            "assets/images/Level1/level1.png"
        ).convert()

        self.background = pygame.transform.scale(
            self.background,
            (self.WIDTH, self.HEIGHT)
        )

        # --------------------------------------------------
        # COMBAT RESULT TEXT IMAGES
        # --------------------------------------------------

        result_path = "assets/images/Level1/"

        self.victory_image = pygame.image.load(
            result_path + "Victory.png"
        ).convert_alpha()

        self.defeat_image = pygame.image.load(
            result_path + "Defeat.png"
        ).convert_alpha()

        # --------------------------------------------------
        # CHARACTERS
        # --------------------------------------------------

        self.player = Player(
            (
                self.WIDTH // 5,
                self.HEIGHT - 300
            )
        )

        self.enemy = Wizard(
            (
                self.WIDTH * 4 // 5.5,
                self.HEIGHT - 300
            )
        )

        # --------------------------------------------------
        player_guard_direction = 1 if self.player.position.x < self.WIDTH / 2 else -1
        enemy_guard_direction = 1 if self.enemy.position.x < self.WIDTH / 2 else -1
        player_frame = self.player.idle_frames[0]
        enemy_frame = self.enemy.idle_frames[0]
        self.player_guard_icon_position = (
            round(self.player.position.x + player_guard_direction * (player_frame.get_width() / 2 + 38)),
            round(self.player.position.y - 315),
        )
        self.enemy_guard_icon_position = (
            round(self.enemy.position.x + enemy_guard_direction * (enemy_frame.get_width() / 2 + 38)),
            round(self.enemy.position.y - 315),
        )
        # HEALTH BARS
        # --------------------------------------------------

        # Player health bar
        self.player_health_bar = HealthBar(
            60,
            50,
            300,
            30
        )

        # Wizard health bar
        self.enemy_health_bar = HealthBar(
            int(self.enemy.position.x - 130),
            int(self.enemy.position.y - self.enemy.wizard_height - 40),
            260,
            30
        )

        # --------------------------------------------------
        # PAUSE MENU
        # --------------------------------------------------

        self.paused = False

        # Dark overlay
        self.pause_overlay = pygame.Surface(
            (self.WIDTH, self.HEIGHT),
            pygame.SRCALPHA
        )

        self.pause_overlay.fill(
            (0, 0, 0, 180)
        )

        # --------------------------------------------------
        # PAUSE BUTTONS
        # --------------------------------------------------

        self.BUTTON_PATH = "assets/images/darkspawn_buttons/"

        self.pause_button_width = 350
        self.pause_button_height = 90

        # Resume normal
        self.resume_normal = pygame.transform.scale(
            pygame.image.load(
                self.BUTTON_PATH + "resume_normal.png"
            ).convert_alpha(),
            (
                self.pause_button_width,
                self.pause_button_height
            )
        )

        # Resume selected
        self.resume_selected = pygame.transform.scale(
            pygame.image.load(
                self.BUTTON_PATH + "resume_selected.png"
            ).convert_alpha(),
            (
                self.pause_button_width,
                self.pause_button_height
            )
        )

        # Exit normal
        self.exit_normal = pygame.transform.scale(
            pygame.image.load(
                self.BUTTON_PATH + "exit_normal.png"
            ).convert_alpha(),
            (
                self.pause_button_width,
                self.pause_button_height
            )
        )

        # Exit selected
        self.exit_selected = pygame.transform.scale(
            pygame.image.load(
                self.BUTTON_PATH + "exit_selected.png"
            ).convert_alpha(),
            (
                self.pause_button_width,
                self.pause_button_height
            )
        )

        # --------------------------------------------------
        # BUTTON POSITIONS
        # --------------------------------------------------

        center_x = self.WIDTH // 2
        center_y = self.HEIGHT // 2

        self.resume_rect = pygame.Rect(
            center_x - self.pause_button_width // 2,
            center_y - self.pause_button_height - 15,
            self.pause_button_width,
            self.pause_button_height
        )

        self.exit_rect = pygame.Rect(
            center_x - self.pause_button_width // 2,
            center_y + 15,
            self.pause_button_width,
            self.pause_button_height
        )

        # --------------------------------------------------
        # BATTLE RULES AND TURN STATE
        # --------------------------------------------------

        self.battle = BattleSession(
            self.player,
            self.enemy,
            # The temporary H/J controls dealt 10 damage, so keep that as
            # the initial tuning value for both basic attacks.
            player_attack_damage=10,
            enemy_attack_damage=10,
            player_profile=self.player_profile,
            player_guard_reduction=0.50,
            enemy_guard_reduction=0.75,
        )


    # --------------------------------------------------
    # EVENTS
    # --------------------------------------------------

    def handle_event(self, event):

        # --------------------------------------------------
        # ESCAPE: PAUSE / RESUME
        # --------------------------------------------------

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                self.paused = not self.paused

                return None

        # --------------------------------------------------
        # PAUSE MENU EVENTS
        # --------------------------------------------------

        if self.paused:

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    # Resume
                    if self.resume_rect.collidepoint(event.pos):

                        self.paused = False

                    # Exit to map
                    elif self.exit_rect.collidepoint(event.pos):

                        self.paused = False

                        return "map"

            # Ignore gameplay events while paused
            return None

        # --------------------------------------------------
        # NORMAL GAMEPLAY EVENTS
        # --------------------------------------------------

        if event.type == pygame.KEYDOWN:

            # BASIC / SPECIAL ATTACKS / DEFEND
            if event.key == pygame.K_SPACE:
                self.battle.player_attack()

            elif event.key == pygame.K_d:
                self.battle.player_defend()

            elif event.key == pygame.K_f:
                self.battle.player_special()

        return None
    # --------------------------------------------------
    # UPDATE
    # --------------------------------------------------

    def update(self, dt):

        # Freeze everything while paused
        if self.paused:
            return

        # Don't update characters after combat ends
        if self.battle.combat_state != "ongoing":
            # Finish active visuals after the result is decided.
            if self.enemy.is_attacking:
                self.enemy.update(dt)
            self.battle.update(dt)
            return

        # --------------------------------------------------
        # CHARACTERS
        # --------------------------------------------------

        self.player.update(dt)
        self.enemy.update(dt)
        self.battle.update(dt)
        if self.battle.turn_state == BattleSession.ENEMY_ACTION_PENDING:
            action = self.enemy.choose_action(self.battle.enemy_focus)
            if action == "heal":
                healed = self.enemy.use_special()
                self.battle.enemy_healed(healed)
            elif action == "defend":
                self.battle.enemy_defend()
            else:
                self.battle.enemy_attack()

    # --------------------------------------------------
    def _defend_sparkle_elapsed(self, actor_is_player):
        for popup in reversed(self.battle.popups):
            if (
                popup["text"] == "DEFEND"
                and popup["actor_is_player"] == actor_is_player
            ):
                elapsed = popup["elapsed_ms"]
                return elapsed if elapsed < 320 else None
        return None

    def _heal_sparkle_elapsed(self):
        for popup in reversed(self.battle.popups):
            if popup.get("kind") == "heal":
                elapsed = popup["elapsed_ms"]
                return elapsed if elapsed < 650 else None
        return None

    def _draw_heal_sparkles(self):
        elapsed = self._heal_sparkle_elapsed()
        if elapsed is None:
            return

        # A few crisp pixel crosses rise around the Wizard during the heal.
        phase = int(elapsed // 90)
        center_x = round(self.enemy.position.x)
        center_y = round(self.enemy.position.y - self.enemy.wizard_height * 0.55)
        sparkles = ((-118, -44), (-72, -82), (-34, -58), (42, -18), (88, 24), (132, 16))
        colors = ((115, 245, 133), (72, 196, 103), (184, 255, 164))
        for index, (offset_x, offset_y) in enumerate(sparkles):
            x = center_x + offset_x + ((phase + index) % 3 - 1) * 3
            y = center_y + offset_y - (phase % 3) * 3
            size = 5 if index % 2 else 7
            color = colors[(index + phase) % len(colors)]
            pygame.draw.rect(self.screen, color, (x, y, size, size))
            pygame.draw.rect(
                self.screen,
                color,
                (x + size // 2 - 1, y - 3, 3, size + 6),
            )
    # DRAW
    # --------------------------------------------------

    def draw(self):

        # --------------------------------------------------
        # BACKGROUND
        # --------------------------------------------------

        self.screen.blit(
            self.background,
            (0, 0)
        )

            # --------------------------------------------------
        # CHARACTERS
        # --------------------------------------------------

        if self.player.is_alive():

            self.player.draw(self.screen)

        if self.enemy.is_alive():

            self.enemy.draw(self.screen)

        self._draw_heal_sparkles()

        if self.battle.player_guarding:
            self.combat_hud.draw_guard_indicator(
                self.screen,
                self.player_guard_icon_position,
                PLAYER_GUARD_COLOR,
                self._defend_sparkle_elapsed(True),
            )

        if self.battle.enemy_guarding:
            self.combat_hud.draw_guard_indicator(
                self.screen,
                self.enemy_guard_icon_position,
                ENEMY_GUARD_COLOR,
                self._defend_sparkle_elapsed(False),
            )
        # --------------------------------------------------
        # HEALTH BARS
        # --------------------------------------------------

        self.player_health_bar.draw(
            self.screen,
            self.player.hp,
            self.player.max_hp
        )

        self.enemy_health_bar.draw(
            self.screen,
            self.enemy.hp,
            self.enemy.max_hp
        )

        self.combat_hud.draw_focus_meter(
            self.screen,
            pygame.Rect(
                self.player_health_bar.rect.left,
                self.player_health_bar.rect.bottom + 6,
                self.player_health_bar.rect.width,
                40,
            ),
            self.battle.player_focus,
            self.battle.player_focus_cap,
            self.battle.player_special_focus_required,
            "PLAYER",
        )
        self.combat_hud.draw_focus_meter(
            self.screen,
            pygame.Rect(
                self.enemy_health_bar.rect.left,
                self.enemy_health_bar.rect.top - 44,
                self.enemy_health_bar.rect.width,
                40,
            ),
            self.battle.enemy_focus,
            self.battle.enemy_focus_cap,
            self.battle.enemy_special_focus_required,
            "WIZARD",
        )

        if self.battle.player_guarding:
            self.combat_hud.draw_guard_badge(
                self.screen,
                self.player_health_bar.rect,
                self.battle.player_guard_reduction,
                PLAYER_GUARD_COLOR,
            )

        if self.battle.enemy_guarding:
            self.combat_hud.draw_guard_badge(
                self.screen,
                self.enemy_health_bar.rect,
                self.battle.enemy_guard_reduction,
                ENEMY_GUARD_COLOR,
            )

                # --------------------------------------------------
        # COMBAT RESULT
        # --------------------------------------------------

        if self.battle.combat_state == "victory":

            image = self.victory_image

        elif self.battle.combat_state == "defeat":

            image = self.defeat_image

        else:

            image = None

        if image:

            image_rect = image.get_rect(
                center=(
                    self.WIDTH // 2,
                    self.HEIGHT // 2
                )
            )

            self.screen.blit(
                image,
                image_rect
            )

        if self.battle.player_can_act:
            self.combat_hud.draw_action_hints(
                self.screen,
                self.battle.player_can_use_special,
                self.battle.player_focus,
                self.battle.player_focus_cap,
                self.battle.player_special_focus_required,
            )

        self.combat_hud.draw_popups(self.screen, self.battle.popups)

        # --------------------------------------------------
        # PAUSE MENU
        # --------------------------------------------------

        if self.paused:

            # Darken the level
            self.screen.blit(
                self.pause_overlay,
                (0, 0)
            )

            mouse_position = pygame.mouse.get_pos()

            # Resume hover
            if self.resume_rect.collidepoint(mouse_position):

                resume_button = self.resume_selected

            else:

                resume_button = self.resume_normal

            # Exit hover
            if self.exit_rect.collidepoint(mouse_position):

                exit_button = self.exit_selected

            else:

                exit_button = self.exit_normal

            # Draw Resume
            self.screen.blit(
                resume_button,
                self.resume_rect
            )

            # Draw Exit
            self.screen.blit(
                exit_button,
                self.exit_rect
            )
