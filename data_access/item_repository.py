"""Load the item catalog and associated equipment modifiers."""

from core.items.item import Item
from core.items.item_status import ItemStatus


def load(connection):
    rows = connection.execute("""
        SELECT i.*, t.TypeName, r.RarityName, e.SlotName,
               s.AttackBonus, s.DefenseBonus, s.HealthBonus, s.SpeedBonus, s.CriticalChanceBonus
        FROM Item i
        JOIN Item_Type t ON t.TypeID = i.TypeID
        JOIN Rarity r ON r.RarityID = i.RarityID
        LEFT JOIN EquipmentSlots e ON e.SlotID = i.EquipSlotID
        LEFT JOIN ItemStatus s ON s.ItemID = i.ItemID
        ORDER BY i.ItemID
    """)
    return tuple(
        Item(
            row["ItemID"], row["Name"], row["Price"], row["Weight"], bool(row["IsStackable"]),
            row["MaxStack"], row["TypeName"], row["RarityName"],
            ItemStatus(row["AttackBonus"], row["DefenseBonus"], row["HealthBonus"],
                       row["SpeedBonus"], row["CriticalChanceBonus"])
            if row["AttackBonus"] is not None else None,
            row["SlotName"], row["Description"], row["ImagePath"],
        )
        for row in rows
    )
