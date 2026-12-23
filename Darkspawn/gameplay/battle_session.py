"""Shared turn, Focus, special attack, and guard rules for a battle."""

PLAYER_GUARD_COLOR = (82, 176, 236)
ENEMY_GUARD_COLOR = (190, 112, 225)
DAMAGE_COLOR = (255, 104, 104)
MISSED_GUARD_COLOR = (190, 185, 198)
PLAYER_SPECIAL_COLOR = (255, 216, 120)
ENEMY_SPECIAL_COLOR = (255, 170, 105)

DEFAULT_FOCUS_CAP = 100
DEFAULT_SPECIAL_FOCUS_REQUIRED = 75
DEFAULT_SPECIAL_ATTACK_DAMAGE = 20
DEFAULT_FOCUS_GAIN_ON_ATTACK = 25
DEFAULT_FOCUS_GAIN_ON_SUCCESSFUL_GUARD = 15


class BattleSession:
    """Resolve actions, Focus gains, special attacks, and battle outcomes."""

    PLAYER_TURN = "player_turn"
    PLAYER_ATTACKING = "player_attacking"
    PLAYER_DEFENDING = "player_defending"
    ENEMY_TURN = "enemy_turn"
    ENEMY_ACTION_PENDING = "enemy_action_pending"
    ENEMY_ATTACKING = "enemy_attacking"
    ENEMY_DEFENDING = "enemy_defending"
    ENEMY_HEALING = "enemy_healing"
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
        player_guard_reduction=0.50,
        enemy_guard_reduction=0.75,
        guard_action_duration_ms=650,
        focus_gain_on_attack=DEFAULT_FOCUS_GAIN_ON_ATTACK,
        focus_gain_on_successful_guard=DEFAULT_FOCUS_GAIN_ON_SUCCESSFUL_GUARD,
    ):
        if player_attack_damage < 0 or enemy_attack_damage < 0:
            raise ValueError("Attack damage cannot be negative.")
        if enemy_turn_delay_ms < 0 or guard_action_duration_ms < 0:
            raise ValueError("Action timing cannot be negative.")
        if not 0 <= player_guard_reduction <= 1:
            raise ValueError("Player guard reduction must be between 0 and 1.")
        if not 0 <= enemy_guard_reduction <= 1:
            raise ValueError("Enemy guard reduction must be between 0 and 1.")
        if focus_gain_on_attack < 0 or focus_gain_on_successful_guard < 0:
            raise ValueError("Focus gains cannot be negative.")

        self.player = player
        self.enemy = enemy
        self.player_profile = player_profile
        self.player_attack_damage = player_attack_damage
        self.enemy_attack_damage = enemy_attack_damage
        self.enemy_turn_delay_ms = enemy_turn_delay_ms
        self.player_guard_reduction = player_guard_reduction
        self.enemy_guard_reduction = enemy_guard_reduction
        self.guard_action_duration_ms = guard_action_duration_ms
        self.focus_gain_on_attack = focus_gain_on_attack
        self.focus_gain_on_successful_guard = focus_gain_on_successful_guard

        modifiers = self._combat_modifiers()
        self.player_focus_cap = self._scaled_focus(
            DEFAULT_FOCUS_CAP,
            modifiers["focus_cap_multiplier"],
        ) + modifiers.get("focus_cap_bonus", 0)
        self.player_special_focus_required = self._scaled_focus(
            DEFAULT_SPECIAL_FOCUS_REQUIRED,
            modifiers["special_focus_required_multiplier"],
        )
        self.player_special_damage = self._scaled_damage(
            DEFAULT_SPECIAL_ATTACK_DAMAGE,
            modifiers["special_damage_multiplier"],
        )
        self.player_focus = 0

        self.enemy_focus_cap = max(
            1,
            int(getattr(enemy, "focus_cap", DEFAULT_FOCUS_CAP)),
        )
        self.enemy_special_focus_required = max(
            1,
            int(getattr(
                enemy,
                "special_focus_required",
                DEFAULT_SPECIAL_FOCUS_REQUIRED,
            )),
        )
        self.enemy_focus = 0

        self.player_guarding = False
        self.enemy_guarding = False
        self.popups = []

        self.combat_state = "ongoing"
        self.turn_state = self.PLAYER_TURN
        self._enemy_turn_elapsed_ms = 0
        self._guard_action_elapsed_ms = 0
        self._player_damage_applied = False
        self._player_attack_is_special = False

        self._finish_if_needed()

    @property
    def player_can_act(self):
        return (
            self.combat_state == "ongoing"
            and self.turn_state == self.PLAYER_TURN
        )

    @property
    def player_special_ready(self):
        return self.player_focus >= self.player_special_focus_required

    @property
    def player_can_use_special(self):
        return self.player_can_act and self.player_special_ready

    @property
    def enemy_special_ready(self):
        return self.enemy_focus >= self.enemy_special_focus_required

    def player_attack(self):
        """Start the player's normal attack, if it is currently allowed."""
        return self._start_player_attack(is_special=False)

    def player_special(self):
        """Spend the weapon's Focus cost and start its special attack."""
        if not self.player_special_ready:
            return False
        return self._start_player_attack(is_special=True)

    def _start_player_attack(self, is_special):
        if not self.player_can_act or self._finish_if_needed():
            return False
        if getattr(self.player, "is_attacking", False):
            return False
        if is_special and self.player_focus < self.player_special_focus_required:
            return False

        self.player.start_attack(
            self.enemy.position,
            is_special=is_special,
        )
        if not getattr(self.player, "is_attacking", False):
            return False

        self._player_damage_applied = False
        self._player_attack_is_special = is_special
        self.turn_state = self.PLAYER_ATTACKING
        return True

    def player_defend(self):
        """Spend the player's turn guarding against the enemy's next action."""
        if not self.player_can_act or self._finish_if_needed():
            return False

        self.player_guarding = True
        self._add_popup(
            self.player,
            "DEFEND",
            PLAYER_GUARD_COLOR,
            kind="status",
        )

        # A non-attacking player action expires the Wizard's guard window.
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
        """Advance turns, attack animations, guard poses, and popups."""
        dt = max(0, dt)
        self._update_popups(dt)

        if self.combat_state != "ongoing":
            return

        if self.turn_state == self.PLAYER_ATTACKING:
            attack_phase = getattr(self.player, "attack_phase", None)

            if attack_phase in ("slash", "special_slash") or not self.player.is_attacking:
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
                self.turn_state = self.ENEMY_ACTION_PENDING

        elif self.turn_state == self.ENEMY_ATTACKING:
            if not getattr(self.enemy, "is_attacking", False):
                if not self._finish_if_needed():
                    self.turn_state = self.PLAYER_TURN

        elif self.turn_state == self.ENEMY_DEFENDING:
            self._guard_action_elapsed_ms += dt
            if self._guard_action_elapsed_ms >= self.guard_action_duration_ms:
                if not self._finish_if_needed():
                    self.turn_state = self.PLAYER_TURN

    def enemy_attack(self, special=False):
        if self.turn_state != self.ENEMY_ACTION_PENDING:
            return False
        self._begin_enemy_attack(is_special=special)
        return True

    def enemy_defend(self):
        if self.turn_state != self.ENEMY_ACTION_PENDING:
            return False
        self.enemy_guarding = True
        self._add_popup(self.enemy, "DEFEND", ENEMY_GUARD_COLOR, kind="status")
        if self.player_guarding:
            self.player_guarding = False
            self._add_popup(self.player, "GUARD MISSED", MISSED_GUARD_COLOR, kind="status")
        self._guard_action_elapsed_ms = 0
        self.turn_state = self.ENEMY_DEFENDING
        return True

    def enemy_healed(self, amount):
        if self.turn_state != self.ENEMY_ACTION_PENDING:
            return False
        self.enemy_focus = max(0, self.enemy_focus - self.enemy_special_focus_required)
        self._add_popup(self.enemy, f"HEAL +{amount}", (112, 225, 125), kind="heal")
        # Healing does not hit the Wizard's guard, so this action wastes it.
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
        return True

    def _begin_enemy_attack(self, is_special=False):
        start_attack = getattr(self.enemy, "start_attack", None)
        if callable(start_attack):
            try:
                attack_started = start_attack(
                    is_special=is_special,
                    target_position=self.player.position,
                )
            except TypeError:
                try:
                    attack_started = start_attack(is_special=is_special)
                except TypeError:
                    attack_started = start_attack()
        else:
            attack_started = False

        modifiers = self._combat_modifiers()
        base_damage = (
            getattr(self.enemy, "special_attack_damage", self.enemy_attack_damage)
            if is_special
            else self.enemy_attack_damage
        )
        unguarded_damage = self._scaled_damage(
            base_damage,
            modifiers["damage_taken_multiplier"],
        )
        damage = unguarded_damage
        color = DAMAGE_COLOR
        successful_guard = False

        if self.player_guarding:
            guard_reduction = min(
                1.0,
                self.player_guard_reduction * modifiers["guard_strength_multiplier"],
            )
            damage = self._scaled_damage(
                unguarded_damage,
                1 - guard_reduction,
            )
            successful_guard = damage < unguarded_damage
            self.player_guarding = False
            color = PLAYER_GUARD_COLOR

        if is_special:
            self.enemy_focus = max(
                0,
                self.enemy_focus - self.enemy_special_focus_required,
            )
            self._add_popup(
                self.player,
                "CRITICAL",
                ENEMY_SPECIAL_COLOR,
                kind="status",
            )
        else:
            self._gain_enemy_focus(self.focus_gain_on_attack)

        if successful_guard:
            self._gain_player_focus(self._scaled_damage(
                self.focus_gain_on_successful_guard,
                modifiers["focus_gain_multiplier"],
            ))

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
        if self._player_attack_is_special:
            unguarded_damage = self.player_special_damage
        else:
            unguarded_damage = self._scaled_damage(
                self.player_attack_damage,
                modifiers["attack_multiplier"],
            )

        damage = unguarded_damage
        color = DAMAGE_COLOR
        successful_guard = False

        if self.enemy_guarding:
            damage = self._scaled_damage(
                unguarded_damage,
                1 - self.enemy_guard_reduction,
            )
            successful_guard = damage < unguarded_damage
            self.enemy_guarding = False
            color = ENEMY_GUARD_COLOR

        if self._player_attack_is_special:
            self.player_focus = max(
                0,
                self.player_focus - self.player_special_focus_required,
            )
            self._add_popup(
                self.enemy,
                "SPECIAL",
                PLAYER_SPECIAL_COLOR,
                kind="status",
            )
        else:
            self._gain_player_focus(self._scaled_damage(
                self.focus_gain_on_attack,
                modifiers["focus_gain_multiplier"],
            ))

        if successful_guard:
            self._gain_enemy_focus(self.focus_gain_on_successful_guard)

        self.enemy.take_damage(damage)
        self._add_popup(self.enemy, f"-{damage}", color, kind="damage")
        self._player_damage_applied = True

    def _gain_player_focus(self, amount):
        self.player_focus = min(
            self.player_focus_cap,
            self.player_focus + amount,
        )

    def _gain_enemy_focus(self, amount):
        self.enemy_focus = min(
            self.enemy_focus_cap,
            self.enemy_focus + amount,
        )

    def _combat_modifiers(self):
        defaults = {
            "attack_multiplier": 1.0,
            "damage_taken_multiplier": 1.0,
            "special_damage_multiplier": 1.0,
            "special_focus_required_multiplier": 1.0,
            "focus_cap_multiplier": 1.0,
            "focus_gain_multiplier": 1.0,
            "guard_strength_multiplier": 1.0,
        }
        if self.player_profile is None:
            return defaults

        defaults.update(self.player_profile.get_combat_modifiers())
        return defaults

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
        elif text == "CRITICAL":
            popup_y -= 48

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

    @staticmethod
    def _scaled_focus(base_focus, multiplier):
        return max(1, int(base_focus * multiplier + 0.5))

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
