"""Level 3 configuration for the Drowned Nomad encounter."""

from characters.enemies.drowned_nomad import DrownedNomad
from content.items import TIDEWORN_AMULET_ID
from screens.level_base import LevelBase


class Level3(LevelBase):
    LEVEL_ID = "level3"
    BACKGROUND_PATH = "assets/images/Level3/Level3.png"
    ENEMY_CLASS = DrownedNomad
    REWARD_ITEM_ID = TIDEWORN_AMULET_ID
    REWARD_IMAGE_PATH = "assets/images/Items/Tideworn amulet.png"
