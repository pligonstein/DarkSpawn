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
    focus_gain_multiplier: float = 1.0
    guard_strength_multiplier: float = 1.0
    health_bonus: int = 0
    focus_cap_bonus: int = 0
    attack_frame_path: str = "assets/images/Main_character/Dagger_slash.png"
    teleport_distance: int = 600
    special_teleport_lift: int = 0
    special_attack_frame_path: str = "assets/images/Main_character/Special_attack.png"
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
        if self.focus_gain_multiplier <= 0 or self.guard_strength_multiplier <= 0:
            raise ValueError("Amulet combat multipliers must be positive.")


DEFAULT_DAGGER_ID = "default_dagger"
DEFAULT_AMULET_ID = "default_amulet"
KNIGHTS_CHARM_ID = "knights_charm"
TIDEWORN_AMULET_ID = "tideworn_amulet"
WITCHMARKED_DAGGER_ID = "witchmarked_dagger"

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

WITCHMARKED_DAGGER = ItemDefinition(
    item_id=WITCHMARKED_DAGGER_ID,
    name="Witchmarked Dagger",
    slot=WEAPON_SLOT,
    attack_multiplier=0.8,
    special_damage_multiplier=1.75,
    special_focus_required_multiplier=100 / 75,
    attack_frame_path="assets/images/Main_character/WitchmarkedDagger_slash.png",
    teleport_distance=500,
    special_teleport_lift=300,
    special_attack_frame_path="assets/images/Main_character/WitchmarkedDagger_special.png",
    description="A wizard's cursed dagger. Weaker basic attacks build toward a devastating critical strike.",
)

KNIGHTS_CHARM = ItemDefinition(
    item_id=KNIGHTS_CHARM_ID,
    name="Knight's Charm",
    slot=AMULET_SLOT,
    health_bonus=25,
    focus_cap_bonus=25,
    description="An old charm that raises maximum health and Focus capacity.",
)

TIDEWORN_AMULET = ItemDefinition(
    item_id=TIDEWORN_AMULET_ID,
    name="Tideworn Amulet",
    slot=AMULET_SLOT,
    focus_gain_multiplier=1.3,
    guard_strength_multiplier=1.35,
    description="A water-worn charm that strengthens guards and helps Focus build faster.",
)

ITEMS = {
    DEFAULT_DAGGER.item_id: DEFAULT_DAGGER,
    DEFAULT_AMULET.item_id: DEFAULT_AMULET,
    WITCHMARKED_DAGGER.item_id: WITCHMARKED_DAGGER,
    KNIGHTS_CHARM.item_id: KNIGHTS_CHARM,
    TIDEWORN_AMULET.item_id: TIDEWORN_AMULET,
}
