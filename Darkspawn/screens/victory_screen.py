"""Shared victory presentation used by every level."""

import pygame


class VictoryScreen:
    @staticmethod
    def reward_lines(item):
        if item is None:
            return ("Level complete",)
        if item.slot == "amulet":
            if item.focus_gain_multiplier != 1.0 or item.guard_strength_multiplier != 1.0:
                return (
                    item.name,
                    f"Guard reduction: {round(50 * item.guard_strength_multiplier)}%",
                    f"Focus gain: +{round((item.focus_gain_multiplier - 1) * 100)}%",
                )
            return (item.name, f"Max health: +{item.health_bonus}", f"Focus capacity: +{item.focus_cap_bonus}")
        return (
            item.name,
            f"Base damage: {round(10 * item.attack_multiplier)}",
            f"Critical: {round(20 * item.special_damage_multiplier)}  |  Focus cost: {round(75 * item.special_focus_required_multiplier)}",
        )

    @staticmethod
    def draw(screen, overlay, title_image, reward_image, item, exit_rect, exit_normal, exit_selected, font):
        width, height = screen.get_size()
        screen.blit(overlay, (0, 0))
        title = pygame.transform.smoothscale(title_image, (440, 150))
        screen.blit(title, title.get_rect(center=(width // 2, height // 2 - 250)))
        panel = pygame.Rect(width // 2 - 370, height // 2 - 190, 740, 330)
        pygame.draw.rect(screen, (28, 24, 34), panel)
        pygame.draw.rect(screen, (190, 150, 88), panel, 4)
        if reward_image is not None:
            image_rect = reward_image.get_rect(midleft=(panel.left + 24, panel.centery))
            screen.blit(reward_image, image_rect)
            text_x = image_rect.right + 18
        else:
            text_x = panel.left + 28
        for index, line in enumerate(VictoryScreen.reward_lines(item)):
            color = (245, 225, 180) if index == 0 else (225, 220, 230)
            screen.blit(font.render(line, True, color), (text_x, panel.top + 34 + index * 46))
        button = exit_selected if exit_rect.collidepoint(pygame.mouse.get_pos()) else exit_normal
        screen.blit(button, exit_rect)
