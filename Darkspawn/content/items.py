"""Definitions for equipment available in the game."""

from dataclasses import dataclass


WEAPON_SLOT = "weapon"
AMULET_SLOT = "amulet"
EQUIPMENT_SLOTS = frozenset({WEAPON_SLOT, AMULET_SLOT})


@dataclass(frozen=True)
class ItemDefinition:
    """Static properties for one equippable item."""

    item_id: str
    name: str
    slot: str
    attack_multiplier: float = 1.0
    damage_taken_multiplier: float = 1.0
    special_damage_multiplier: float = 1.0
    special_focus_required_multiplier: float = 1.0
    focus_cap_multiplier: float = 1.0
    description: str = ""

    def __post_init__(self):
        if self.slot not in EQUIPMENT_SLOTS:
            raise ValueError(f"Unknown equipment slot: {self.slot}")
        if self.attack_multiplier < 0:
            raise ValueError("Attack multiplier cannot be negative.")
        if self.damage_taken_multiplier < 0:
            raise ValueError("Damage-taken multiplier cannot be negative.")
        if self.special_damage_multiplier < 0:
            raise ValueError("Special damage multiplier cannot be negative.")
        if self.special_focus_required_multiplier <= 0:
            raise ValueError("Special Focus requirement multiplier must be positive.")
        if self.focus_cap_multiplier <= 0:
            raise ValueError("Focus cap multiplier must be positive.")


DEFAULT_DAGGER_ID = "default_dagger"
DEFAULT_AMULET_ID = "default_amulet"

DEFAULT_DAGGER = ItemDefinition(
    item_id=DEFAULT_DAGGER_ID,
    name="Default Dagger",
    slot=WEAPON_SLOT,
    attack_multiplier=1.0,
    special_damage_multiplier=1.0,
    special_focus_required_multiplier=1.0,
    description="A basic dagger with no combat modifiers.",
)

DEFAULT_AMULET = ItemDefinition(
    item_id=DEFAULT_AMULET_ID,
    name="Default Amulet",
    slot=AMULET_SLOT,
    damage_taken_multiplier=1.0,
    focus_cap_multiplier=1.0,
    description="A basic amulet with no combat modifiers.",
)

ITEMS = {
    DEFAULT_DAGGER.item_id: DEFAULT_DAGGER,
    DEFAULT_AMULET.item_id: DEFAULT_AMULET,
}