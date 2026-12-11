ALTER TABLE Character ADD COLUMN BaseSpeed REAL NOT NULL DEFAULT 10 CHECK (BaseSpeed >= 0);
ALTER TABLE Character ADD COLUMN BaseCriticalChance REAL NOT NULL DEFAULT 5 CHECK (BaseCriticalChance BETWEEN 0 AND 100);
ALTER TABLE Character ADD COLUMN CurrentHealth INTEGER NOT NULL DEFAULT 100 CHECK (CurrentHealth >= 0);
ALTER TABLE Character ADD COLUMN SaveRevision INTEGER NOT NULL DEFAULT 0 CHECK (SaveRevision >= 0);
UPDATE Character SET CurrentHealth = COALESCE(
    (SELECT TotalHealth FROM CharacterState WHERE CharacterState.CharacterID = Character.CharacterID),
    BaseHealth
);
ALTER TABLE CharacterState ADD COLUMN TotalSpeed REAL NOT NULL DEFAULT 10;
ALTER TABLE CharacterState ADD COLUMN TotalCriticalChance REAL NOT NULL DEFAULT 5;
ALTER TABLE Item ADD COLUMN EquipSlotID INTEGER REFERENCES EquipmentSlots(SlotID);
ALTER TABLE Item ADD COLUMN Description TEXT NOT NULL DEFAULT '';
ALTER TABLE Item ADD COLUMN ImagePath TEXT NOT NULL DEFAULT '';
ALTER TABLE ItemStatus ADD COLUMN SpeedBonus REAL NOT NULL DEFAULT 0;
ALTER TABLE ItemStatus ADD COLUMN CriticalChanceBonus REAL NOT NULL DEFAULT 0;
UPDATE Item SET EquipSlotID = 4 WHERE TypeID = 1;
UPDATE Item SET EquipSlotID = 1 WHERE lower(Name) LIKE '%helmet';
UPDATE Item SET EquipSlotID = 2 WHERE lower(Name) LIKE '%armor';
UPDATE Item SET EquipSlotID = 5 WHERE lower(Name) LIKE '%shield';
ALTER TABLE ShopTransaction ADD COLUMN Direction TEXT NOT NULL DEFAULT 'Buy' CHECK (Direction IN ('Buy', 'Sell'));

ALTER TABLE MarketTransaction RENAME TO LegacyMarketTransaction;
CREATE TABLE MarketTransaction (
    TransactionID INTEGER PRIMARY KEY,
    TotalPrice INTEGER NOT NULL CHECK (TotalPrice >= 0),
    SellerCharacterID INTEGER NOT NULL REFERENCES Character(CharacterID),
    BuyerCharacterID INTEGER NOT NULL REFERENCES Character(CharacterID),
    ListingID INTEGER NOT NULL REFERENCES MarketListing(ListingID),
    Quantity INTEGER NOT NULL CHECK (Quantity > 0),
    UnitPrice INTEGER NOT NULL CHECK (UnitPrice >= 0),
    CHECK (SellerCharacterID <> BuyerCharacterID),
    CHECK (TotalPrice = Quantity * UnitPrice)
);
INSERT INTO MarketTransaction (TransactionID, TotalPrice, SellerCharacterID, BuyerCharacterID, ListingID, Quantity, UnitPrice)
SELECT TransactionID, TotalPrice, SellerCharacterID, BuyerCharacterID, ListingID, 1, TotalPrice
FROM LegacyMarketTransaction;
DROP TABLE LegacyMarketTransaction;

CREATE TABLE MarketDemand (
    ItemID INTEGER PRIMARY KEY REFERENCES Item(ItemID),
    RecentDemand INTEGER NOT NULL
);
CREATE TABLE QuestDependency (
    QuestID INTEGER NOT NULL REFERENCES Quest(QuestID),
    PrerequisiteID INTEGER NOT NULL REFERENCES Quest(QuestID),
    PRIMARY KEY (QuestID, PrerequisiteID),
    CHECK (QuestID <> PrerequisiteID)
);
CREATE TABLE QuestRequirement (
    QuestID INTEGER NOT NULL REFERENCES Quest(QuestID),
    ItemID INTEGER NOT NULL REFERENCES Item(ItemID),
    Quantity INTEGER NOT NULL CHECK (Quantity > 0),
    PRIMARY KEY (QuestID, ItemID)
);
INSERT OR IGNORE INTO Character
(CharacterID, Name, Level, Experience, BaseHealth, Base_Attack, BaseDefense, Gold, Inventory_Capacity)
VALUES (2, 'Forge Guild', 1, 0, 100, 0, 0, 0, 20);
PRAGMA user_version = 1;
