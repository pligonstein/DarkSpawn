"""Equipment selection screen."""

import pygame

from content.items import AMULET_SLOT, WEAPON_SLOT


ITEM_IMAGES = {
    "default_dagger": "assets/images/Items/Dagger.png",
    "witchmarked_dagger": "assets/images/Items/Witchmarked dagger.png",
    "default_amulet": "assets/images/Items/Broken amulet.png",
    "knights_charm": "assets/images/Items/Knight's charm.png",
    "tideworn_amulet": "assets/images/Items/Tideworn amulet.png",
}


class ArmoryScreen:
    def __init__(self, screen, profile, progress):
        self.screen = screen
        self.profile = profile
        self.progress = progress
        self.width, self.height = screen.get_size()
        self.background = pygame.transform.scale(
            pygame.image.load("assets/images/armory.png").convert(),
            (self.width, self.height),
        )
        self.item_images = {}
        for item_id, image_path in ITEM_IMAGES.items():
            image = pygame.image.load(image_path).convert_alpha()
            scale = min(88 / image.get_width(), 88 / image.get_height())
            self.item_images[item_id] = pygame.transform.scale(
                image,
                (max(1, round(image.get_width() * scale)), max(1, round(image.get_height() * scale))),
            )
        self.font = pygame.font.Font(None, 34)
        self.small_font = pygame.font.Font(None, 27)
        self.title_font = pygame.font.Font(None, 68)
        self.panel_rects = {
            WEAPON_SLOT: pygame.Rect(int(self.width * .08), int(self.height * .18), int(self.width * .40), int(self.height * .68)),
            AMULET_SLOT: pygame.Rect(int(self.width * .52), int(self.height * .18), int(self.width * .40), int(self.height * .68)),
        }
        self.selected = dict(profile.loadout)
        self.back_rect = pygame.Rect(30, self.height - 105, 300, 75)
        self.back_normal = pygame.transform.scale(pygame.image.load("assets/images/darkspawn_buttons/back_normal.png").convert_alpha(), self.back_rect.size)
        self.back_selected = pygame.transform.scale(pygame.image.load("assets/images/darkspawn_buttons/back_selected.png").convert_alpha(), self.back_rect.size)
        self.equip_rects = {slot: pygame.Rect(rect.centerx - 130, rect.bottom - 92, 260, 68) for slot, rect in self.panel_rects.items()}
        self.equip_normal = pygame.transform.scale(
            pygame.image.load("assets/images/darkspawn_buttons/equip_normal.png").convert_alpha(),
            (260, 68),
        )
        self.equip_selected = pygame.transform.scale(
            pygame.image.load("assets/images/darkspawn_buttons/eqip_selected.png").convert_alpha(),
            (260, 68),
        )

    def _cards(self, slot):
        items = self.profile.get_inventory_items(slot)
        panel = self.panel_rects[slot]
        return [(item, pygame.Rect(panel.left + 24, panel.top + 72 + i * 145, panel.width - 48, 126)) for i, item in enumerate(items)]

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "map"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                return "map"
            for slot in (WEAPON_SLOT, AMULET_SLOT):
                for item, rect in self._cards(slot):
                    if rect.collidepoint(event.pos):
                        self.selected[slot] = item.item_id
                        return None
                if self.equip_rects[slot].collidepoint(event.pos):
                    item_id = self.selected[slot]
                    if item_id and self.profile.equip(item_id):
                        self.progress.save_loadout(self.profile)
                    return None
        return None

    def _stats(self, item):
        if item.slot == WEAPON_SLOT:
            return [
                f"Base damage: {round(10 * item.attack_multiplier)}",
                f"Critical damage: {round(20 * item.special_damage_multiplier)}",
                f"Focus cost: {round(75 * item.special_focus_required_multiplier)}",
            ]
        if item.focus_gain_multiplier != 1.0 or item.guard_strength_multiplier != 1.0:
            return [
                f"Guard reduction: {round(50 * item.guard_strength_multiplier)}%",
                f"Focus gain: +{round((item.focus_gain_multiplier - 1) * 100)}%",
            ]
        return [f"Max health: +{item.health_bonus}", f"Focus cap: +{item.focus_cap_bonus}"]

    def _wrap(self, text, font, max_width):
        lines = []
        line = ""
        for word in text.split():
            candidate = f"{line} {word}".strip()
            if line and font.size(candidate)[0] > max_width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        return lines

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        title = self.title_font.render("ARMORY", True, (238, 216, 184))
        self.screen.blit(title, title.get_rect(center=(self.width // 2, 80)))
        mouse = pygame.mouse.get_pos()
        for slot, heading in ((WEAPON_SLOT, "WEAPONS"), (AMULET_SLOT, "AMULETS")):
            panel = self.panel_rects[slot]
            pygame.draw.rect(self.screen, (25, 20, 28, 225), panel)
            pygame.draw.rect(self.screen, (135, 98, 76), panel, 3)
            label = self.font.render(heading, True, (234, 205, 164))
            self.screen.blit(label, label.get_rect(midtop=(panel.centerx, panel.top + 18)))
            for item, rect in self._cards(slot):
                equipped = self.profile.loadout.get(slot) == item.item_id
                chosen = self.selected[slot] == item.item_id
                pygame.draw.rect(self.screen, (51, 40, 43) if chosen else (34, 29, 34), rect)
                pygame.draw.rect(self.screen, (207, 165, 94) if equipped else (94, 76, 70), rect, 3 if chosen or equipped else 1)
                image = self.item_images[item.item_id]
                image_rect = image.get_rect(midleft=(rect.left + 16, rect.centery))
                self.screen.blit(image, image_rect)
                self.screen.blit(self.font.render(item.name, True, (238, 230, 216)), (rect.left + 120, rect.top + 12))
                status = "EQUIPPED" if equipped else "OWNED"
                self.screen.blit(self.small_font.render(status, True, (205, 173, 120)), (rect.left + 120, rect.top + 48))
                if chosen:
                    stat_y = rect.top + 74
                    stats = self._stats(item)
                    if item.slot == WEAPON_SLOT:
                        stats = [
                            stats[0],
                            f"Critical: {round(20 * item.special_damage_multiplier)}    Focus cost: {round(75 * item.special_focus_required_multiplier)}",
                        ]
                    for stat in stats:
                        for line in self._wrap(stat, self.small_font, rect.right - rect.left - 145):
                            self.screen.blit(self.small_font.render(line, True, (223, 218, 210)), (rect.left + 120, stat_y))
                            stat_y += 21
            selected = self.profile.loadout.get(slot) if self.selected[slot] is None else self.selected[slot]
            item = next((item for item in self.profile.get_inventory_items(slot) if item.item_id == selected), None)
            if item is not None:
                description = item.description
                lines = self._wrap(description, self.small_font, panel.width - 56)
                for index, line in enumerate(lines[:3]):
                    self.screen.blit(self.small_font.render(line, True, (214, 203, 188)), (panel.left + 28, panel.top + 500 + index * 25))
            equip = self.equip_rects[slot]
            equip_button = self.equip_selected if equip.collidepoint(mouse) else self.equip_normal
            self.screen.blit(equip_button, equip)
        button = self.back_selected if self.back_rect.collidepoint(mouse) else self.back_normal
        self.screen.blit(button, self.back_rect)
