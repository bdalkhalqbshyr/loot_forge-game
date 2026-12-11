"""Store equipped items using the existing CharacterEquipment relation."""


def slots(connection):
    return tuple(row[0] for row in connection.execute("SELECT SlotName FROM EquipmentSlots ORDER BY SlotID"))


def load(connection, character_id, item_by_id):
    return tuple((row["SlotName"], item_by_id(row["ItemID"])) for row in connection.execute("""
        SELECT s.SlotName, i.ItemID FROM CharacterEquipment e
        JOIN EquipmentSlots s ON s.SlotID = e.SlotID
        JOIN InventoryItem i ON i.InventoryItemID = e.InventoryItemID
        WHERE e.CharacterID = ? ORDER BY s.SlotID
    """, (character_id,)))


def clear(connection, character_id):
    connection.execute("DELETE FROM CharacterEquipment WHERE CharacterID = ?", (character_id,))


def save(connection, character_id, capacity, equipment):
    for slot, item in equipment:
        slot_id = connection.execute("SELECT SlotID FROM EquipmentSlots WHERE SlotName = ?", (slot,)).fetchone()[0]
        # Keep equipped gear beyond the pack grid while preserving its InventoryItem foreign key.
        cursor = connection.execute("""
            INSERT INTO InventoryItem (CharacterID, ItemID, SlotIndex, Quantity)
            VALUES (?, ?, ?, 1)
        """, (character_id, item.item_id, capacity + slot_id))
        connection.execute("""
            INSERT INTO CharacterEquipment (CharacterID, InventoryItemID, SlotID) VALUES (?, ?, ?)
        """, (character_id, cursor.lastrowid, slot_id))
