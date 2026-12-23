"""Shared reward granting for completed levels."""


class RewardService:
    @staticmethod
    def grant(level_id, reward_item_id, player_profile, progress):
        if reward_item_id:
            player_profile.add_item(reward_item_id)
        if progress is not None:
            progress.complete_level(level_id, reward_item_id)
