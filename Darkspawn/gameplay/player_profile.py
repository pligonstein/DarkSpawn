"""Player-owned inventory and currently equipped items."""

from content.items import (
    AMULET_SLOT,
    DEFAULT_AMULET_ID,
    DEFAULT_DAGGER_ID,
    EQUIPMENT_SLOTS,
    ITEMS,
    WEAPON_SLOT,
)


class PlayerProfile:
    """Stores the player's owned equipment and current loadout."""

    def __init__(self):
        self.inventory = {
            DEFAULT_DAGGER_ID,
            DEFAULT_AMULET_ID,
        }
        self.loadout = {
            WEAPON_SLOT: DEFAULT_DAGGER_ID,
            AMULET_SLOT: DEFAULT_AMULET_ID,
        }

    def add_item(self, item_id):
        """Add a known item to the inventory. Returns False for unknown IDs."""
        if item_id not in ITEMS:
            return False

        self.inventory.add(item_id)
        return True

    def has_item(self, item_id):
        """Return whether the player owns the given item."""
        return item_id in self.inventory

    def equip(self, item_id):
        """Equip an owned item in the slot defined by its item data."""
        item = ITEMS.get(item_id)
        if item is None or item_id not in self.inventory:
            return False

        self.loadout[item.slot] = item_id
        return True

    def unequip(self, slot):
        """Clear an equipment slot. Returns False for an unknown slot."""
        if slot not in EQUIPMENT_SLOTS:
            return False

        self.loadout[slot] = None
        return True

    def get_equipped_item(self, slot):
        """Return the equipped item definition, or None if the slot is empty."""
        if slot not in EQUIPMENT_SLOTS:
            raise ValueError(f"Unknown equipment slot: {slot}")

        return ITEMS.get(self.loadout.get(slot))

    def get_inventory_items(self, slot=None):
        """Return owned item definitions, optionally filtered by equipment slot."""
        if slot is not None and slot not in EQUIPMENT_SLOTS:
            raise ValueError(f"Unknown equipment slot: {slot}")

        items = [
            ITEMS[item_id]
            for item_id in self.inventory
            if item_id in ITEMS
            and (slot is None or ITEMS[item_id].slot == slot)
        ]
        return sorted(items, key=lambda item: item.name.casefold())

    def get_combat_modifiers(self):
        """Resolve the current loadout into values used by battle logic."""
        weapon = self.get_equipped_item(WEAPON_SLOT)
        amulet = self.get_equipped_item(AMULET_SLOT)

        return {
            "attack_multiplier": (
                weapon.attack_multiplier if weapon is not None else 1.0
            ),
            "special_damage_multiplier": (
                weapon.special_damage_multiplier if weapon is not None else 1.0
            ),
            "special_focus_required_multiplier": (
                weapon.special_focus_required_multiplier
                if weapon is not None
                else 1.0
            ),
            "damage_taken_multiplier": (
                amulet.damage_taken_multiplier if amulet is not None else 1.0
            ),
            "focus_cap_multiplier": (
                amulet.focus_cap_multiplier if amulet is not None else 1.0
            ),
            "focus_cap_bonus": amulet.focus_cap_bonus if amulet is not None else 0,
            "focus_gain_multiplier": amulet.focus_gain_multiplier if amulet is not None else 1.0,
            "guard_strength_multiplier": amulet.guard_strength_multiplier if amulet is not None else 1.0,
            "health_bonus": amulet.health_bonus if amulet is not None else 0,
        }
