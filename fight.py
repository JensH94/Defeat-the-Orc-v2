from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

from classes import Entity, Skill, Spell
from display import show_effect_tick, show_heal, show_status
from print_style import slow_input, slow_print

RAGE_HIT_FACTOR = 0.2
RAGE_TICK_FACTOR = 0.1
CRIT_HIT_FACTOR = 2
MANA_REGEN_RANGE = (0.1, 0.15)
REDUCTION_CAP = 60


class Action(Enum):
    ATTACK = "Attack"
    SKILLS = "Skills"
    SPELLS = "Spells"
    RUN = "Run"
    STATUS = "Status"


class FightResult(Enum):
    VICTORY = "Victory"
    DEFEAT = "Defeat"
    RUN = "Run"


@dataclass
class TurnChoice:
    action: Action
    ability: Skill | Spell | None
    target: Entity


def key_base_init(entity: Entity) -> int:
    return entity.base_initiative


def roll_chance(chance: int) -> bool:
    return random.randint(1, 100) <= chance


def roll_range(value_range: tuple[float, float]) -> float:
    low, high = value_range
    return random.uniform(low, high)


def calculate_damage(
    damage: float, outgoing_mod: int = 0, incoming_mod: int = 0, is_crit: bool = False
) -> int:
    damage = damage * (1 + outgoing_mod / 100)
    if is_crit:
        damage = damage * CRIT_HIT_FACTOR
    damage = damage * (1 + incoming_mod / 100)
    return round(damage)


def apply_reduction(damage: float, target: Entity, damage_type: str) -> int:
    if damage_type == "physical":
        stat_name = "armor"
    elif damage_type == "magical":
        stat_name = "magic_resistance"
    else:
        return round(damage)

    reduction = target.get_stat(stat_name)
    reduction = min(REDUCTION_CAP, reduction)
    return round(damage * (1 - reduction / 100))


