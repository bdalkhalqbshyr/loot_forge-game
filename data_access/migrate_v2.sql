-- Preserve item IDs and every reference to them when resolving display names.
UPDATE Item SET Name = 'Tempered Iron Sword' WHERE ItemID = 1014 AND Name = 'Iron Sword';
UPDATE Item SET Name = 'Tempered Iron Helmet' WHERE ItemID = 1017 AND Name = 'Iron Helmet';
UPDATE Item SET Name = 'Brewed Health Potion' WHERE ItemID = 1022 AND Name = 'Health Potion';
CREATE UNIQUE INDEX Item_Name_Unique ON Item(Name COLLATE NOCASE);

INSERT INTO Item_Type VALUES (6, 'Accessory');
INSERT INTO EquipmentSlots (SlotID, SlotName, AllowedTypeID) VALUES (7, 'Accessory', 6);
INSERT INTO Item (ItemID, Name, Price, Weight, IsStackable, MaxStack, TypeID, RarityID, EquipSlotID)
VALUES (1031, 'Ember Signet', 180, 1, 0, 1, 6, 3, 7),
       (1032, 'Scout Greaves', 115, 3, 0, 1, 2, 2, 3),
       (1033, 'Wayfarer Boots', 80, 2, 0, 1, 2, 1, 6),
       (1034, 'Ashen Ward', 350, 6, 0, 1, 2, 4, 5),
       (1035, 'Sunken Star', 560, 1, 0, 1, 6, 5, 7);
INSERT INTO ItemStatus (ItemID, AttackBonus, DefenseBonus, HealthBonus, SpeedBonus, CriticalChanceBonus)
VALUES (101, 9, 0, 0, 0, 1), (102, 0, 5, 3, 0, 0),
       (1031, 2, 0, 4, 0.8, 6), (1032, 0, 5, 5, 1.2, 0),
       (1033, 0, 2, 2, 2, 0), (1034, 0, 19, 15, 0, 2),
       (1035, 5, 3, 15, 3, 10);
UPDATE ItemStatus SET CriticalChanceBonus = 4 WHERE ItemID = 1015;
UPDATE ItemStatus SET SpeedBonus = 0.5 WHERE ItemID IN (1013, 1018);

UPDATE Item
SET ImagePath = 'gui/assets/items/' || CASE
    WHEN EquipSlotID = 1 THEN 'helmet'
    WHEN EquipSlotID = 2 THEN 'armor'
    WHEN EquipSlotID = 3 THEN 'greaves'
    WHEN EquipSlotID = 4 THEN 'sword'
    WHEN EquipSlotID = 5 THEN 'shield'
    WHEN EquipSlotID = 6 THEN 'boots'
    WHEN EquipSlotID = 7 THEN 'ring'
    WHEN TypeID = 3 THEN 'potion'
    WHEN TypeID = 5 THEN 'food'
    WHEN ItemID IN (1005, 1007, 1011) THEN 'herb'
    WHEN ItemID IN (1008, 1029) THEN 'crystal'
    WHEN ItemID IN (1012, 1028) THEN 'ingot'
    ELSE 'ore' END || '.png',
    Description = CASE ItemID
       WHEN 101 THEN 'A guild-forged blade with a sturdy leather grip.'
       WHEN 1012 THEN 'Smelted iron from the guild crucible. The basis of tempered gear.'
       WHEN 1014 THEN 'The forge quench leaves a dark spine and a bright cutting edge.'
       WHEN 1017 THEN 'Layered iron plates shelter the brow beneath a hammered crest.'
       WHEN 1031 THEN 'A copper seal whose ember never quite cools.'
       WHEN 1034 THEN 'A dark shield with hammered rays around an obsidian boss.'
       WHEN 1035 THEN 'A gold band cut from a relic dredged from the drowned vault.'
       ELSE CASE
           WHEN TypeID = 1 THEN 'A weapon from the guild arsenal.'
           WHEN TypeID = 2 THEN 'Protective gear made for long journeys through the ashlands.'
           WHEN TypeID = 3 THEN 'A stoppered alchemical draught packed for travel.'
           WHEN TypeID = 5 THEN 'A provision for the road and the workshop.'
           ELSE 'A material kept in reserve for work at the forge.' END
       END;

