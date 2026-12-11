-- LootForge SQLite schema.

CREATE TABLE Character (
    CharacterID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL UNIQUE,
    Level INTEGER NOT NULL CHECK (Level >= 1),
    Experience INTEGER NOT NULL CHECK (Experience >= 0),
    BaseHealth INTEGER NOT NULL CHECK (BaseHealth > 0),
    Base_Attack INTEGER NOT NULL CHECK (Base_Attack >= 0),
    BaseDefense INTEGER NOT NULL CHECK (BaseDefense >= 0),
    Gold INTEGER NOT NULL CHECK (Gold >= 0),
    Inventory_Capacity INTEGER NOT NULL CHECK (Inventory_Capacity > 0),
    BaseSpeed REAL NOT NULL DEFAULT 10 CHECK (BaseSpeed >= 0),
    BaseCriticalChance REAL NOT NULL DEFAULT 5 CHECK (BaseCriticalChance BETWEEN 0 AND 100),
    CurrentHealth INTEGER NOT NULL DEFAULT 100 CHECK (CurrentHealth >= 0),
    SaveRevision INTEGER NOT NULL DEFAULT 0 CHECK (SaveRevision >= 0)
);

CREATE TABLE Item_Type (
    TypeID INTEGER PRIMARY KEY,
    TypeName TEXT NOT NULL UNIQUE
);

CREATE TABLE Rarity (
    RarityID INTEGER PRIMARY KEY,
    RarityName TEXT NOT NULL UNIQUE
);

CREATE TABLE EquipmentSlots (
    SlotID INTEGER PRIMARY KEY,
    SlotName TEXT NOT NULL UNIQUE,
    AllowedTypeID INTEGER REFERENCES Item_Type(TypeID)
);

CREATE TABLE CharacterState (
    CharacterID INTEGER PRIMARY KEY,
    TotalAttack INTEGER NOT NULL CHECK (TotalAttack >= 0),
    TotalDefense INTEGER NOT NULL CHECK (TotalDefense >= 0),
    TotalHealth INTEGER NOT NULL CHECK (TotalHealth > 0),
    TotalSpeed REAL NOT NULL DEFAULT 10,
    TotalCriticalChance REAL NOT NULL DEFAULT 5,
    FOREIGN KEY (CharacterID)
        REFERENCES Character(CharacterID)
);

CREATE TABLE Item (
    ItemID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Price INTEGER NOT NULL CHECK (Price >= 0),
    Weight INTEGER NOT NULL CHECK (Weight >= 0),
    IsStackable INTEGER NOT NULL
        CHECK (IsStackable IN (0, 1)),
    MaxStack INTEGER NOT NULL
        CHECK (
            (IsStackable = 1 AND MaxStack >= 1)
            OR
            (IsStackable = 0 AND MaxStack = 1)
        ),
    TypeID INTEGER NOT NULL,
    RarityID INTEGER NOT NULL,
    EquipSlotID INTEGER REFERENCES EquipmentSlots(SlotID),
    Description TEXT NOT NULL DEFAULT '',
    ImagePath TEXT NOT NULL DEFAULT '',
    FOREIGN KEY (TypeID)
        REFERENCES Item_Type(TypeID),
    FOREIGN KEY (RarityID)
        REFERENCES Rarity(RarityID)
);

CREATE TABLE ItemStatus (
    ItemID INTEGER PRIMARY KEY,
    AttackBonus INTEGER NOT NULL CHECK (AttackBonus >= 0),
    DefenseBonus INTEGER NOT NULL CHECK (DefenseBonus >= 0),
    HealthBonus INTEGER NOT NULL CHECK (HealthBonus >= 0),
    SpeedBonus REAL NOT NULL DEFAULT 0,
    CriticalChanceBonus REAL NOT NULL DEFAULT 0,
    FOREIGN KEY (ItemID)
        REFERENCES Item(ItemID)
);

CREATE TABLE Recipes (
    RecipeID INTEGER PRIMARY KEY,
    ResultQuantity INTEGER NOT NULL
        CHECK (ResultQuantity > 0),
    CraftingTime INTEGER NOT NULL
        CHECK (CraftingTime >= 0),
    ResultItem INTEGER NOT NULL,
    FOREIGN KEY (ResultItem)
        REFERENCES Item(ItemID)
);

CREATE TABLE RecipesMaterials (
    ID INTEGER PRIMARY KEY,
    RequiredQuantity INTEGER NOT NULL
        CHECK (RequiredQuantity > 0),
    RecipeID INTEGER NOT NULL,
    RequiredMaterial INTEGER NOT NULL,
    UNIQUE (RecipeID, RequiredMaterial),
    FOREIGN KEY (RecipeID)
        REFERENCES Recipes(RecipeID),
    FOREIGN KEY (RequiredMaterial)
        REFERENCES Item(ItemID)
);

