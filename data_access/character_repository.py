"""Persist base character values and the revision used for conflict detection."""

from core.character.character import Character


class SaveConflict(RuntimeError):
    """Another running session saved a newer revision."""


def load(connection, character_id):
    row = connection.execute("SELECT * FROM Character WHERE CharacterID = ?", (character_id,)).fetchone()
    if row is None:
        raise ValueError(f"Character {character_id} was not found.")
    character = Character(
        row["CharacterID"], row["Name"], row["Level"], row["Experience"], row["BaseHealth"],
        row["Base_Attack"], row["BaseDefense"], row["Gold"], row["Inventory_Capacity"],
        base_speed=row["BaseSpeed"], base_critical_chance=row["BaseCriticalChance"],
        current_health=row["CurrentHealth"],
    )
    return character, row["SaveRevision"]


def save(connection, character, capacity, stats, revision):
    result = connection.execute("""
        UPDATE Character SET Level = ?, Experience = ?, BaseHealth = ?, Base_Attack = ?,
            BaseDefense = ?, Gold = ?, Inventory_Capacity = ?, BaseSpeed = ?, BaseCriticalChance = ?,
            CurrentHealth = ?, SaveRevision = SaveRevision + 1
        WHERE CharacterID = ? AND SaveRevision = ?
    """, (character.level, character.experience, character.base_health, character.base_attack,
          character.base_defense, character.gold, capacity, character.base_speed,
          character.base_critical_chance, character.current_health, character.character_id, revision))
    if result.rowcount != 1:
        raise SaveConflict("A newer save exists. Reload before saving again.")
    connection.execute("""
        INSERT INTO CharacterState (CharacterID, TotalAttack, TotalDefense, TotalHealth, TotalSpeed, TotalCriticalChance)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(CharacterID) DO UPDATE SET TotalAttack = excluded.TotalAttack,
            TotalDefense = excluded.TotalDefense, TotalHealth = excluded.TotalHealth,
            TotalSpeed = excluded.TotalSpeed, TotalCriticalChance = excluded.TotalCriticalChance
    """, (character.character_id, stats.total_attack, stats.total_defense, stats.total_health,
          stats.speed, stats.critical_chance))
