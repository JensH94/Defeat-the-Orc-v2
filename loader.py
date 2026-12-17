from __future__ import annotations

import random
import sqlite3
from typing import TypedDict

from classes import Entity, Skill, Spell, Weapon
from database import (
    get_data,
)
from print_style import slow_input, slow_print

Lookup = dict[int, dict]
Mapping = dict[int, list[dict]]


class Registry(TypedDict):
    skills_by_id: Lookup
    spells_by_id: Lookup
    effects_by_id: Lookup
    weapons_by_id: Lookup

    enemy_skills_map: Mapping
    class_skills_map: Mapping
    class_spells_map: Mapping
    skill_effects_map: Mapping
    spell_effects_map: Mapping


class GameData(TypedDict):
    classes: list[Entity]
    enemies_data: list[dict]
    registry: Registry


def build_lookup(rows, key) -> Lookup:
    """Gruppiert Zeilen nach Key -> {key: [Zeilen]} (1:N). Für Beziehungen mit mehreren
    Zeilen pro Key (z.B. class_id -> mehrere class_skills)."""
    return {row[key]: row for row in rows}


def build_mapping(rows, key_col) -> Mapping:
    """Indiziert Zeilen nach ihrem Key -> {key: Zeile} (1:1). Löst eine id direkt zu
    ihrer Datenzeile auf"""
    mapping = {}
    for row in rows:
        mapping.setdefault(row[key_col], []).append(row)
    return mapping


def build_classes(classes_data: list[dict], registry: Registry) -> list[Entity]:
    weapons_by_id = registry["weapons_by_id"]
    class_skills_map = registry["class_skills_map"]
    class_spells_map = registry["class_spells_map"]
    skills_by_id = registry["skills_by_id"]
    spells_by_id = registry["spells_by_id"]
    character_classes = []
    for class_row in classes_data:
        entity = Entity(class_row)
        entity.base_stats = {
            "strength": class_row["strength"],
            "intelligence": class_row["intelligence"],
            "armor": class_row["armor"],
            "magic_resistance": class_row["magic_resistance"],
        }
        entity.entity_id = class_row["class_id"]
        weapon_id = class_row["default_weapon_id"]
        weapon_data = weapons_by_id[weapon_id]
        entity.weapon = Weapon(weapon_data)
        skill_rows = class_skills_map.get(entity.entity_id, [])
        skills_data = [skills_by_id[row["skill_id"]] for row in skill_rows]
        entity._skills = build_skills(skills_data, registry)
        spell_rows = class_spells_map.get(entity.entity_id, [])
        spells_data = [spells_by_id[row["spell_id"]] for row in spell_rows]
        entity._spells = build_spells(spells_data, registry)
        character_classes.append(entity)
    return character_classes


def build_enemies(enemies_data: list[dict], registry: Registry) -> list[Entity]:
    enemy_skills_map = registry["enemy_skills_map"]
    skills_by_id = registry["skills_by_id"]
    enemies = []
    for enemy_row in enemies_data:
        entity = Entity(enemy_row)
        entity.entity_id = enemy_row["enemy_id"]
        junction_rows = enemy_skills_map.get(entity.entity_id, [])
        skills_data = [skills_by_id[row["skill_id"]] for row in junction_rows]
        entity._skills = build_skills(skills_data, registry)
        entity.base_stats = {
            "armor": enemy_row["armor"],
            "magic_resistance": enemy_row["magic_resistance"],
        }
        enemies.append(entity)
    return enemies


def build_skills(skills_data: list[dict], registry: Registry) -> list[Skill]:
    effects_by_id = registry["effects_by_id"]
    skill_effects_map = registry["skill_effects_map"]
    skills = []
    for skill_row in skills_data:
        skill = Skill(skill_row)
        skill.effect_data = resolve_effect_data(
            skill.skill_id, skill_effects_map, effects_by_id
        )
        skills.append(skill)
    return skills


def build_spells(spells_data: list[dict], registry: Registry) -> list[Spell]:
    effects_by_id = registry["effects_by_id"]
    spell_effects_map = registry["spell_effects_map"]
    spells = []
    for spell_row in spells_data:
        spell = Spell(spell_row)
        spell.effect_data = resolve_effect_data(
            spell.spell_id, spell_effects_map, effects_by_id
        )
        spells.append(spell)
    return spells


def resolve_effect_data(
    ability_id: int, effects_map: Mapping, effects_by_id: Lookup
) -> list[dict]:
    """Gibt die Effekte einer Ability, gemerged mit der Effect-chance zurück"""
    junction_rows = effects_map.get(ability_id, [])
    return [
        {**effects_by_id[row["effect_id"]], "effect_chance": row["effect_chance"]}
        for row in junction_rows
    ]


def random_enemy_count() -> int:
    return random.randint(1, 3)


def random_enemy_select(enemies_data: list[dict]) -> list[dict]:
    enemy_select_list = random.choices(enemies_data, k=random_enemy_count())
    return enemy_select_list


def choose_player_class(character_classes: list[Entity]) -> list[Entity]:
    while True:
        slow_print("\nChoose a Class:\n")
        for index, entity in enumerate(character_classes, start=1):
            slow_print(f"{index} - {entity.name}")
        try:
            class_number = int(slow_input("\nWhich Class do you choose?\n"))
        except ValueError:
            slow_print(
                f"Wrong number, please choose a number between 1 and"
                f" {len(character_classes)}\n"
            )
            continue
        if 1 <= class_number <= len(character_classes):
            return [character_classes[class_number - 1]]
        else:
            slow_print(
                f"Wrong number, please choose a number between 1 and"
                f" {len(character_classes)}\n"
            )


def load_all(connection: sqlite3) -> GameData:

    classes_data = get_data(connection, "classes")
    enemies_data = get_data(connection, "enemies")

    skills_by_id: Lookup = build_lookup(get_data(connection, "skills"), "skill_id")
    spells_by_id: Lookup = build_lookup(get_data(connection, "spells"), "spell_id")
    effects_by_id: Lookup = build_lookup(get_data(connection, "effects"), "effect_id")
    weapons_by_id: Lookup = build_lookup(get_data(connection, "weapons"), "weapon_id")

    enemy_skills_map: Mapping = build_mapping(
        get_data(connection, "enemy_skills"), "enemy_id"
    )
    class_skills_map: Mapping = build_mapping(
        get_data(connection, "class_skills"), "class_id"
    )
    class_spells_map: Mapping = build_mapping(
        get_data(connection, "class_spells"), "class_id"
    )
    skill_effects_map: Mapping = build_mapping(
        get_data(connection, "skill_effects"), "skill_id"
    )
    spell_effects_map: Mapping = build_mapping(
        get_data(connection, "spell_effects"), "spell_id"
    )

    registry: Registry = {
        "skills_by_id": skills_by_id,
        "spells_by_id": spells_by_id,
        "effects_by_id": effects_by_id,
        "weapons_by_id": weapons_by_id,
        "enemy_skills_map": enemy_skills_map,
        "class_skills_map": class_skills_map,
        "class_spells_map": class_spells_map,
        "skill_effects_map": skill_effects_map,
        "spell_effects_map": spell_effects_map,
    }

    character_classes: list[Entity] = build_classes(classes_data, registry)

    data_all: GameData = {
        "classes": character_classes,
        "enemies_data": enemies_data,
        "registry": registry,
    }

    return data_all
