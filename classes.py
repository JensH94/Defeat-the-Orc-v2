from __future__ import annotations

import random


class Entity:
    def __init__(self, data: dict) -> None:
        self.entity_id: int = 0
        self.name: str = data.get("name", "Unbekannt")
        self.base_health: int = data.get("base_health", 0)
        self.current_health: int = self.base_health
        self.base_resource: int = data.get("base_resource", 0)
        self.max_resource: int = data.get("max_resource", 0)
        self.current_resource: int = self.base_resource
        self.resource_type: str = data.get("resource_type", "none")
        self.base_initiative: int = data.get("base_initiative", 0)
        self.current_initiative: int = self.base_initiative
        self.unarmed_min_damage: int = data.get("unarmed_min_damage", 1)
        self.unarmed_max_damage: int = data.get("unarmed_max_damage", 3)
        self.base_crit_chance: int = data.get("base_crit_chance", 100)
        self.current_crit_chance: int = self.base_crit_chance
        self.base_hit_chance: int = data.get("base_hit_chance", 95)
        self.current_hit_chance: int = self.base_hit_chance
        self._effects: list[Effect] = []
        self._spells: list[Spell] = []
        self._skills: list[Skill] = []
        self.death_reported: bool = False
        self.base_stats: dict = {}
        self.weapon: Weapon | None = None

    def tick_effects(self) -> list[tuple[str, int]]:
        effect_events = []
        for effect in self._effects:
            if effect.effect_type not in ("damage", "heal"):
                continue
            tick_amount = effect.effects_apply(self)
            effect_events.append((effect.name, tick_amount))
            effect.effects_duration -= 1
        self._effects = [e for e in self._effects if e.effects_duration > 0]
        return effect_events

    def expire_modifiers(self) -> list[str]:
        expired = []
        for effect in self._effects:
            if effect.effect_type != "stat_modifier":
                continue
            effect.effects_duration -= 1
            if effect.effects_duration <= 0:
                expired.append(effect.name)
        self._effects = [e for e in self._effects if e.effects_duration > 0]
        return expired

    def resource_generation(self, resource_value: int) -> None:
        if self.resource_type == "rage":
            self.current_resource = min(
                self.max_resource, self.current_resource + resource_value
            )

    def mana_regeneration(self, resource_value: int) -> None:
        if self.resource_type == "mana":
            self.current_resource = min(
                self.max_resource, self.current_resource + resource_value
            )

    def enough_resource(self, resource_cost: int) -> bool:
        return self.current_resource >= resource_cost

    def resource_spending(self, resource_cost: int) -> None:
        self.current_resource = self.current_resource - resource_cost

    def is_alive(self) -> bool:
        return self.current_health > 0

    def resource_reset(self) -> None:
        if self.resource_type == "rage":
            self.current_resource = 0

    def clear_effects(self) -> None:
        self._effects = []

    def find_effect(self, effect_id: int) -> Effect | None:
        for effect in self._effects:
            if effect.effect_id == effect_id:
                return effect
        return None

    def stat_modifier_sum(self, stat: str) -> int:
        result = 0
        for effect in self._effects:
            if effect.effect_type == "stat_modifier" and effect.stat == stat:
                result += effect.min_value
        return result

    def get_stat(self, stat: str) -> int:
        return self.base_stats.get(stat, 0)

    def change_health(self, amount: int) -> None:
        self.current_health = max(
            0, min(self.base_health, self.current_health + amount)
        )

    def __repr__(self) -> str:
        return (
            f"Entity ({self.name} | HP: {self.base_health}"
            f" | Mana: {self.base_resource}"
            f" | Initiative: {self.base_initiative})"
        )


class Item:
    def __init__(self, data: dict) -> None:
        self.item_id: int = data.get("item_id", 0)
        self.name: str = data.get("name", "unbekannt")
        self.min_damage: int = data.get("min_damage", 0)
        self.max_damage: int = data.get("max_damage", 0)
        self.min_heal: int = data.get("min_heal", 0)
        self.max_heal: int = data.get("max_heal", 0)

    def __repr__(self) -> str:
        return (
            f"Item ({self.name} | min damage: {self.min_damage}"
            f" | max damage:{self.max_damage} | min heal:{self.min_heal}"
            f" | max heal:{self.max_heal})"
        )


