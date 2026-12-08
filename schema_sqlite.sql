-- SQLite-Schema für Defeat-the-Orc-v2
-- Aus dem MariaDB-Dump (defeat_the_orc.sql) neu geschrieben.
-- Reihenfolge: erst Tabellen ohne FK, dann die referenzierenden.

PRAGMA foreign_keys = ON;

-- ---------- Stammtabellen (keine FKs) ----------

CREATE TABLE armor (
    armor_id INTEGER PRIMARY KEY,
    name     TEXT,
    defense  INTEGER
);

CREATE TABLE classes (
    class_id            INTEGER PRIMARY KEY,
    name                TEXT,
    base_health         INTEGER,
    base_initiative     INTEGER,
    base_resource       INTEGER,
    resource_type       TEXT,
    max_resource        INTEGER,
    strength            INTEGER NOT NULL CHECK (strength >= 0),
    intelligence        INTEGER NOT NULL CHECK (intelligence >= 0),
    armor               INTEGER NOT NULL CHECK (armor >= 0),
    magic_resistance    INTEGER NOT NULL CHECK (magic_resistance >= 0),
    default_weapon_id   INTEGER NOT NULL,
    FOREIGN KEY (default_weapon_id) REFERENCES weapons(weapon_id)
);

CREATE TABLE effects (
    effect_id INTEGER PRIMARY KEY,
    name       TEXT,
    min_value INTEGER NOT NULL,
    max_value INTEGER NOT NULL CHECK (max_value >= min_value),
    duration   INTEGER DEFAULT 0,
    effect_type TEXT NOT NULL CHECK (effect_type IN ('damage', 'heal', 'stat_modifier')),
    stat TEXT NOT NULL CHECK (stat IN ('health', 'incoming_damage', 'outgoing_damage'))
);

CREATE TABLE enemies (
    enemy_id        INTEGER PRIMARY KEY,
    name            TEXT,
    base_health     INTEGER,
    base_mana       INTEGER,
    base_initiative INTEGER,
    armor           INTEGER NOT NULL CHECK (armor >= 0),
    magic_resistance    INTEGER NOT NULL CHECK (magic_resistance >= 0)
);

CREATE TABLE items (
    item_id    INTEGER PRIMARY KEY,
    name       TEXT,
    min_value INTEGER,
    max_value INTEGER
);

CREATE TABLE skills (
    skill_id      INTEGER PRIMARY KEY,
    name          TEXT,
    min_value    INTEGER,
    max_value    INTEGER,
    resource_cost INTEGER,
    target_type TEXT NOT NULL CHECK (target_type IN ('self', 'hostile')),
    scaling_stat TEXT NOT NULL CHECK (scaling_stat IN ('strength', 'intelligence')),
    scaling_factor INTEGER NOT NULL CHECK (scaling_factor >= 0),
    damage_type TEXT CHECK (damage_type IN ('physical', 'magical')),
    skill_type TEXT CHECK (skill_type IN ('damage', 'heal', 'status'))
);

CREATE TABLE spells (
    spell_id      INTEGER PRIMARY KEY,
    name          TEXT,
    min_value    INTEGER,
    max_value    INTEGER,
    resource_cost INTEGER,
    target_type TEXT NOT NULL CHECK (target_type IN ('self', 'hostile')),
    scaling_stat TEXT NOT NULL CHECK (scaling_stat IN ('strength', 'intelligence')),
    scaling_factor INTEGER NOT NULL CHECK (scaling_factor >= 0),
    damage_type TEXT CHECK (damage_type IN ('physical', 'magical')),
    spell_type TEXT CHECK (spell_type IN ('damage', 'heal', 'status'))
);

CREATE TABLE weapons (
    weapon_id  INTEGER PRIMARY KEY,
    name       TEXT,
    min_damage INTEGER,
    max_damage INTEGER,
    crit_chance INTEGER,
    scaling_stat TEXT NOT NULL CHECK (scaling_stat IN ('strength', 'intelligence')),
    scaling_factor INTEGER NOT NULL CHECK (scaling_factor >= 0),
    damage_type TEXT CHECK (damage_type IN ('physical', 'magical'))
);

-- ---------- Verknüpfungstabellen (mit FKs) ----------

CREATE TABLE class_skills (
    class_id INTEGER,
    skill_id INTEGER,
    PRIMARY KEY (class_id, skill_id),
    FOREIGN KEY (class_id) REFERENCES classes(class_id),
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id)
);

CREATE TABLE class_spells (
    class_id INTEGER,
    spell_id INTEGER,
    PRIMARY KEY (class_id, spell_id),
    FOREIGN KEY (class_id) REFERENCES classes(class_id),
    FOREIGN KEY (spell_id) REFERENCES spells(spell_id)
);

