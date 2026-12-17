"""Pixel-styled combat indicators, Focus meters, and action controls."""

import pygame


PLAYER_GUARD_COLOR = (82, 176, 236)
ENEMY_GUARD_COLOR = (190, 112, 225)
DAMAGE_COLOR = (255, 104, 104)
MISSED_GUARD_COLOR = (190, 185, 198)
SHIELD_PATTERN = (
    "...#####...",
    "..#######..",
    ".#########.",
    "###########",
    "###########",
    "###########",
    "###########",
    "###########",
    ".#########.",
    "..#######..",
    "...#####...",
    "....###....",
    ".....#.....",
)


class CombatHUD:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.badge_font = pygame.font.Font(None, 23)
        self.action_font = pygame.font.Font(None, 29)
        self.damage_font = pygame.font.Font(None, 42)
        self.status_font = pygame.font.Font(None, 27)
        self.focus_font = pygame.font.Font(None, 17)

    def draw_guard_indicator(
        self,
        screen,
        position,
        color,
        sparkle_elapsed_ms=None,
    ):
        """Draw a stationary pixel shield in front of the guarding character."""
        center = (round(position[0]), round(position[1]))
        self._draw_pixel_shield(screen, center, color, block_size=4)

        if sparkle_elapsed_ms is not None and sparkle_elapsed_ms < 320:
            self._draw_guard_sparkles(
                screen,
                center,
                color,
                sparkle_elapsed_ms,
            )

    def draw_guard_badge(self, screen, health_bar, reduction, color):
        """Draw a sharp-cornered guard badge beside a health bar."""
        badge_width = 132
        badge_height = 34
        x = health_bar.right + 10

        if x + badge_width > self.width - 8:
            x = health_bar.left - badge_width - 10

        y = max(8, health_bar.top - 2)
        badge_rect = pygame.Rect(x, y, badge_width, badge_height)
        pygame.draw.rect(screen, (24, 21, 37), badge_rect)
        pygame.draw.rect(screen, color, badge_rect, width=2)

        self._draw_pixel_shield(
            screen,
            (badge_rect.left + 17, badge_rect.centery),
            color,
            block_size=2,
        )

        label = self.badge_font.render(
            f"GUARD -{round(reduction * 100)}%",
            False,
            (245, 240, 250),
        )
        screen.blit(label, (badge_rect.left + 32, badge_rect.top + 8))

    def draw_focus_meter(
        self,
        screen,
        rect,
        focus,
        focus_cap,
        special_required,
        combatant_label,
    ):
        """Show current Focus, capacity, and when a special becomes available."""
        focus_cap = max(1, int(focus_cap))
        focus = max(0, min(int(focus), focus_cap))
        special_required = max(1, int(special_required))

        pygame.draw.rect(screen, (24, 21, 37), rect)
        pygame.draw.rect(screen, (120, 108, 139), rect, width=2)

        if special_required > focus_cap:
            special_state = "CAP TOO LOW"
        elif focus >= special_required:
            special_state = "READY"
        else:
            special_state = f"NEED {special_required}"

        label = self.focus_font.render(
            f"{combatant_label} FOCUS {focus}/{focus_cap}  SPECIAL {special_state}",
            False,
            (245, 240, 250),
        )
        screen.blit(label, (rect.left + 5, rect.top + 2))

        bar_rect = pygame.Rect(
            rect.left + 2,
            rect.top + 19,
            rect.width - 4,
            rect.height - 21,
        )
        pygame.draw.rect(screen, (47, 39, 57), bar_rect)
        fill_width = round(bar_rect.width * focus / focus_cap)
        if fill_width:
            pygame.draw.rect(
                screen,
                (194, 146, 78),
                pygame.Rect(
                    bar_rect.left,
                    bar_rect.top,
                    fill_width,
                    bar_rect.height,
                ),
            )

        marker_ratio = min(1.0, special_required / focus_cap)
        marker_x = min(
            bar_rect.right - 1,
            bar_rect.left + round(bar_rect.width * marker_ratio),
        )
        marker_color = (
            (220, 110, 110)
            if special_required > focus_cap
            else (255, 236, 173)
        )
        pygame.draw.line(
            screen,
            marker_color,
            (marker_x, bar_rect.top),
            (marker_x, bar_rect.bottom - 1),
            2,
        )

    def draw_action_hints(
        self,
        screen,
        special_available,
        focus,
        focus_cap,
        special_required,
    ):
        """Show temporary keyboard controls until the action menu is added."""
        if special_available:
            special_hint = "F  Special READY"
        elif special_required > focus_cap:
            special_hint = "F  Special LOCKED"
        else:
            special_hint = f"F  Special {focus}/{special_required}"

        text = self.action_font.render(
            f"SPACE  Attack       D  Defend       {special_hint}",
            False,
            (245, 240, 250),
        )
        panel_rect = text.get_rect(
            center=(self.width // 2, self.height - 44)
        ).inflate(32, 18)
        self._draw_panel(screen, panel_rect)
        screen.blit(text, text.get_rect(center=panel_rect.center))

    def draw_popups(self, screen, popups):
        """Draw floating damage numbers and short action labels."""
        for popup in popups:
            progress = popup["elapsed_ms"] / popup["duration_ms"]
            offset_y = round(54 * progress)
            alpha = max(0, round(255 * (1 - progress)))
            font = (
                self.damage_font
                if popup["kind"] == "damage"
                else self.status_font
            )
            text = font.render(
                popup["text"],
                False,
                popup["color"],
            )
            text.set_alpha(alpha)
            rect = text.get_rect(
                center=(
                    round(popup["x"]),
                    round(popup["y"] - offset_y),
                )
            )
            screen.blit(text, rect)

    @staticmethod
    def _draw_pixel_shield(screen, center, color, block_size):
        width = len(SHIELD_PATTERN[0]) * block_size
        height = len(SHIELD_PATTERN) * block_size
        left = round(center[0] - width / 2)
        top = round(center[1] - height / 2)

        shadow_color = tuple(channel // 3 for channel in color)
        for row, pattern in enumerate(SHIELD_PATTERN):
            for column, pixel in enumerate(pattern):
                if pixel == "#":
                    rect = pygame.Rect(
                        left + column * block_size + 2,
                        top + row * block_size + 2,
                        block_size,
                        block_size,
                    )
                    pygame.draw.rect(screen, shadow_color, rect)

        for row, pattern in enumerate(SHIELD_PATTERN):
            for column, pixel in enumerate(pattern):
                if pixel == "#":
                    rect = pygame.Rect(
                        left + column * block_size,
                        top + row * block_size,
                        block_size,
                        block_size,
                    )
                    pygame.draw.rect(screen, color, rect)

        highlight = tuple(min(255, channel + 55) for channel in color)
        pygame.draw.rect(
            screen,
            highlight,
            pygame.Rect(
                left + 4 * block_size,
                top + block_size,
                block_size,
                block_size,
            ),
        )

    @staticmethod
    def _draw_guard_sparkles(screen, center, color, elapsed_ms):
        """Flash a few chunky cross-shaped sparkles as guard comes up."""
        phase = int(elapsed_ms // 80)
        offsets = ((-27, -17), (25, -20), (-25, 18), (27, 16))
        pixel_size = 3

        for index, (offset_x, offset_y) in enumerate(offsets):
            shift = (phase + index) % 3 - 1
            x = round(center[0] + offset_x + shift * 3)
            y = round(center[1] + offset_y - shift * 2)
            for dx, dy in ((0, 0), (0, -1), (0, 1), (-1, 0), (1, 0)):
                pygame.draw.rect(
                    screen,
                    color,
                    pygame.Rect(
                        x + dx * pixel_size,
                        y + dy * pixel_size,
                        pixel_size,
                        pixel_size,
                    ),
                )

    @staticmethod
    def _draw_panel(screen, rect):
        panel = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (20, 16, 29, 225), panel.get_rect())
        pygame.draw.rect(
            panel,
            (110, 93, 133, 220),
            panel.get_rect(),
            width=2,
        )
        screen.blit(panel, rect)