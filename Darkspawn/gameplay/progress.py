"""Small JSON save for completed levels and unlocked rewards."""

import json
from pathlib import Path


class ProgressStore:
    def __init__(self, path="save/progress.json"):
        self.path = Path(path)
        self.data = {"completed_levels": [], "unlocked_items": [], "loadout": {"weapon": "default_dagger", "amulet": "default_amulet"}}
        if self.path.exists():
            try:
                self.data.update(json.loads(self.path.read_text(encoding="utf-8")))
            except (OSError, json.JSONDecodeError):
                pass
        self.data.setdefault("completed_levels", [])
        self.data.setdefault("unlocked_items", [])
        self.data.setdefault("loadout", {"weapon": "default_dagger", "amulet": "default_amulet"})
        self._save()

    def is_level_complete(self, level_id):
        return level_id in self.data["completed_levels"]

    def complete_level(self, level_id, reward_item_id=None):
        if level_id not in self.data["completed_levels"]:
            self.data["completed_levels"].append(level_id)
        if reward_item_id and reward_item_id not in self.data["unlocked_items"]:
            self.data["unlocked_items"].append(reward_item_id)
        self._save()

    def reset(self):
        """Start a fresh save with no completed levels or unlocked rewards."""
        self.data = {"completed_levels": [], "unlocked_items": [], "loadout": {"weapon": "default_dagger", "amulet": "default_amulet"}}
        self._save()

    def save_loadout(self, profile):
        self.data["loadout"] = dict(profile.loadout)
        self._save()

    def _save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