CREATE TABLE skill_effects (
    skill_id      INTEGER,
    effect_id     INTEGER,
    effect_chance INTEGER,
    PRIMARY KEY (skill_id, effect_id),
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id),
    FOREIGN KEY (effect_id) REFERENCES effects(effect_id)
);

CREATE TABLE spell_effects (
    spell_id      INTEGER,
    effect_id     INTEGER,
    effect_chance INTEGER,
    PRIMARY KEY (spell_id, effect_id),
    FOREIGN KEY (spell_id) REFERENCES spells(spell_id),
    FOREIGN KEY (effect_id) REFERENCES effects(effect_id)
);

CREATE TABLE enemy_skills (
    enemy_id INTEGER,
    skill_id INTEGER,
    PRIMARY KEY (enemy_id, skill_id),
    FOREIGN KEY (enemy_id) REFERENCES enemies(enemy_id),
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id)
);

-- ---------- Daten ----------

INSERT INTO armor (armor_id, name, defense) VALUES
(1, 'Mage Cloth', 10),
(2, 'Barbarian Leather', 17);

INSERT INTO weapons (weapon_id, name, min_damage, max_damage, crit_chance, scaling_stat, scaling_factor, damage_type) VALUES
(1, 'Axe', 3, 10, 0, 'strength', 100, 'physical'),
(2, 'Staff', 1, 6, 0, 'strength', 100, 'physical');

INSERT INTO classes (class_id, name, base_health, base_initiative, base_resource, resource_type, max_resource, strength, intelligence, armor, magic_resistance, default_weapon_id) VALUES
(1, 'Mage', 20, 15, 100, 'mana', 100, 3, 10, 3, 8, 2),
(2, 'Barbarian', 30, 13, 0, 'rage', 100, 10, 3, 8, 3, 1);

INSERT INTO effects (effect_id, name, min_value, max_value, duration, effect_type, stat) VALUES
(1, 'Fire', 2, 4, 3, 'damage', 'health'),
(2, 'Bleed', 1, 5, 4, 'damage', 'health'),
(3, 'Enraged', 20, 20, 2, 'stat_modifier', 'outgoing_damage' ),
(4, 'Magic Armor', -20, -20, 3, 'stat_modifier', 'incoming_damage'),
(5, 'Corrosive', 20, 20, 3, 'stat_modifier', 'incoming_damage'),
(6, 'Illness', 2, 5, 3, 'damage', 'health'),
(7, 'Mud Covered', 2, 5, 3, 'heal', 'health');

INSERT INTO enemies (enemy_id, name, base_health, base_mana, base_initiative, armor, magic_resistance) VALUES
(1, 'Rat', 15, 0, 12, 10, 10),
(2, 'Slime', 15, 0, 10, 22, 5),
(3, 'Boar', 20, 0, 12, 12, 12),
(4, 'Spriggan', 20, 0, 13, 10, 12);

INSERT INTO items (item_id, name, min_value, max_value) VALUES
(1, 'Small Bomb', 2, 6),
(2, 'Small Health Potion', 2, 6);

INSERT INTO skills (skill_id, name, min_value, max_value, resource_cost, target_type, scaling_stat, scaling_factor, damage_type, skill_type) VALUES
(1, 'Wounding Strike', 2, 6, 10, 'hostile', 'strength', 100, 'physical', 'damage'),
(2, 'Raging Roar', 0, 0, 15, 'self', 'strength', 0, NULL, 'status'),
(3, 'Slime Ball', 2, 6, 0, 'hostile', 'strength', 0, 'physical', 'damage'),
(4, 'Bite', 3, 6, 0, 'hostile','strength', 0, 'physical', 'damage'),
(5, 'Mud Bath', 2, 5, 0, 'self', 'strength', 0, NULL, 'status'),
(6, 'Nature''s Touch', 2, 8, 0, 'self', 'strength', 0, NULL, 'heal');

INSERT INTO spells (spell_id, name, min_value, max_value, resource_cost, target_type, scaling_stat, scaling_factor, damage_type, spell_type) VALUES
(1, 'Fireball', 3, 9, 12, 'hostile', 'intelligence', 100, 'magical', 'damage'),
(2, 'Mage Armor', 0, 0, 10, 'self', 'intelligence', 0, NULL, 'status');

INSERT INTO class_skills (class_id, skill_id) VALUES
(2, 1),
(2, 2);

INSERT INTO class_spells (class_id, spell_id) VALUES
(1, 1),
(1, 2);

INSERT INTO skill_effects (skill_id, effect_id, effect_chance) VALUES
(1, 2, 100),
(2, 3, 100),
(3, 5, 20),
(4, 6, 15),
(5, 7, 100);

INSERT INTO spell_effects (spell_id, effect_id, effect_chance) VALUES
(1, 1, 30),
(2, 4, 100);

INSERT INTO enemy_skills (enemy_id, skill_id) VALUES
(1, 4),
(2, 3),
(3, 5),
(4, 6);