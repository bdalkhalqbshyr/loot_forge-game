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

-- Existing expedition databases need the wider objective vocabulary.
ALTER TABLE QuestObjective RENAME TO LegacyQuestObjective;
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
INSERT INTO QuestObjective SELECT * FROM LegacyQuestObjective;
DROP TABLE LegacyQuestObjective;

-- Village catalog and resident commissions.
INSERT INTO Item (ItemID, Name, Price, Weight, IsStackable, MaxStack, TypeID, RarityID, EquipSlotID, Description, ImagePath)
VALUES (1039, 'Chime Notchblade', 185, 4, 0, 1, 1, 3, 4,
        'Iona forged a line of quarry silver into the spine. It rings softly after a parry.', 'gui/assets/items/sword.png'),
       (1040, 'Windcall Compass', 235, 1, 0, 1, 6, 3, 7,
        'Sable carved this compass from a fragment of the Galespan marker. It points through fog.', 'gui/assets/items/ring.png');
INSERT INTO ItemStatus (ItemID, AttackBonus, DefenseBonus, HealthBonus, SpeedBonus, CriticalChanceBonus)
VALUES (1039, 17, 0, 0, 0.45, 4), (1040, 1, 2, 8, 1.70, 4);

INSERT INTO VillageOffer (Resident, ItemID, BuyPrice, SellPrice, StartingStock)
VALUES ('mara', 1025, 9, 5, 18), ('mara', 103, 23, 12, 8), ('mara', 1005, 12, 8, 12),
       ('mara', 1003, 9, 5, 15), ('mara', 1036, 4, 2, 24), ('mara', 1020, 65, 36, 1),
       ('iona', 1001, 10, 7, 20), ('iona', 1002, 6, 4, 16), ('iona', 1012, 32, 20, 10),
       ('iona', 1019, 210, 114, 1), ('iona', 1021, 140, 80, 2), ('iona', 1039, 183, 97, 1),
       ('bran', 1025, 8, 5, 20), ('bran', 103, 22, 13, 6), ('bran', 1006, 3, 1, 12), ('bran', 1009, 6, 4, 10),
       ('nera', 1033, 74, 43, 2), ('nera', 1008, 46, 32, 10), ('nera', 1024, 68, 34, 6),
       ('nera', 1025, 11, 6, 15), ('nera', 1011, 7, 4, 16), ('nera', 1005, 13, 9, 8);

INSERT INTO Quest (QuestID, Name, Description, DifficultyID, RequiredLevel, RewardXP, RewardGold)
VALUES (17, 'The Letter at Moonwater', 'Mara left a letter behind. Find her courier Fen at the Moonwater Ford crossing and tell him to check his bag.', 1, 1, 55, 40),
       (18, 'An Orchard''s Worth', 'Visit Hushleaf Orchard and bring Tovin three herbs. He wants a reason to check the old trees again.', 1, 1, 45, 30),
       (19, 'Copper on Credit', 'Mara needs word from a smith about the next wagon. Find Iona at Copperwick and report back.', 1, 1, 70, 50),
       (20, 'The Listening Quarry', 'Iona heard more than an echo in Chime Quarry. Find the quarry and drive out the scrapper.', 2, 2, 105, 75),
       (21, 'The High Road', 'Carry Bran’s message to Nera in Lanternrest. Take the ridge road north and bring her route advice back to Copperwick.', 2, 2, 105, 60),
       (22, 'An Unfinished Map', 'Nera needs bearings from Windcall Observatory. Follow the lanterns north and speak to Sable about the chart.', 2, 3, 115, 65),
       (23, 'Under Galespan', 'Sable wants the old bridge marked before this survey goes home. Visit Galespan Bridge to inspect the old span, then return to Sable.', 2, 3, 145, 95),
       (24, 'Tools at Dusk', 'Orrin needs new crystal lenses for the ridge lamps. Find Skyglass Shelf and bring two crystals back to Lanternrest.', 2, 2, 75, 55);
INSERT INTO QuestGiver VALUES (17, 'mara'), (18, 'tovin'), (19, 'mara'), (20, 'iona'),
       (21, 'bran'), (22, 'nera'), (23, 'sable'), (24, 'orrin');
INSERT INTO QuestDependency (QuestID, PrerequisiteID)
VALUES (19, 17), (20, 19), (21, 20), (22, 21), (23, 22);
INSERT INTO QuestRequirement (QuestID, ItemID, Quantity)
VALUES (18, 1005, 3), (24, 1008, 2);
INSERT INTO QuestRewards (QuestID, ItemID, Quantity)
VALUES (17, 1025, 2), (18, 103, 2), (19, 1002, 4), (20, 1039, 1),
       (21, 103, 2), (22, 1024, 1), (23, 1040, 1), (24, 1036, 8);
INSERT INTO QuestObjective (QuestID, Position, Kind, Target, Amount, Label, Landmark)
VALUES (17, 1, 'discover', 'moonwater', 1, 'Cross to Moonwater Ford', 'moonwater'),
       (17, 2, 'talk', 'fen', 1, 'Speak to Fen Quill', 'moonwater'),
       (18, 1, 'discover', 'orchard', 1, 'Find Hushleaf Orchard', 'orchard'),
       (19, 1, 'discover', 'copperwick', 1, 'Reach Copperwick', 'copperwick'),
       (19, 2, 'talk', 'iona', 1, 'Speak to Iona Flint', 'copperwick'),
       (20, 1, 'discover', 'quarry', 1, 'Find Chime Quarry', 'quarry'),
       (20, 2, 'vanquish', 'quarry-scrapper', 1, 'Defeat the quarry scrapper', 'quarry'),
       (21, 1, 'discover', 'lanternrest', 1, 'Reach Lanternrest', 'lanternrest'),
       (21, 2, 'talk', 'nera', 1, 'Speak to Nera Vale', 'lanternrest'),
       (22, 1, 'discover', 'windcall', 1, 'Find Windcall Observatory', 'windcall'),
       (22, 2, 'talk', 'sable', 1, 'Ask Sable Noake for bearings', 'windcall'),
       (23, 1, 'discover', 'galespan', 1, 'Inspect Galespan Bridge', 'galespan'),
       (24, 1, 'discover', 'skyglass', 1, 'Climb to Skyglass Shelf', 'skyglass'),
       (24, 2, 'mine', '1008@skyglass', 2, 'Mine two crystals at Skyglass Shelf', 'skyglass');

PRAGMA user_version = 6;