class DamageScaling:
    scaling_stat: str
    scaling_factor: int

    def scaling_bonus(self, entity: Entity) -> float:
        return entity.get_stat(self.scaling_stat) * self.scaling_factor / 100


class Weapon(DamageScaling):
    def __init__(self, data: dict) -> None:
        self.weapon_id: int = data.get("weapon_id", 0)
        self.name: str = data.get("name", "unbekannt")
        self.min_damage: int = data.get("min_damage", 0)
        self.max_damage: int = data.get("max_damage", 0)
        self.crit_chance: float = data.get("crit_chance", 0.0)
        self.hit_chance: float = data.get("hit_chance", 0.0)
        self.scaling_stat: str = data["scaling_stat"]
        self.scaling_factor: int = data["scaling_factor"]
        self.damage_type: str | None = data.get("damage_type")

    def __repr__(self) -> str:
        return (
            f"Weapon ({self.name} | min damage:{self.min_damage}"
            f" | max damage:{self.max_damage} | crit chance:{self.crit_chance}"
            f" | hit chance:{self.hit_chance})"
        )


class Armor:
    def __init__(self, data: dict) -> None:
        self.armor_id: int = data.get("armor_id", 0)
        self.name: str = data.get("name", "unbekannt")
        self.defense: int = data.get("defense", 0)

    def __repr__(self) -> str:
        return f"Armor ({self.name} | Defense:{self.defense})"


class Effect:
    def __init__(self, data: dict) -> None:
        self.effect_id: int = data.get("effect_id", 0)
        self.name: str = data.get("name", "unbekannt")
        self.min_value: int = data["min_value"]
        self.max_value: int = data["max_value"]
        self.effects_duration: int = data.get("duration", 0)
        self.effect_chance: int = data.get("effect_chance", 0)
        self.effect_type: str = data["effect_type"]
        self.stat: str = data["stat"]

    def effects_apply(self, target: Entity) -> int:
        amount = random.randint(self.min_value, self.max_value)
        if self.effect_type == "damage":
            amount = -amount
        target.change_health(amount)
        return amount

    def __repr__(self) -> str:
        return (
            f"Effect ({self.name} | min damage:{self.min_value}"
            f" | max damage:{self.max_value} | effect chance:{self.effect_chance})"
        )


class Skill(DamageScaling):
    def __init__(self, data: dict) -> None:
        self.skill_id: int = data.get("skill_id", 0)
        self.name: str = data.get("name", "unbekannt")
        self.min_value: int = data.get("min_value", 0)
        self.max_value: int = data.get("max_value", 0)
        self.resource_cost: int = data.get("resource_cost", 0)
        self.effect_data: list[dict] = []
        self.target_type: str = data["target_type"]
        self.scaling_stat: str = data["scaling_stat"]
        self.scaling_factor: int = data["scaling_factor"]
        self.damage_type: str | None = data.get("damage_type")
        self.ability_type: str = data["skill_type"]

    def create_effects(self) -> list[Effect]:
        effects = []
        for row in self.effect_data:
            effects.append(Effect(row))
        return effects

    def __repr__(self) -> str:
        return (
            f"Skill ({self.name} | min damage:{self.min_value}"
            f" | max damage:{self.max_value} | resource cost:{self.resource_cost})"
        )


class Spell(DamageScaling):
    def __init__(self, data: dict) -> None:
        self.spell_id: int = data.get("spell_id", 0)
        self.name: str = data.get("name", "unbekannt")
        self.min_value: int = data.get("min_value", 0)
        self.max_value: int = data.get("max_value", 0)
        self.resource_cost: int = data.get("resource_cost", 0)
        self.effect_data: list[dict] = []
        self.target_type: str = data["target_type"]
        self.scaling_stat: str = data["scaling_stat"]
        self.scaling_factor: int = data["scaling_factor"]
        self.damage_type: str | None = data.get("damage_type")
        self.ability_type: str = data["spell_type"]

    def create_effects(self) -> list[Effect]:
        effects = []
        for row in self.effect_data:
            effects.append(Effect(row))
        return effects

    def __repr__(self) -> str:
        return (
            f"Spell ({self.name} | min damage:{self.min_value}"
            f" | max damage:{self.max_value} | resource cost:{self.resource_cost})"
        )
