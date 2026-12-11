"""Read and write occupied backpack slots under the save transaction."""


def load(connection, character_id, capacity, item_by_id):
    slots = [None] * capacity
    max_id = 0
    for row in connection.execute("""
        SELECT i.* FROM InventoryItem i
        WHERE i.CharacterID = ? AND NOT EXISTS (
            SELECT 1 FROM CharacterEquipment e WHERE e.InventoryItemID = i.InventoryItemID
        ) ORDER BY i.SlotIndex
    """, (character_id,)):
        identity = row["InventoryItemID"]
        item = item_by_id(row["ItemID"])
        if not 0 <= row["SlotIndex"] < capacity or not 0 < row["Quantity"] <= item.max_stack:
            raise ValueError("Saved inventory contains an invalid slot or quantity.")
        slots[row["SlotIndex"]] = (identity, item, row["Quantity"])
        max_id = max(max_id, identity)
    return max_id + 1, tuple(slots)


def save(connection, character_id, snapshot):
    _, slots = snapshot
    connection.execute("DELETE FROM InventoryItem WHERE CharacterID = ?", (character_id,))
    connection.executemany("""
        INSERT INTO InventoryItem (CharacterID, ItemID, SlotIndex, Quantity) VALUES (?, ?, ?, ?)
    """, ((character_id, entry[1].item_id, index, entry[2])
          for index, entry in enumerate(slots) if entry is not None))