CREATE TABLE ShopTransaction (
    TransactionID INTEGER PRIMARY KEY,
    ItemID INTEGER NOT NULL,
    CharacterID INTEGER NOT NULL,
    Quantity INTEGER NOT NULL
        CHECK (Quantity > 0),
    UnitPrice INTEGER NOT NULL
        CHECK (UnitPrice >= 0),
    TotalPrice INTEGER NOT NULL
        CHECK (TotalPrice = Quantity * UnitPrice),
    Direction TEXT NOT NULL DEFAULT 'Buy' CHECK (Direction IN ('Buy', 'Sell')),
    FOREIGN KEY (ItemID) REFERENCES Item(ItemID),
    FOREIGN KEY (CharacterID) REFERENCES Character(CharacterID)
);

CREATE TABLE QuestRewards (
    ID INTEGER PRIMARY KEY,
    QuestID INTEGER NOT NULL,
    ItemID INTEGER NOT NULL,
    Quantity INTEGER NOT NULL CHECK (Quantity > 0),
    UNIQUE (QuestID, ItemID),
    FOREIGN KEY (QuestID) REFERENCES Quest(QuestID),
    FOREIGN KEY (ItemID) REFERENCES Item(ItemID)
);

CREATE TABLE InventoryItem (
    InventoryItemID INTEGER PRIMARY KEY,
    CharacterID INTEGER NOT NULL,
    ItemID INTEGER NOT NULL,
    SlotIndex INTEGER NOT NULL CHECK (SlotIndex >= 0),
    Quantity INTEGER NOT NULL CHECK (Quantity > 0),
    UNIQUE (CharacterID, SlotIndex),
    UNIQUE (InventoryItemID, CharacterID),
    FOREIGN KEY (CharacterID) REFERENCES Character(CharacterID),
    FOREIGN KEY (ItemID) REFERENCES Item(ItemID)
);

CREATE TABLE CharacterEquipment (
    ID INTEGER PRIMARY KEY,
    CharacterID INTEGER NOT NULL,
    InventoryItemID INTEGER NOT NULL,
    SlotID INTEGER NOT NULL,
    UNIQUE (InventoryItemID),
    UNIQUE (CharacterID, SlotID),
    FOREIGN KEY (InventoryItemID, CharacterID)
        REFERENCES InventoryItem(InventoryItemID, CharacterID),
    FOREIGN KEY (SlotID)
        REFERENCES EquipmentSlots(SlotID)
);

