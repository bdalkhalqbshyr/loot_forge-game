"""Read and save world position, block overrides, and one-time rewards."""


def load(connection, character_id):
    position = connection.execute("""
        SELECT X, Y, Z, Yaw, Pitch FROM WorldPosition WHERE CharacterID = ?
    """, (character_id,)).fetchone()
    edits = tuple(tuple(row) for row in connection.execute("""
        SELECT X, Y, Z, Block FROM VoxelEdit WHERE CharacterID = ? ORDER BY X, Y, Z
    """, (character_id,)))
    ledger = tuple(row[0] for row in connection.execute("""
        SELECT Entry FROM WorldLedger WHERE CharacterID = ? ORDER BY Entry
    """, (character_id,)))
    metrics = tuple(tuple(row) for row in connection.execute("""
        SELECT Kind, Target, Count FROM WorldMetric WHERE CharacterID = ? ORDER BY Kind, Target
    """, (character_id,)))
    focus = connection.execute("""
        SELECT QuestID FROM ActiveQuestFocus WHERE CharacterID = ?
    """, (character_id,)).fetchone()
    return (tuple(position) if position else None, edits, ledger, metrics, focus[0] if focus else None)


def save(connection, character_id, position, changes, tracked_quest):
    connection.execute("""
        INSERT INTO WorldPosition (CharacterID, X, Y, Z, Yaw, Pitch) VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(CharacterID) DO UPDATE SET X=excluded.X, Y=excluded.Y, Z=excluded.Z,
            Yaw=excluded.Yaw, Pitch=excluded.Pitch
    """, (character_id, *position))
    connection.execute("DELETE FROM VoxelEdit WHERE CharacterID = ?", (character_id,))
    connection.executemany("""
        INSERT INTO VoxelEdit (CharacterID, X, Y, Z, Block) VALUES (?, ?, ?, ?, ?)
    """, ((character_id, *entry) for entry in changes.edits))
    connection.execute("DELETE FROM WorldLedger WHERE CharacterID = ?", (character_id,))
    connection.executemany("""
        INSERT INTO WorldLedger (CharacterID, Entry) VALUES (?, ?)
    """, ((character_id, entry) for entry in changes.ledger))

    connection.execute("DELETE FROM WorldMetric WHERE CharacterID = ?", (character_id,))
    connection.executemany("""
        INSERT INTO WorldMetric (CharacterID, Kind, Target, Count) VALUES (?, ?, ?, ?)
    """, ((character_id, *entry) for entry in changes.metrics))
    connection.execute("DELETE FROM ActiveQuestFocus WHERE CharacterID = ?", (character_id,))
    if tracked_quest is not None:
        connection.execute("""
            INSERT INTO ActiveQuestFocus (CharacterID, QuestID) VALUES (?, ?)
        """, (character_id, tracked_quest))
