"""Level 1 configuration: Wizard encounter and Witchmarked Dagger reward."""

from characters.enemies.wizard import Wizard
from content.items import WITCHMARKED_DAGGER_ID
from screens.level_base import LevelBase


class Level1(LevelBase):
    LEVEL_ID = "level1"
    BACKGROUND_PATH = "assets/images/Level1/level1.png"
    ENEMY_CLASS = Wizard
    REWARD_ITEM_ID = WITCHMARKED_DAGGER_ID
    REWARD_IMAGE_PATH = "assets/images/Items/Witchmarked dagger.png"