CREATE TABLE ListingStatus (
    StatusID INT PRIMARY KEY,
    StatusName VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE MarketListing (
    ListingID INTEGER PRIMARY KEY,
    ItemID INTEGER,
    SellerID INTEGER,
    Quantity INTEGER NOT NULL DEFAULT 1,
    Price INTEGER NOT NULL DEFAULT 0,
    StatusID INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (StatusID) REFERENCES ListingStatus(StatusID)
);

CREATE TABLE QuestDifficulty (
    DifficultyID INTEGER PRIMARY KEY,
    DifficultyName TEXT NOT NULL UNIQUE,
    DefaultPriority INTEGER NOT NULL DEFAULT 10
);

CREATE TABLE "Quest" (
    QuestID INTEGER PRIMARY KEY,
    Name TEXT NOT NULL,
    Description TEXT,
    DifficultyID INTEGER NOT NULL,
    RequiredLevel INTEGER NOT NULL DEFAULT 1,
    RewardXP INTEGER NOT NULL DEFAULT 0,
    RewardGold INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (DifficultyID) REFERENCES QuestDifficulty(DifficultyID)
);

CREATE TABLE QuestStatus (
    StatusID INTEGER PRIMARY KEY,
    StatusName TEXT NOT NULL UNIQUE
);

CREATE TABLE CharacterQuest (
    ID INTEGER PRIMARY KEY AUTOINCREMENT,
    CharacterID INTEGER NOT NULL,
    QuestID INTEGER NOT NULL,
    StatusID INTEGER NOT NULL DEFAULT 1,
    FOREIGN KEY (CharacterID) REFERENCES Character(CharacterID),
    FOREIGN KEY (QuestID) REFERENCES Quest(QuestID),
    FOREIGN KEY (StatusID) REFERENCES QuestStatus(StatusID)
);

CREATE TABLE GameShop (
    ItemID INTEGER PRIMARY KEY,
    Quantity INTEGER NOT NULL CHECK (Quantity >= 0),
    TotalPrice REAL NOT NULL CHECK (TotalPrice >= 0),
    FOREIGN KEY (ItemID) REFERENCES Item(ItemID) ON DELETE CASCADE
);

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

CREATE UNIQUE INDEX Item_Name_Unique ON Item(Name COLLATE NOCASE);

CREATE TABLE WorldRevision (Singleton INTEGER PRIMARY KEY CHECK (Singleton = 1), Revision INTEGER NOT NULL);

CREATE UNIQUE INDEX One_Character_Quest ON CharacterQuest(CharacterID, QuestID);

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

CREATE TABLE WorldPosition (
    CharacterID INTEGER PRIMARY KEY REFERENCES Character(CharacterID) ON DELETE CASCADE,
    X REAL NOT NULL,
    Y REAL NOT NULL,
    Z REAL NOT NULL,
    Yaw REAL NOT NULL,
    Pitch REAL NOT NULL
);
CREATE TABLE VoxelEdit (
    CharacterID INTEGER NOT NULL REFERENCES Character(CharacterID) ON DELETE CASCADE,
    X INTEGER NOT NULL,
    Y INTEGER NOT NULL CHECK (Y > 0 AND Y <= 35),
    Z INTEGER NOT NULL,
    Block INTEGER NOT NULL CHECK (Block BETWEEN 0 AND 15),
    PRIMARY KEY (CharacterID, X, Y, Z)
);
CREATE TABLE WorldLedger (
    CharacterID INTEGER NOT NULL REFERENCES Character(CharacterID) ON DELETE CASCADE,
    Entry TEXT NOT NULL,
    PRIMARY KEY (CharacterID, Entry)
);

CREATE TABLE QuestObjective (
    QuestID INTEGER NOT NULL REFERENCES Quest(QuestID) ON DELETE CASCADE,
    Position INTEGER NOT NULL,
    Kind TEXT NOT NULL CHECK (Kind IN ('discover', 'vanquish', 'hunt', 'mine', 'build', 'craft', 'light', 'parry', 'evade', 'talk')),
    Target TEXT NOT NULL,
    Amount INTEGER NOT NULL CHECK (Amount > 0),
    Label TEXT NOT NULL,
    Landmark TEXT,
    PRIMARY KEY (QuestID, Position)
);
CREATE TABLE WorldMetric (
    CharacterID INTEGER NOT NULL REFERENCES Character(CharacterID) ON DELETE CASCADE,
    Kind TEXT NOT NULL,
    Target TEXT NOT NULL,
    Count INTEGER NOT NULL CHECK (Count > 0),
    PRIMARY KEY (CharacterID, Kind, Target)
);
CREATE TABLE ActiveQuestFocus (
    CharacterID INTEGER PRIMARY KEY REFERENCES Character(CharacterID) ON DELETE CASCADE,
    QuestID INTEGER NOT NULL REFERENCES Quest(QuestID) ON DELETE CASCADE
);

-- Town trades have their own price lists and stock, independent of the forge shop.
CREATE TABLE VillageOffer (
    Resident TEXT NOT NULL,
    ItemID INTEGER NOT NULL REFERENCES Item(ItemID),
    BuyPrice INTEGER NOT NULL CHECK (BuyPrice >= 0),
    SellPrice INTEGER NOT NULL CHECK (SellPrice >= 0),
    StartingStock INTEGER NOT NULL CHECK (StartingStock >= 0),
    PRIMARY KEY (Resident, ItemID)
);
CREATE TABLE VillageStock (
    Resident TEXT NOT NULL,
    ItemID INTEGER NOT NULL,
    Quantity INTEGER NOT NULL CHECK (Quantity >= 0),
    PRIMARY KEY (Resident, ItemID),
    FOREIGN KEY (Resident, ItemID) REFERENCES VillageOffer(Resident, ItemID)
);
CREATE TABLE VillageReceipt (
    ReceiptID INTEGER PRIMARY KEY,
    CharacterID INTEGER NOT NULL REFERENCES Character(CharacterID) ON DELETE CASCADE,
    Resident TEXT NOT NULL,
    ItemID INTEGER NOT NULL,
    Quantity INTEGER NOT NULL CHECK (Quantity > 0),
    UnitPrice INTEGER NOT NULL CHECK (UnitPrice >= 0),
    Direction TEXT NOT NULL CHECK (Direction IN ('Buy', 'Sell')),
    FOREIGN KEY (Resident, ItemID) REFERENCES VillageOffer(Resident, ItemID)
);
CREATE TABLE QuestGiver (
    QuestID INTEGER PRIMARY KEY REFERENCES Quest(QuestID) ON DELETE CASCADE,
    Resident TEXT NOT NULL
);
