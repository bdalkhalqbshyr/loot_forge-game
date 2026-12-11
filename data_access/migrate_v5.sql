CREATE TABLE QuestObjective (
    QuestID INTEGER NOT NULL REFERENCES Quest(QuestID) ON DELETE CASCADE,
    Position INTEGER NOT NULL,
    Kind TEXT NOT NULL CHECK (Kind IN ('discover', 'vanquish', 'hunt', 'mine', 'build', 'craft', 'light', 'parry', 'evade')),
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

-- New catalog and journal content.
INSERT INTO Item
    (ItemID, Name, Price, Weight, IsStackable, MaxStack, TypeID, RarityID, EquipSlotID, Description, ImagePath)
VALUES (1038, 'Bellkeeper Clasp', 310, 1, 0, 1, 6, 4, 7,
       'The guild melted the old Foundry seal into this quicksilver clasp. It hums when you lift your guard.',
       'gui/assets/items/ring.png');
INSERT INTO ItemStatus (ItemID, AttackBonus, DefenseBonus, HealthBonus, SpeedBonus, CriticalChanceBonus)
VALUES (1038, 4, 3, 18, 1.5, 6);
INSERT INTO Quest (QuestID, Name, Description, DifficultyID, RequiredLevel, RewardXP, RewardGold)
VALUES (7, 'Beyond the Ember Gate', 'Scout Cinderwatch Ruin and clear a Mossling from the old road.', 1, 1, 55, 35),
       (8, 'Tools of the Trail', 'Bring raw material out of the Ashwild and put the forge to work.', 1, 1, 45, 30),
       (9, 'A Bridge for Nobody', 'The guild will take any excuse for a new bridge. Place four blocks beyond camp to start your own build.', 1, 1, 40, 25),
       (10, 'Stand Your Ground', 'Read an enemy wind-up and raise your guard just before the strike lands.', 2, 1, 45, 35),
       (11, 'Cinderwatch Beacon', 'Defeat the Ruin Warden and light the old signal at Cinderwatch.', 2, 1, 95, 70),
       (12, 'The Glassroot Signal', 'A Cinder Imp has claimed the grove. Find the signal and send word back to the guild.', 2, 2, 120, 90),
       (13, 'A Voice in the Gate', 'Light the signal at the Broken Gate after facing the warden that guards it.', 3, 3, 165, 120),
       (14, 'Bread for the Road', 'Bake two loaves for the scouts. The quartermaster sells wheat and water if you need them.', 1, 1, 40, 25),
       (15, 'The Bell Under Stone', 'The Bellkeeper is awake beneath the Foundry steps. Silence it and light the northern signal.', 3, 4, 280, 185),
       (16, 'The Long Way Home', 'Slip past two incoming blows by dodging as they land.', 2, 2, 70, 45);
INSERT INTO QuestDependency (QuestID, PrerequisiteID)
VALUES (11, 7), (12, 11), (13, 12), (15, 13), (16, 7);
INSERT INTO QuestRequirement (QuestID, ItemID, Quantity)
VALUES (14, 1025, 2);
INSERT INTO QuestRewards (QuestID, ItemID, Quantity)
VALUES (7, 1003, 4), (8, 1002, 3), (9, 1036, 6), (10, 103, 2),
       (11, 1033, 1), (12, 1031, 1), (13, 1021, 1), (14, 103, 2),
       (15, 1038, 1), (16, 1024, 1);
INSERT INTO QuestObjective (QuestID, Position, Kind, Target, Amount, Label, Landmark)
VALUES (7, 1, 'discover', 'watchtower', 1, 'Discover Cinderwatch Ruin', 'watchtower'),
       (7, 2, 'hunt', 'moss', 1, 'Defeat a Mossling', NULL),
       (8, 1, 'mine', '1001', 2, 'Mine Iron Ore in the Ashwild', NULL),
       (8, 2, 'craft', '1012', 1, 'Smelt an Iron Ingot', NULL),
       (9, 1, 'build', '*', 4, 'Place blocks in four different spots', NULL),
       (10, 1, 'parry', '*', 1, 'Parry an incoming strike', NULL),
       (11, 1, 'vanquish', 'ruin-warden', 1, 'Defeat the Ruin Warden', 'watchtower'),
       (11, 2, 'light', 'watchtower', 1, 'Light the Cinderwatch beacon', 'watchtower'),
       (12, 1, 'discover', 'grove', 1, 'Discover Glassroot Grove', 'grove'),
       (12, 2, 'vanquish', 'glassroot-imp', 1, 'Defeat the Glassroot Imp', 'grove'),
       (12, 3, 'light', 'grove', 1, 'Light the Glassroot beacon', 'grove'),
       (13, 1, 'vanquish', 'broken-gate-warden', 1, 'Defeat the Gate Warden', 'arch'),
       (13, 2, 'light', 'arch', 1, 'Light the Broken Gate beacon', 'arch'),
       (14, 1, 'craft', '1025', 2, 'Bake two loaves of Bread', NULL),
       (15, 1, 'discover', 'foundry', 1, 'Discover the Silent Foundry', 'foundry'),
       (15, 2, 'vanquish', 'bellkeeper', 1, 'Defeat the Bellkeeper', 'foundry'),
       (15, 3, 'light', 'foundry', 1, 'Light the Foundry beacon', 'foundry'),
       (16, 1, 'evade', '*', 2, 'Dodge two incoming strikes', NULL);

-- Upgrade ledger entries whose creature type is known, preserving earlier victories.
INSERT INTO WorldMetric (CharacterID, Kind, Target, Count)
SELECT CharacterID, 'hunt', 'moss', COUNT(*) FROM WorldLedger
WHERE Entry IN ('foe:meadow-moss', 'foe:ruin-moss') GROUP BY CharacterID;
PRAGMA user_version = 5;
