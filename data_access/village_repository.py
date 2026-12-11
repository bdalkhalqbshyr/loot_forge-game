"""Persist merchant stock and receipts with the same transaction as the pack."""


def load(connection, character_id, item_by_id):
    offers = tuple(
        (row["Resident"], item_by_id(row["ItemID"]), row["Quantity"], row["BuyPrice"], row["SellPrice"])
        for row in connection.execute("""
            SELECT o.*, COALESCE(s.Quantity, o.StartingStock) AS Quantity
            FROM VillageOffer o LEFT JOIN VillageStock s USING (Resident, ItemID)
            ORDER BY o.Resident, o.ItemID
        """)
    )
    receipts = tuple(tuple(row) for row in connection.execute("""
        SELECT Resident, ItemID, Quantity, UnitPrice, Direction
        FROM VillageReceipt WHERE CharacterID = ? ORDER BY ReceiptID
    """, (character_id,)))
    return offers, receipts


def save(connection, character_id, snapshot):
    stock, receipts = snapshot
    connection.executemany("""
        INSERT INTO VillageStock (Resident, ItemID, Quantity) VALUES (?, ?, ?)
        ON CONFLICT(Resident, ItemID) DO UPDATE SET Quantity = excluded.Quantity
    """, stock)
    connection.execute("DELETE FROM VillageReceipt WHERE CharacterID = ?", (character_id,))
    connection.executemany("""
        INSERT INTO VillageReceipt (CharacterID, Resident, ItemID, Quantity, UnitPrice, Direction)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ((character_id, *entry) for entry in receipts))