class Fight:
    def __init__(self, player_group, enemy_group) -> None:
        self.player_group: list = player_group
        self.enemy_group: list = enemy_group
        self.turn_order: list[Entity] = []
        self.rounds: int = 1
        self.initiative_list()

    def __repr__(self) -> str:
        return (
            f"\n| Player Group : {self.player_group} \n"
            f"| Enemy Group : {self.enemy_group} \n"
            f"| Turn Order : {self.turn_order} \n"
            f"| Rounds : {self.rounds}"
        )

    def initiative_list(self) -> None:
        init_list = self.player_group + self.enemy_group
        random.shuffle(init_list)
        self.turn_order = sorted(init_list, key=key_base_init, reverse=True)

    def health_check(self, entity_group: list[Entity]) -> bool:
        return any(entity.is_alive() for entity in entity_group)

    def announce_fight(self) -> None:
        palyer_names = ",".join(entity.name for entity in self.player_group)
        enemy_names = ",".join(entity.name for entity in self.enemy_group)
        slow_print(f"Fight between {palyer_names} and {enemy_names} !")

    def announce_action(self, entity: Entity, turn: TurnChoice) -> None:
        if turn.action == Action.ATTACK:
            slow_print(f"{entity.name} attacks {turn.target.name}")
        else:
            assert turn.ability is not None
            slow_print(f"{entity.name} uses {turn.ability.name} on {turn.target.name}")

    def announce_death(self, entity: Entity) -> None:
        slow_print(f"{entity.name} died")

    def roll_hit(self, entity: Entity) -> bool:
        return roll_chance(entity.current_hit_chance)

    def roll_crit(self, entity: Entity) -> bool:
        return roll_chance(entity.current_crit_chance)

    def handle_death(self, entity: Entity) -> None:
        self.announce_death(entity)
        entity.death_reported = True
        entity._effects.clear()

    def choose_action(self, entity: Entity) -> Action:

        choices = []
        choices.append(Action.ATTACK)

        if entity._skills:
            choices.append(Action.SKILLS)
        if entity._spells:
            choices.append(Action.SPELLS)
        choices.append(Action.RUN)
        choices.append(Action.STATUS)

        while True:
            for index, action in enumerate(choices, start=1):
                slow_print(f"{index} - {action.value}")

            try:
                choice = int(slow_input("\nChoose an action\n"))
            except ValueError:
                slow_print(f"Not a number, choose from {len(choices)}")
                continue

            if 1 <= choice <= len(choices):
                return choices[choice - 1]
            else:
                slow_print(f"Wrong number, pick a number from {len(choices)}")

    def player_choice(self, entity_group: list[Entity]) -> Entity | None:

        target_group = []
        for entity in entity_group:
            if entity.is_alive():
                target_group.append(entity)

        while True:
            slow_print("-- Available Targets --")
            for index, entity in enumerate(target_group, start=1):
                slow_print(f"{index} - {entity.name}")
            slow_print("0 - Back")
            try:
                target_number = int(slow_input("Choose a Target\n"))
            except ValueError:
                slow_print(
                    f"Not a number, please choose a number between 1 and"
                    f" {len(target_group)}"
                )
                continue
            if target_number == 0:
                return None
            if target_number >= 1 and target_number <= len(target_group):
                target = target_group[target_number - 1]
                return target
            else:
                slow_print(
                    f"Wrong number, please choose a number between 1 and"
                    f" {len(target_group)}"
                )

    def resolve_target_group(self, entity: Entity, target_type: str) -> list[Entity]:
        if entity in self.player_group:
            opponents = self.enemy_group
        else:
            opponents = self.player_group

        if target_type == "self":
            return [entity]
        else:
            return opponents

    def choose_ability(
        self, ability_list: Sequence[Spell | Skill], entity: Entity
    ) -> Skill | Spell | None:
        while True:
            slow_print(" Choose an ability\n")
            for index, ability in enumerate(ability_list, start=1):
                slow_print(f" {index} - {ability.name}")

            slow_print("0 - Back")

            try:
                number = int(slow_input("Choose\n"))
            except ValueError:
                slow_print("Not a number")
                continue

            if number == 0:
                return None
            elif 1 <= number <= len(ability_list):
                selected = ability_list[number - 1]
                if entity.enough_resource(selected.resource_cost):
                    return selected
                else:
                    slow_print("Not enough resource")
                    continue
            else:
                slow_print("Wrong number")

    def enemy_choice(self, entity_group: list[Entity]) -> Entity:

        target_group = []
        for entity in entity_group:
            if entity.is_alive():
                target_group.append(entity)
        attack_target = random.choice(target_group)
        return attack_target

    def choose_turn(self, entity: Entity) -> TurnChoice | FightResult:
        step = "action"
        action = None
        ability = None
        target = None
        target_type = None

        while True:
            if step == "action":
                action = self.choose_action(entity)
                if action == Action.RUN:
                    return FightResult.RUN
                if action == Action.STATUS:
                    show_status(self.player_group, "Party")
                    show_status(self.enemy_group, "Enemies", show_resource=False)
                    continue
                if action == Action.ATTACK:
                    target_type = "hostile"
                    step = "target"
                else:
                    step = "ability"
            elif step == "ability":
                if action == Action.SKILLS:
                    ability_list = entity._skills
                elif action == Action.SPELLS:
                    ability_list = entity._spells
                ability = self.choose_ability(ability_list, entity)
                if ability is None:
                    step = "action"
                else:
                    target_type = ability.target_type
                    step = "target"
            elif step == "target":
                assert target_type is not None
                target = self.player_choice(
                    self.resolve_target_group(entity, target_type)
                )
                if target is None:
                    if action == Action.ATTACK:
                        step = "action"
                    else:
                        step = "ability"
                else:
                    assert action is not None
                    return TurnChoice(action, ability, target)

    def enemy_turn(self, entity: Entity) -> TurnChoice:
        candidates: list[tuple[Action, Skill | Spell | None]] = [(Action.ATTACK, None)]
        if entity._skills:
            for skill in entity._skills:
                candidates.append((Action.SKILLS, skill))

        if entity._spells:
            for spell in entity._spells:
                candidates.append((Action.SPELLS, spell))

        action, ability = random.choice(candidates)

        if action == Action.ATTACK:
            target_type = "hostile"
        else:
            assert ability is not None
            target_type = ability.target_type

        target = self.enemy_choice(self.resolve_target_group(entity, target_type))
        return TurnChoice(action, ability, target)

    def dmg_calculation(self, min_damage: int, max_damage: int) -> int:
        return random.randint(min_damage, max_damage)

    def attack_damage(self, entity: Entity) -> float:
        if entity.weapon:
            base = self.dmg_calculation(
                entity.weapon.min_damage, entity.weapon.max_damage
            )
            bonus = entity.weapon.scaling_bonus(entity)
            return base + bonus
        return self.dmg_calculation(
            entity.unarmed_min_damage, entity.unarmed_max_damage
        )

    def ability_damage(self, entity: Entity, ability: Spell | Skill) -> float:
        base = self.dmg_calculation(ability.min_value, ability.max_value)
        bonus = ability.scaling_bonus(entity)
        return base + bonus

    def tick_phase(self) -> None:
        for entity in self.turn_order:
            if entity.is_alive():
                for effects_name, tick_amount in entity.tick_effects():
                    show_effect_tick(entity.name, tick_amount, effects_name)
                entity.resource_generation(int(entity.max_resource * RAGE_TICK_FACTOR))
            if not entity.is_alive() and not entity.death_reported:
                self.handle_death(entity)

    def reset_player_rage(self) -> None:
        for player in self.player_group:
            player.resource_reset()

    def reset_player_effects(self) -> None:
        for player in self.player_group:
            player.clear_effects()

    def player_mana_regeneration(self) -> None:
        for player in self.player_group:
            regen_factor = roll_range(MANA_REGEN_RANGE)
            player.mana_regeneration(int(player.max_resource * regen_factor))

    def fight_result(self) -> FightResult:
        if self.health_check(self.player_group):
            return FightResult.VICTORY
        return FightResult.DEFEAT

    def apply_effects(self, turn: TurnChoice) -> None:
        if turn.action == Action.SKILLS or turn.action == Action.SPELLS:
            assert turn.ability is not None
            effect_list = turn.ability.create_effects()
            for effect in effect_list:
                if roll_chance(effect.effect_chance):
                    same_effect = turn.target.find_effect(effect.effect_id)
                    if same_effect:
                        same_effect.effects_duration = effect.effects_duration
                        slow_print(f"{effect.name} refreshed")
                    else:
                        turn.target._effects.append(effect)
                        slow_print(
                            f"{turn.target.name} is now affected by {effect.name}"
                        )

    def resolve_action(self, entity: Entity, turn: TurnChoice) -> None:
        if turn.action == Action.ATTACK:
            damage = self.attack_damage(entity)
            damage_type = entity.weapon.damage_type if entity.weapon else "physical"
            mode = "damage"
        else:
            ability = turn.ability
            assert ability is not None
            damage = self.ability_damage(entity, ability)
            damage_type = ability.damage_type
            mode = ability.ability_type
        if mode == "damage":
            is_crit = self.roll_crit(entity)
            outgoing = entity.stat_modifier_sum("outgoing_damage")
            incoming = turn.target.stat_modifier_sum("incoming_damage")
            damage = calculate_damage(damage, outgoing, incoming, is_crit)
            assert damage_type is not None
            damage = apply_reduction(damage, turn.target, damage_type)
            if is_crit:
                slow_print(f"{entity.name} crits against {turn.target.name}")

            turn.target.change_health(-damage)
            slow_print(f"{turn.target.name} takes {damage} damage from {entity.name}")
        elif mode == "heal":
            amount = self.dmg_calculation(ability.min_value, ability.max_value)
            turn.target.change_health(amount)
            show_heal(turn.target.name, amount)
        elif mode == "status":
            pass

    def resolve_turn(self, entity: Entity, turn: TurnChoice) -> None:
        if turn.action == Action.ATTACK:
            entity.resource_generation(int(entity.max_resource * RAGE_HIT_FACTOR))
        if turn.action in (Action.SKILLS, Action.SPELLS):
            assert turn.ability is not None
            entity.resource_spending(turn.ability.resource_cost)

        self.announce_action(entity, turn)

        if turn.target in self.resolve_target_group(
            entity, "hostile"
        ) and not self.roll_hit(entity):
            slow_print(f"{entity.name} misses {turn.target.name}")
            return
        self.resolve_action(entity, turn)
        self.apply_effects(turn)
        if not turn.target.is_alive() and not turn.target.death_reported:
            self.handle_death(turn.target)

    def fight_loop(self) -> FightResult:

        self.announce_fight()

        while self.health_check(self.player_group) and self.health_check(
            self.enemy_group
        ):
            slow_print(f"\n-- Round: {self.rounds} --\n")

            for entity in self.turn_order:
                if entity.is_alive():
                    for name in entity.expire_modifiers():
                        slow_print(f"{entity.name}: {name} ran out")

            for entity in self.turn_order:
                if not entity.is_alive():
                    continue
                slow_print(f"{entity.name}s turn: ")
                if entity in self.player_group:
                    turn = self.choose_turn(entity)
                    if isinstance(turn, FightResult):
                        self.reset_player_rage()
                        self.reset_player_effects()
                        return turn
                else:
                    turn = self.enemy_turn(entity)

                self.resolve_turn(entity, turn)

                if not (
                    self.health_check(self.player_group)
                    and self.health_check(self.enemy_group)
                ):
                    break

            self.tick_phase()
            show_status(self.player_group, "Party")
            show_status(self.enemy_group, "Enemies", show_resource=False)

            self.rounds += 1

        self.reset_player_rage()
        self.player_mana_regeneration()
        self.reset_player_effects()
        return self.fight_result()