-- Keep the existing XP awards and order the gates so the full chain is playable.
UPDATE Quest SET RequiredLevel = 2,
    Description = 'Deliver mana herbs to the herbalist for a new guild tincture.' WHERE QuestID = 3;
UPDATE Quest SET RequiredLevel = 3,
    Description = 'Forge a tempered blade and deliver it to the village armory.' WHERE QuestID = 4;
UPDATE Quest SET RequiredLevel = 4,
    Description = 'Supply an iron shield before the guild takes on the goblin leader.' WHERE QuestID = 5;
UPDATE Quest SET RequiredLevel = 6,
    Description = 'Bring crystals to unlock the seal on the drowned vault.' WHERE QuestID = 6;
UPDATE Quest SET Description = 'Supply iron ore for the first expedition into the ashlands.' WHERE QuestID = 1;
INSERT INTO QuestDependency VALUES (2, 1), (3, 2), (4, 3), (5, 4), (6, 5);
INSERT INTO QuestRequirement VALUES (1, 1001, 2), (2, 1012, 2), (3, 1007, 2),
    (4, 1014, 1), (5, 1021, 1), (6, 1008, 3);
INSERT OR IGNORE INTO QuestRewards (QuestID, ItemID, Quantity)
VALUES (1, 1002, 3), (2, 1007, 1), (3, 1031, 1), (4, 1032, 1), (5, 1034, 1), (6, 1035, 1);

INSERT INTO Recipes (RecipeID, ResultQuantity, CraftingTime, ResultItem)
VALUES (16, 1, 12, 1031), (17, 1, 16, 1015), (18, 1, 12, 1021);
INSERT INTO RecipesMaterials (RequiredQuantity, RecipeID, RequiredMaterial)
VALUES (1, 16, 1012), (1, 16, 1008), (2, 17, 1028), (1, 17, 1003),
       (3, 18, 1012), (1, 18, 1004);
INSERT OR IGNORE INTO GameShop (ItemID, Quantity, TotalPrice)
SELECT ItemID, CASE WHEN IsStackable THEN 30 ELSE 2 END,
       Price * CASE WHEN IsStackable THEN 30 ELSE 2 END
FROM Item WHERE ItemID IN (101, 102, 1002, 1003, 1005, 1006, 1007, 1008,
                           1009, 1010, 1011, 1029, 1030, 1033);
INSERT OR IGNORE INTO MarketListing (ItemID, SellerID, Quantity, Price, StatusID)
SELECT ItemID, 2, CASE WHEN IsStackable THEN 8 ELSE 2 END, ROUND(Price * 0.9), 1
FROM Item WHERE ItemID IN (1008, 1012, 1015, 1017, 1019, 1021, 1024, 1031, 1033)
AND NOT EXISTS (SELECT 1 FROM MarketListing WHERE MarketListing.ItemID = Item.ItemID);

-- Introduce starter stock only for the untouched supplied character.
CREATE TEMP TABLE StarterCharacter AS
SELECT CharacterID FROM Character c
WHERE CharacterID = 1 AND Name = 'Test' AND Level = 1 AND Experience = 0 AND Gold = 1000
AND SaveRevision = 0 AND NOT EXISTS (SELECT 1 FROM InventoryItem WHERE CharacterID = c.CharacterID);
INSERT INTO InventoryItem (CharacterID, ItemID, SlotIndex, Quantity)
SELECT CharacterID, item, slot, qty FROM StarterCharacter
CROSS JOIN (SELECT 1001 AS item, 0 AS slot, 5 AS qty UNION ALL SELECT 1002, 1, 3
            UNION ALL SELECT 1003, 2, 4 UNION ALL SELECT 1004, 3, 3
            UNION ALL SELECT 103, 4, 2 UNION ALL SELECT 1018, 5, 1
            UNION ALL SELECT 1020, 6, 1 UNION ALL SELECT 1013, 24, 1);
INSERT INTO CharacterEquipment (CharacterID, InventoryItemID, SlotID)
SELECT i.CharacterID, i.InventoryItemID, 4 FROM InventoryItem i
JOIN StarterCharacter c ON c.CharacterID = i.CharacterID WHERE i.SlotIndex = 24;
UPDATE Character SET Name = 'Rowan' WHERE CharacterID IN (SELECT CharacterID FROM StarterCharacter);
UPDATE CharacterState SET TotalAttack = 20, TotalSpeed = 10.5
WHERE CharacterID IN (SELECT CharacterID FROM StarterCharacter);
DROP TABLE StarterCharacter;

