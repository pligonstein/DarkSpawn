"""Level 2 configuration: Dead Knight encounter and Knight's Charm reward."""

from characters.enemies.dead_knight import DeadKnight
from content.items import KNIGHTS_CHARM_ID
from screens.level_base import LevelBase


class Level2(LevelBase):
    LEVEL_ID = "level2"
    BACKGROUND_PATH = "assets/images/Level2/Level2.png"
    ENEMY_CLASS = DeadKnight
    REWARD_ITEM_ID = KNIGHTS_CHARM_ID
    REWARD_IMAGE_PATH = "assets/images/Items/Knight's charm.png"
