"""Shared turn flow and guard rules for a single battle."""

import random


PLAYER_GUARD_COLOR = (82, 176, 236)
ENEMY_GUARD_COLOR = (190, 112, 225)
DAMAGE_COLOR = (255, 104, 104)
MISSED_GUARD_COLOR = (190, 185, 198)


class BattleSession:
    """Resolve basic attacks, defensive actions, and battle outcomes."""

    PLAYER_TURN = "player_turn"
    PLAYER_ATTACKING = "player_attacking"
    PLAYER_DEFENDING = "player_defending"
    ENEMY_TURN = "enemy_turn"
    ENEMY_ATTACKING = "enemy_attacking"
    ENEMY_DEFENDING = "enemy_defending"
    VICTORY = "victory"
    DEFEAT = "defeat"

    def __init__(
        self,
        player,
        enemy,
        player_attack_damage=10,
        enemy_attack_damage=10,
        enemy_turn_delay_ms=500,
        player_profile=None,
        enemy_defend_chance=0.30,
        player_guard_reduction=0.50,
        enemy_guard_reduction=0.75,
        guard_action_duration_ms=650,
    ):
        if player_attack_damage < 0 or enemy_attack_damage < 0:
            raise ValueError("Attack damage cannot be negative.")
        if enemy_turn_delay_ms < 0 or guard_action_duration_ms < 0:
            raise ValueError("Action timing cannot be negative.")
        if not 0 <= enemy_defend_chance <= 1:
            raise ValueError("Enemy defend chance must be between 0 and 1.")
        if not 0 <= player_guard_reduction <= 1:
            raise ValueError("Player guard reduction must be between 0 and 1.")
        if not 0 <= enemy_guard_reduction <= 1:
            raise ValueError("Enemy guard reduction must be between 0 and 1.")

        self.player = player
        self.enemy = enemy
        self.player_profile = player_profile
        self.player_attack_damage = player_attack_damage
        self.enemy_attack_damage = enemy_attack_damage
        self.enemy_turn_delay_ms = enemy_turn_delay_ms
        self.enemy_defend_chance = enemy_defend_chance
        self.player_guard_reduction = player_guard_reduction
        self.enemy_guard_reduction = enemy_guard_reduction
        self.guard_action_duration_ms = guard_action_duration_ms

        self.player_guarding = False
        self.enemy_guarding = False
        self.popups = []

        self.combat_state = "ongoing"
        self.turn_state = self.PLAYER_TURN
        self._enemy_turn_elapsed_ms = 0
        self._guard_action_elapsed_ms = 0
        self._player_damage_applied = False

        self._finish_if_needed()

    @property
    def player_can_act(self):
        return (
            self.combat_state == "ongoing"
            and self.turn_state == self.PLAYER_TURN
        )

    def player_attack(self):
        """Start the player's existing attack animation."""
        if not self.player_can_act or self._finish_if_needed():
            return False
        if getattr(self.player, "is_attacking", False):
            return False

        self.player.start_attack(self.enemy.position)
        if not getattr(self.player, "is_attacking", False):
            return False

        self._player_damage_applied = False
        self.turn_state = self.PLAYER_ATTACKING
        return True

    def player_defend(self):
        """Spend the player's turn raising a guard against the next action."""
        if not self.player_can_act or self._finish_if_needed():
            return False

        self.player_guarding = True
        self._add_popup(
            self.player,
            "DEFEND",
            PLAYER_GUARD_COLOR,
            kind="status",
        )

        # Choosing a non-attacking action uses up the wizard's guard window.
        if self.enemy_guarding:
            self.enemy_guarding = False
            self._add_popup(
                self.enemy,
                "GUARD MISSED",
                MISSED_GUARD_COLOR,
                kind="status",
            )

        self._guard_action_elapsed_ms = 0
        self.turn_state = self.PLAYER_DEFENDING
        return True

    def update(self, dt):
        """Advance turn timing, defense poses, attacks, and floating popups."""
        dt = max(0, dt)
        self._update_popups(dt)

        if self.combat_state != "ongoing":
            return

        if self.turn_state == self.PLAYER_ATTACKING:
            attack_phase = getattr(self.player, "attack_phase", None)

            if attack_phase == "slash" or not self.player.is_attacking:
                self._apply_player_damage()

            if self._finish_if_needed():
                return

            if not self.player.is_attacking:
                self.turn_state = self.ENEMY_TURN
                self._enemy_turn_elapsed_ms = 0

        elif self.turn_state == self.PLAYER_DEFENDING:
            self._guard_action_elapsed_ms += dt
            if self._guard_action_elapsed_ms >= self.guard_action_duration_ms:
                self.turn_state = self.ENEMY_TURN
                self._enemy_turn_elapsed_ms = 0

        elif self.turn_state == self.ENEMY_TURN:
            self._enemy_turn_elapsed_ms += dt

            if self._enemy_turn_elapsed_ms >= self.enemy_turn_delay_ms:
                self._choose_enemy_action()

        elif self.turn_state == self.ENEMY_ATTACKING:
            if not getattr(self.enemy, "is_attacking", False):
                if not self._finish_if_needed():
                    self.turn_state = self.PLAYER_TURN

        elif self.turn_state == self.ENEMY_DEFENDING:
            self._guard_action_elapsed_ms += dt
            if self._guard_action_elapsed_ms >= self.guard_action_duration_ms:
                if not self._finish_if_needed():
                    self.turn_state = self.PLAYER_TURN

    def _choose_enemy_action(self):
        """Choose the wizard's action for this turn."""
        if random.random() < self.enemy_defend_chance:
            self.enemy_guarding = True
            self._add_popup(
                self.enemy,
                "DEFEND",
                ENEMY_GUARD_COLOR,
                kind="status",
            )

            # The wizard's non-attacking action uses up the player's guard.
            if self.player_guarding:
                self.player_guarding = False
                self._add_popup(
                    self.player,
                    "GUARD MISSED",
                    MISSED_GUARD_COLOR,
                    kind="status",
                )

            self._guard_action_elapsed_ms = 0
            self.turn_state = self.ENEMY_DEFENDING
            return

        self._begin_enemy_attack()

    def _begin_enemy_attack(self):
        start_attack = getattr(self.enemy, "start_attack", None)
        attack_started = callable(start_attack) and start_attack()

        modifiers = self._combat_modifiers()
        unguarded_damage = self._scaled_damage(
            self.enemy_attack_damage,
            modifiers["damage_taken_multiplier"],
        )
        damage = unguarded_damage
        color = DAMAGE_COLOR

        if self.player_guarding:
            damage = self._scaled_damage(
                unguarded_damage,
                1 - self.player_guard_reduction,
            )
            self.player_guarding = False
            color = PLAYER_GUARD_COLOR

        self.player.take_damage(damage)
        self._add_popup(self.player, f"-{damage}", color, kind="damage")

        if self._finish_if_needed():
            return

        if attack_started and getattr(self.enemy, "is_attacking", False):
            self.turn_state = self.ENEMY_ATTACKING
        else:
            self.turn_state = self.PLAYER_TURN

    def _apply_player_damage(self):
        if self._player_damage_applied:
            return

        modifiers = self._combat_modifiers()
        unguarded_damage = self._scaled_damage(
            self.player_attack_damage,
            modifiers["attack_multiplier"],
        )
        damage = unguarded_damage
        color = DAMAGE_COLOR

        if self.enemy_guarding:
            damage = self._scaled_damage(
                unguarded_damage,
                1 - self.enemy_guard_reduction,
            )
            self.enemy_guarding = False
            color = ENEMY_GUARD_COLOR

        self.enemy.take_damage(damage)
        self._add_popup(self.enemy, f"-{damage}", color, kind="damage")
        self._player_damage_applied = True

    def _combat_modifiers(self):
        if self.player_profile is None:
            return {
                "attack_multiplier": 1.0,
                "damage_taken_multiplier": 1.0,
            }

        return self.player_profile.get_combat_modifiers()

    def _add_popup(self, actor, text, color, kind):
        frames = getattr(actor, "idle_frames", [])
        frame = frames[getattr(actor, "current_frame", 0)] if frames else None
        frame_width = frame.get_width() if frame else 0
        frame_height = frame.get_height() if frame else 500
        direction = 1 if actor is self.player else -1
        popup_x = float(actor.position.x) + direction * (frame_width / 2 + 38)
        popup_y = float(actor.position.y) - frame_height * 0.58
        if text == "DEFEND":
            popup_y -= 70

        self.popups.append({
            "text": text,
            "x": popup_x,
            "y": popup_y,
            "actor_is_player": actor is self.player,
            "color": color,
            "kind": kind,
            "elapsed_ms": 0,
            "duration_ms": 950,
        })

    def _update_popups(self, dt):
        for popup in self.popups:
            popup["elapsed_ms"] += dt

        self.popups = [
            popup
            for popup in self.popups
            if popup["elapsed_ms"] < popup["duration_ms"]
        ]

    @staticmethod
    def _scaled_damage(base_damage, multiplier):
        return max(0, int(base_damage * multiplier + 0.5))

    def _finish_if_needed(self):
        if not self.player.is_alive():
            self.combat_state = self.DEFEAT
            self.turn_state = self.DEFEAT
            return True

        if not self.enemy.is_alive():
            self.combat_state = self.VICTORY
            self.turn_state = self.VICTORY
            return True

        return False