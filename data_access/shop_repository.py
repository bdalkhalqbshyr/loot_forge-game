"""Persist merchant stock and the adventurer's shop receipts."""


def load(connection, character_id, item_by_id):
    return (
        tuple((item_by_id(row["ItemID"]), row["Quantity"]) for row in connection.execute(
            "SELECT ItemID, Quantity FROM GameShop ORDER BY ItemID"
        )),
        tuple(tuple(row) for row in connection.execute("""
            SELECT ItemID, Quantity, UnitPrice, Direction FROM ShopTransaction
            WHERE CharacterID = ? ORDER BY TransactionID
        """, (character_id,))),
    )


def save(connection, character_id, snapshot):
    stock, transactions = snapshot
    connection.executemany("""
        INSERT INTO GameShop (ItemID, Quantity, TotalPrice) VALUES (?, ?, ?)
        ON CONFLICT(ItemID) DO UPDATE SET Quantity = excluded.Quantity, TotalPrice = excluded.TotalPrice
    """, ((item.item_id, qty, item.price * qty) for item, qty in stock))
    connection.execute("DELETE FROM ShopTransaction WHERE CharacterID = ?", (character_id,))
    connection.executemany("""
        INSERT INTO ShopTransaction (ItemID, CharacterID, Quantity, UnitPrice, TotalPrice, Direction)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ((item, character_id, qty, price, qty * price, direction)
          for item, qty, price, direction in transactions))
