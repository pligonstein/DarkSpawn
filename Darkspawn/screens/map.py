
import pygame


class MapScreen:

    def __init__(self, screen, progress=None):

        self.screen = screen
        self.progress = progress
        self.WIDTH, self.HEIGHT = screen.get_size()

        # --------------------------------------------------
        # BACKGROUND
        # --------------------------------------------------

        self.map_background = pygame.image.load(
            "assets/images/map.png"
        ).convert()

        self.map_background = pygame.transform.scale(
            self.map_background,
            (self.WIDTH, self.HEIGHT)
        )

        # --------------------------------------------------
        # BACK BUTTON
        # --------------------------------------------------

        self.BUTTON_PATH = "assets/images/darkspawn_buttons/"

        self.back_button_width = 350
        self.back_button_height = 90

        self.back_normal = pygame.transform.scale(
            pygame.image.load(
                self.BUTTON_PATH + "back_normal.png"
            ).convert_alpha(),
            (
                self.back_button_width,
                self.back_button_height
            )
        )

        self.back_selected = pygame.transform.scale(
            pygame.image.load(
                self.BUTTON_PATH + "back_selected.png"
            ).convert_alpha(),
            (
                self.back_button_width,
                self.back_button_height
            )
        )

        self.back_button_rect = pygame.Rect(
            30,
            self.HEIGHT - self.back_button_height - 30,
            self.back_button_width,
            self.back_button_height
        )
        self.armory_rect = pygame.Rect(self.WIDTH - 330, self.HEIGHT - 105, 300, 75)
        self.armory_normal = pygame.transform.scale(
            pygame.image.load(self.BUTTON_PATH + "armory_normal.png").convert_alpha(),
            self.armory_rect.size,
        )
        self.armory_selected = pygame.transform.scale(
            pygame.image.load(self.BUTTON_PATH + "armory_selected.png").convert_alpha(),
            self.armory_rect.size,
        )

        # --------------------------------------------------
        # MAP LOCATIONS
        # --------------------------------------------------

        self.map_locations = [
            pygame.Vector2(
                self.WIDTH * 0.505,
                self.HEIGHT * 0.845
            ),
            pygame.Vector2(self.WIDTH * 0.3605, self.HEIGHT * 0.72),
            pygame.Vector2(self.WIDTH * 0.58, self.HEIGHT * 0.608),
        ]
        self.prompt_font = pygame.font.Font(None, 32)

        self.selected_location = None

    # --------------------------------------------------
    # EVENTS
    # --------------------------------------------------

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                return "menu"

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                # Back button
                if self.back_button_rect.collidepoint(event.pos):
                    return "menu"
                if self.armory_rect.collidepoint(event.pos):
                    return "armory"

                # Map locations
                mouse_position = pygame.Vector2(event.pos)

                for i, location in enumerate(self.map_locations):

                    if mouse_position.distance_to(location) <= 30:

                        if i == 0 and self.progress and self.progress.is_level_complete("level1"):
                            return None
                        if i == 1:
                            if not self.progress or not self.progress.is_level_complete("level1"):
                                return None
                            if self.progress.is_level_complete("level2"):
                                return None
                        if i == 2:
                            if not self.progress or not self.progress.is_level_complete("level2"):
                                return None
                            if self.progress.is_level_complete("level3"):
                                return None
                        self.selected_location = i
                        return ("encounter", "level2", "level3")[i]

        return None

    # --------------------------------------------------
    # DRAW
    # --------------------------------------------------

    def draw(self):

        # Background
        self.screen.blit(
            self.map_background,
            (0, 0)
        )

        completed1 = self.progress and self.progress.is_level_complete("level1")
        completed2 = self.progress and self.progress.is_level_complete("level2")
        completed3 = self.progress and self.progress.is_level_complete("level3")
        completed = (completed1, completed2, completed3)
        unlocked = (True, bool(completed1), bool(completed2))
        for i, location in enumerate(self.map_locations):
            if completed[i]:
                self._draw_pixel_x(location)
            elif unlocked[i]:
                pygame.draw.circle(self.screen, (235, 190, 130), location, 10)

        mouse = pygame.Vector2(pygame.mouse.get_pos())
        for i, location in enumerate(self.map_locations):
            if mouse.distance_to(location) <= 30:
                label = f"Level {i + 1}"
                prompt = "Completed" if completed[i] else (
                    f"Click to enter {label}" if unlocked[i] else f"Complete Level {i} to unlock"
                )
                text = self.prompt_font.render(f"{label}  •  {prompt}", True, (245, 230, 205))
                panel = text.get_rect(midbottom=(round(location.x), round(location.y - 28))).inflate(22, 14)
                pygame.draw.rect(self.screen, (25, 20, 28), panel)
                pygame.draw.rect(self.screen, (130, 102, 82), panel, 2)
                self.screen.blit(text, text.get_rect(center=panel.center))

        # # Map locations
        # for i, location in enumerate(self.map_locations):

        #     color = (
        #         (255, 50, 50)
        #         if i == self.selected_location
        #         else (255, 220, 170)
        #     )

        #     pygame.draw.circle(
        #         self.screen,
        #         color,
        #         (int(location.x), int(location.y)),
        #         8
        #     )

        # Back button hover
        if self.back_button_rect.collidepoint(
            pygame.mouse.get_pos()
        ):

            button = self.back_selected

        else:

            button = self.back_normal

        self.screen.blit(
            button,
            self.back_button_rect
        )
        armory_button = self.armory_selected if self.armory_rect.collidepoint(pygame.mouse.get_pos()) else self.armory_normal
        self.screen.blit(armory_button, self.armory_rect)

    def _draw_pixel_x(self, location):
        pattern = ("#.....#", ".#...#.", "..#.#..", "...#...", "..#.#..", ".#...#.", "#.....#")
        block = 7
        left = round(location.x - len(pattern[0]) * block / 2)
        top = round(location.y - len(pattern) * block / 2)
        for row, line in enumerate(pattern):
            for column, pixel in enumerate(line):
                if pixel == "#":
                    rect = pygame.Rect(left + column * block, top + row * block, block, block)
                    pygame.draw.rect(self.screen, (22, 14, 18), rect.move(2, 2))
                    pygame.draw.rect(self.screen, (185, 54, 57), rect)