CREATE TABLE WorldRevision (Singleton INTEGER PRIMARY KEY CHECK (Singleton = 1), Revision INTEGER NOT NULL);
INSERT INTO WorldRevision VALUES (1, 0);

DELETE FROM CharacterQuest WHERE ID NOT IN (
    SELECT MAX(ID) FROM CharacterQuest GROUP BY CharacterID, QuestID
);
CREATE UNIQUE INDEX One_Character_Quest ON CharacterQuest(CharacterID, QuestID);

-- Older saves permitted armor in another armor slot. Return those entries to their pack.
DELETE FROM CharacterEquipment
WHERE EXISTS (
    SELECT 1 FROM InventoryItem b JOIN Item i ON i.ItemID = b.ItemID
    WHERE b.InventoryItemID = CharacterEquipment.InventoryItemID
      AND (i.EquipSlotID IS NOT CharacterEquipment.SlotID OR b.Quantity <> 1)
);

CREATE TRIGGER Equipment_Exact_Slot_Insert BEFORE INSERT ON CharacterEquipment
WHEN NOT EXISTS (
    SELECT 1 FROM InventoryItem b JOIN Item i ON i.ItemID = b.ItemID
    WHERE b.InventoryItemID = NEW.InventoryItemID AND b.CharacterID = NEW.CharacterID
      AND i.EquipSlotID = NEW.SlotID AND b.Quantity = 1
)
BEGIN
    SELECT RAISE(ABORT, 'Item does not fit this equipment slot');
END;
CREATE TRIGGER Equipment_Exact_Slot_Update BEFORE UPDATE ON CharacterEquipment
WHEN NOT EXISTS (
    SELECT 1 FROM InventoryItem b JOIN Item i ON i.ItemID = b.ItemID
    WHERE b.InventoryItemID = NEW.InventoryItemID AND b.CharacterID = NEW.CharacterID
      AND i.EquipSlotID = NEW.SlotID AND b.Quantity = 1
)
BEGIN
    SELECT RAISE(ABORT, 'Item does not fit this equipment slot');
END;
CREATE TRIGGER Equipment_Inventory_Update BEFORE UPDATE OF ItemID, Quantity ON InventoryItem
WHEN EXISTS (
    SELECT 1 FROM CharacterEquipment e JOIN Item i ON i.ItemID = NEW.ItemID
    WHERE e.InventoryItemID = OLD.InventoryItemID AND
          (i.EquipSlotID IS NOT e.SlotID OR NEW.Quantity <> 1)
)
BEGIN
    SELECT RAISE(ABORT, 'Inventory change would invalidate equipped gear');
END;
CREATE TRIGGER Equipment_Catalog_Update BEFORE UPDATE OF EquipSlotID ON Item
WHEN EXISTS (
    SELECT 1 FROM CharacterEquipment e JOIN InventoryItem i ON i.InventoryItemID = e.InventoryItemID
    WHERE i.ItemID = OLD.ItemID AND NEW.EquipSlotID IS NOT e.SlotID
)
BEGIN
    SELECT RAISE(ABORT, 'Slot change would invalidate equipped gear');
END;

CREATE TRIGGER Market_Validate_Insert BEFORE INSERT ON MarketListing
WHEN NOT EXISTS (SELECT 1 FROM Item WHERE ItemID = NEW.ItemID)
  OR NOT EXISTS (SELECT 1 FROM Character WHERE CharacterID = NEW.SellerID)
  OR NEW.Quantity < 0 OR NEW.Price < 1 OR (NEW.StatusID = 1 AND NEW.Quantity < 1)
BEGIN
    SELECT RAISE(ABORT, 'Invalid market listing');
END;
CREATE TRIGGER Market_Validate_Update BEFORE UPDATE ON MarketListing
WHEN NOT EXISTS (SELECT 1 FROM Item WHERE ItemID = NEW.ItemID)
  OR NOT EXISTS (SELECT 1 FROM Character WHERE CharacterID = NEW.SellerID)
  OR NEW.Quantity < 0 OR NEW.Price < 1 OR (NEW.StatusID = 1 AND NEW.Quantity < 1)
BEGIN
    SELECT RAISE(ABORT, 'Invalid market listing');
END;

PRAGMA user_version = 2;
