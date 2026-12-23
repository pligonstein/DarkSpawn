
import pygame

from ui.health_bar import HealthBar
from ui.combat_hud import CombatHUD, ENEMY_GUARD_COLOR, PLAYER_GUARD_COLOR
from characters.player import Player
from gameplay.battle_session import BattleSession
from gameplay.player_profile import PlayerProfile
from gameplay.rewards import RewardService
from screens.victory_screen import VictoryScreen
from content.items import ITEMS


class LevelBase:
    LEVEL_ID = None
    BACKGROUND_PATH = None
    ENEMY_CLASS = None
    REWARD_ITEM_ID = None
    REWARD_IMAGE_PATH = None

    def __init__(self, screen, player_profile=None, progress=None):

        self.player_profile = player_profile or PlayerProfile()
        self.progress = progress
        self.level_id = self.LEVEL_ID
        self.reward_item_id = self.REWARD_ITEM_ID

        self.screen = screen
        self.WIDTH, self.HEIGHT = screen.get_size()
        self.combat_hud = CombatHUD(self.WIDTH, self.HEIGHT)

        # --------------------------------------------------
        # BACKGROUND
        # --------------------------------------------------

        self.background = pygame.image.load(
            self.BACKGROUND_PATH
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
        self.reward_item = ITEMS.get(self.reward_item_id)
        self.reward_image = None
        if self.reward_item is not None and self.REWARD_IMAGE_PATH:
            self.reward_image = pygame.image.load(self.REWARD_IMAGE_PATH).convert_alpha()
            self.reward_image = pygame.transform.scale(self.reward_image, (240, 136))
        self.result_title_font = pygame.font.Font(None, 76)
        self.result_body_font = pygame.font.Font(None, 38)
        self.end_phase = None
        self.end_elapsed_ms = 0
        self.reward_granted = False

        # --------------------------------------------------
        # CHARACTERS
        # --------------------------------------------------

        self.player = Player(
            (
                self.WIDTH // 5,
                self.HEIGHT - 300
            ),
            self.player_profile,
        )

        self.enemy = self.ENEMY_CLASS(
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
        self.retry_rect = pygame.Rect(
            center_x - self.pause_button_width - 15,
            center_y + 15,
            self.pause_button_width,
            self.pause_button_height,
        )
        self.defeat_exit_rect = pygame.Rect(
            center_x + 15,
            center_y + 15,
            self.pause_button_width,
            self.pause_button_height,
        )
        self.retry_normal = pygame.transform.scale(pygame.image.load(self.BUTTON_PATH + "retry_normal.png").convert_alpha(), (self.pause_button_width, self.pause_button_height))
        self.retry_selected = pygame.transform.scale(pygame.image.load(self.BUTTON_PATH + "retry_selected.png").convert_alpha(), (self.pause_button_width, self.pause_button_height))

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

        if self.end_phase in ("menu", "defeat_menu"):
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.end_phase == "defeat_menu" and self.retry_rect.collidepoint(event.pos):
                    self.__init__(self.screen, self.player_profile, self.progress)
                elif self.defeat_exit_rect.collidepoint(event.pos):
                    return "map"
            return None
        if self.end_phase:
            return None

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

        if self.end_phase:
            self.end_elapsed_ms += dt
            if self.end_phase == "defeat_attack":
                self.enemy.update(dt)
                if not self.enemy.is_attacking:
                    self.end_phase = "defeat_pause"
                    self.end_elapsed_ms = 0
            elif self.end_phase == "defeat_pause" and self.end_elapsed_ms >= 800:
                self.end_phase = "defeat_menu"
                self.end_elapsed_ms = 0
            if self.end_phase == "attack":
                self.player.update(dt)
                if not self.player.is_attacking:
                    self.end_phase = "death_pause"
                    self.end_elapsed_ms = 0
            elif self.end_phase == "death_pause" and self.end_elapsed_ms >= 650:
                self.end_phase = "post_death_delay"
                self.end_elapsed_ms = 0
            elif self.end_phase == "post_death_delay" and self.end_elapsed_ms >= 450:
                self.end_phase = "menu"
                self.end_elapsed_ms = 0
                if not self.reward_granted:
                    RewardService.grant(
                        self.level_id,
                        self.reward_item_id,
                        self.player_profile,
                        self.progress,
                    )
                    self.reward_granted = True
            return

        # Don't update characters after combat ends
        if self.battle.combat_state != "ongoing":
            if self.battle.combat_state == "defeat":
                self.end_phase = "defeat_attack" if self.enemy.is_attacking else "defeat_pause"
                self.end_elapsed_ms = 0
                return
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
        if self.battle.combat_state == "victory":
            self.end_phase = "attack"
            self.end_elapsed_ms = 0
        if self.battle.turn_state == BattleSession.ENEMY_ACTION_PENDING:
            action = self.enemy.choose_action(self.battle.enemy_focus)
            if action == "heal":
                healed = self.enemy.use_special()
                self.battle.enemy_healed(healed)
            elif action == "defend":
                self.battle.enemy_defend()
            elif action == "special":
                self.battle.enemy_attack(special=True)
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

        if self.enemy.is_alive() or self.end_phase in ("attack", "menu", "defeat_attack", "defeat_pause", "defeat_menu"):
            self.enemy.draw(self.screen)

        if not self.end_phase:
            self._draw_heal_sparkles()

        if not self.end_phase and self.battle.player_guarding:
            self.combat_hud.draw_guard_indicator(
                self.screen,
                self.player_guard_icon_position,
                PLAYER_GUARD_COLOR,
                self._defend_sparkle_elapsed(True),
            )

        if not self.end_phase and self.battle.enemy_guarding:
            self.combat_hud.draw_guard_indicator(
                self.screen,
                self.enemy_guard_icon_position,
                ENEMY_GUARD_COLOR,
                self._defend_sparkle_elapsed(False),
            )
        # --------------------------------------------------
        # HEALTH BARS
        # --------------------------------------------------

        if not self.end_phase:
            self.player_health_bar.draw(self.screen, self.player.hp, self.player.max_hp)

        if not self.end_phase:
            self.enemy_health_bar.draw(self.screen, self.enemy.hp, self.enemy.max_hp)

        if not self.end_phase:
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
                getattr(self.enemy, "display_name", "ENEMY").upper(),
        )

        if not self.end_phase and self.battle.player_guarding:
            self.combat_hud.draw_guard_badge(
                self.screen,
                self.player_health_bar.rect,
                self.battle.player_guard_reduction,
                PLAYER_GUARD_COLOR,
            )

        if not self.end_phase and self.battle.enemy_guarding:
            self.combat_hud.draw_guard_badge(
                self.screen,
                self.enemy_health_bar.rect,
                self.battle.enemy_guard_reduction,
                ENEMY_GUARD_COLOR,
            )

                # --------------------------------------------------
        # COMBAT RESULT
        # --------------------------------------------------

        if not self.end_phase and self.battle.player_can_act:
            self.combat_hud.draw_action_hints(
                self.screen,
                self.battle.player_can_use_special,
                self.battle.player_focus,
                self.battle.player_focus_cap,
                self.battle.player_special_focus_required,
            )

        if not self.end_phase:
            self.combat_hud.draw_popups(self.screen, self.battle.popups)

        if self.end_phase == "menu":
            VictoryScreen.draw(
                self.screen,
                self.pause_overlay,
                self.victory_image,
                self.reward_image,
                self.reward_item,
                self.exit_rect,
                self.exit_normal,
                self.exit_selected,
                self.result_body_font,
            )
        elif self.end_phase == "defeat_menu":
            self.screen.blit(self.pause_overlay, (0, 0))
            sigil = pygame.transform.smoothscale(self.defeat_image, (440, 150))
            self.screen.blit(sigil, sigil.get_rect(center=(self.WIDTH // 2, self.HEIGHT // 2 - 180)))
            mouse = pygame.mouse.get_pos()
            retry = self.retry_selected if self.retry_rect.collidepoint(mouse) else self.retry_normal
            exit_button = self.exit_selected if self.defeat_exit_rect.collidepoint(mouse) else self.exit_normal
            self.screen.blit(retry, self.retry_rect)
            self.screen.blit(exit_button, self.defeat_exit_rect)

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
