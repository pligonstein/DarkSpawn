
import pygame

from screens.main_menu import MainMenu
from screens.map import MapScreen
from screens.level1 import Level1
from screens.level2 import Level2
from screens.level3 import Level3
from screens.armory import ArmoryScreen
from gameplay.player_profile import PlayerProfile
from gameplay.progress import ProgressStore

pygame.init()

MUSIC_END_EVENT = pygame.USEREVENT + 1
MUSIC_SCREENS = {"menu", "map", "armory"}
music_enabled = False
try:
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    pygame.mixer.music.load("assets/soundtrack/Darkspawn theme.mpeg")
    pygame.mixer.music.set_endevent(MUSIC_END_EVENT)
    pygame.mixer.music.play(loops=0, start=0.0)
    music_enabled = True
except pygame.error as error:
    print(f"Soundtrack disabled: {error}")
music_paused_for_level = False

# --------------------------------------------------
# WINDOW
# --------------------------------------------------

display_info = pygame.display.Info()

WIDTH = display_info.current_w
HEIGHT = display_info.current_h

screen = pygame.display.set_mode(
    (0, 0),
    pygame.FULLSCREEN
)

pygame.display.set_caption("Darkspawn")

clock = pygame.time.Clock()


# --------------------------------------------------
# SCREENS
# --------------------------------------------------

main_menu = MainMenu(screen)
progress = ProgressStore()
map_screen = MapScreen(screen, progress)
player_profile = PlayerProfile()
for item_id in progress.data.get("unlocked_items", []):
    player_profile.add_item(item_id)
for slot, item_id in progress.data.get("loadout", {}).items():
    if item_id:
        player_profile.equip(item_id)
level1 = Level1(screen, player_profile, progress)
level2 = Level2(screen, player_profile, progress)
level3 = Level3(screen, player_profile, progress)
armory = None

current_screen = "menu"

# --------------------------------------------------
# TRANSITION
# --------------------------------------------------

transition_alpha = 0
transition_speed = 8

transition_direction = 0
pending_screen = None

transition_surface = pygame.Surface(
    (WIDTH, HEIGHT)
)

transition_surface.fill((0, 0, 0))


def start_transition(target):

    global pending_screen
    global transition_direction

    # Start fading to black
    pending_screen = target
    transition_direction = 1


# --------------------------------------------------
# MAIN LOOP
# --------------------------------------------------

running = True

while running:

    # --------------------------------------------------
    # EVENTS
    # --------------------------------------------------

    for event in pygame.event.get():

        if music_enabled and event.type == MUSIC_END_EVENT:
            if current_screen in MUSIC_SCREENS:
                pygame.mixer.music.play(loops=0, start=10.0)
            continue

        if event.type == pygame.QUIT:

            running = False

        # Ignore screen actions while transitioning
        if transition_direction != 0:

            continue

        # ----------------------------------------------
        # MAIN MENU
        # ----------------------------------------------

        if current_screen == "menu":

            action = main_menu.handle_event(event)

            if action == "new_game":
                progress.reset()
                player_profile = PlayerProfile()
                level1 = Level1(screen, player_profile, progress)
                level2 = Level2(screen, player_profile, progress)
                level3 = Level3(screen, player_profile, progress)
                start_transition("map")

            elif action == "continue":

                start_transition("map")

            elif action == "quit":

                running = False

        # ----------------------------------------------
        # MAP
        # ----------------------------------------------

        elif current_screen == "map":

            action = map_screen.handle_event(event)

            if action == "menu":

                start_transition("menu")

            elif action == "encounter":
                level1 = Level1(screen, player_profile, progress)
                start_transition("level1")
            elif action == "level2":
                level2 = Level2(screen, player_profile, progress)
                start_transition("level2")
            elif action == "level3":
                level3 = Level3(screen, player_profile, progress)
                start_transition("level3")
            elif action == "armory":
                armory = ArmoryScreen(screen, player_profile, progress)
                start_transition("armory")

        # ----------------------------------------------
        # LEVEL 1
        # ----------------------------------------------

        elif current_screen == "level1":

            action = level1.handle_event(event)

            if action == "map":

                start_transition("map")

        elif current_screen == "level2":
            action = level2.handle_event(event)
            if action == "map":
                start_transition("map")

        elif current_screen == "level3":
            action = level3.handle_event(event)
            if action == "map":
                start_transition("map")

        elif current_screen == "armory":
            action = armory.handle_event(event)
            if action == "map":
                start_transition("map")

    # --------------------------------------------------
    # TIME
    # --------------------------------------------------

    dt = clock.tick(60)


    # --------------------------------------------------
    # LEVEL UPDATE
    # --------------------------------------------------

    if current_screen == "level1":

        level1.update(dt)
    elif current_screen == "level2":
        level2.update(dt)
    elif current_screen == "level3":
        level3.update(dt)

    # --------------------------------------------------
    # TRANSITION UPDATE
    # --------------------------------------------------

    if transition_direction == 1:

        # Fade to black
        transition_alpha += transition_speed

        if transition_alpha >= 255:

            transition_alpha = 255

            # Switch screen while completely black
            current_screen = pending_screen

            if music_enabled and current_screen in MUSIC_SCREENS and music_paused_for_level:
                pygame.mixer.music.unpause()
                music_paused_for_level = False
            elif music_enabled and current_screen not in MUSIC_SCREENS and not music_paused_for_level:
                pygame.mixer.music.pause()
                music_paused_for_level = True

            pending_screen = None

            # Begin fading from black
            transition_direction = -1

    elif transition_direction == -1:

        # Fade from black
        transition_alpha -= transition_speed

        if transition_alpha <= 0:

            transition_alpha = 0

            transition_direction = 0

    # --------------------------------------------------
    # DRAW
    # --------------------------------------------------

    if current_screen == "menu":

        main_menu.draw()

    elif current_screen == "map":

        map_screen.draw()

    elif current_screen == "level1":

        level1.draw()
    elif current_screen == "level2":
        level2.draw()
    elif current_screen == "level3":
        level3.draw()
    elif current_screen == "armory":
        armory.draw()

    # --------------------------------------------------
    # TRANSITION DRAW
    # --------------------------------------------------

    if transition_alpha > 0:

        transition_surface.set_alpha(
            transition_alpha
        )

        screen.blit(
            transition_surface,
            (0, 0)
        )

    # --------------------------------------------------
    # UPDATE DISPLAY
    # --------------------------------------------------

    pygame.display.flip()

# --------------------------------------------------
# EXIT
# --------------------------------------------------

pygame.quit()
