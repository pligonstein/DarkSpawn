"""Turn and outcome logic for a single battle."""


class BattleSession:
    """Runs a basic player-versus-enemy battle.

    Character objects provide their own animation and health methods. This
    class decides when attacks happen and whose turn it is; the screen remains
    responsible for updating and drawing the characters.

    Damage values and the enemy's pause before attacking are configurable so
    level or equipment rules can replace these initial defaults later.
    Times are in milliseconds, matching Pygame's clock values.
    """

    PLAYER_TURN = "player_turn"
    PLAYER_ATTACKING = "player_attacking"
    ENEMY_TURN = "enemy_turn"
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
    ):
        if player_attack_damage < 0 or enemy_attack_damage < 0:
            raise ValueError("Attack damage cannot be negative.")
        if enemy_turn_delay_ms < 0:
            raise ValueError("Enemy turn delay cannot be negative.")

        self.player = player
        self.enemy = enemy
        self.player_profile = player_profile
        self.player_attack_damage = player_attack_damage
        self.enemy_attack_damage = enemy_attack_damage
        self.enemy_turn_delay_ms = enemy_turn_delay_ms

        self.combat_state = "ongoing"
        self.turn_state = self.PLAYER_TURN
        self._enemy_turn_elapsed_ms = 0
        self._player_damage_applied = False

        self._finish_if_needed()

    @property
    def player_can_act(self):
        """Whether the player may currently choose an action."""
        return (
            self.combat_state == "ongoing"
            and self.turn_state == self.PLAYER_TURN
        )

    def player_attack(self):
        """Start the player's basic attack, if it is currently allowed.

        Damage is applied when the player's existing slash animation begins.
        Returns True when the attack was started, otherwise False.
        """
        if not self.player_can_act:
            return False

        if self._finish_if_needed():
            return False

        if getattr(self.player, "is_attacking", False):
            return False

        self.player.start_attack(self.enemy.position)
        if not getattr(self.player, "is_attacking", False):
            return False

        self._player_damage_applied = False
        self.turn_state = self.PLAYER_ATTACKING
        return True

    def update(self, dt):
        """Advance turn timing by ``dt`` milliseconds.

        The screen should update character animations before calling this
        method, so the session can apply damage at the slash and wait for the
        attack animation to finish before giving the enemy its turn.
        """
        if self.combat_state != "ongoing":
            return

        dt = max(0, dt)

        if self.turn_state == self.PLAYER_ATTACKING:
            attack_phase = getattr(self.player, "attack_phase", None)

            if attack_phase == "slash" or not self.player.is_attacking:
                self._apply_player_damage()

            if self._finish_if_needed():
                return

            if not self.player.is_attacking:
                self.turn_state = self.ENEMY_TURN
                self._enemy_turn_elapsed_ms = 0

        elif self.turn_state == self.ENEMY_TURN:
            self._enemy_turn_elapsed_ms += dt

            if self._enemy_turn_elapsed_ms >= self.enemy_turn_delay_ms:
                modifiers = self._combat_modifiers()
                damage = self._scaled_damage(
                    self.enemy_attack_damage,
                    modifiers["damage_taken_multiplier"],
                )
                self.player.take_damage(damage)

                if not self._finish_if_needed():
                    self.turn_state = self.PLAYER_TURN

    def _apply_player_damage(self):
        if self._player_damage_applied:
            return

        modifiers = self._combat_modifiers()
        damage = self._scaled_damage(
            self.player_attack_damage,
            modifiers["attack_multiplier"],
        )
        self.enemy.take_damage(damage)
        self._player_damage_applied = True

    def _combat_modifiers(self):
        if self.player_profile is None:
            return {
                "attack_multiplier": 1.0,
                "damage_taken_multiplier": 1.0,
            }

        return self.player_profile.get_combat_modifiers()

    @staticmethod
    def _scaled_damage(base_damage, multiplier):
        return max(0, int(base_damage * multiplier + 0.5))

    def _finish_if_needed(self):
        """Set the battle outcome when either combatant has run out of HP."""
        if not self.player.is_alive():
            self.combat_state = self.DEFEAT
            self.turn_state = self.DEFEAT
            return True

        if not self.enemy.is_alive():
            self.combat_state = self.VICTORY
            self.turn_state = self.VICTORY
            return True

        return False
