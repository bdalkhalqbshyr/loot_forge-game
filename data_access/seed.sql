-- Original catalog and LootForge starting state.
INSERT INTO "Item_Type" VALUES(1,'Weapon');
INSERT INTO "Item_Type" VALUES(2,'Armor');
INSERT INTO "Item_Type" VALUES(3,'Potion');
INSERT INTO "Item_Type" VALUES(4,'Material');
INSERT INTO "Item_Type" VALUES(5,'Food');
INSERT INTO "Item_Type" VALUES(6,'Accessory');

INSERT INTO "Rarity" VALUES(1,'Common');
INSERT INTO "Rarity" VALUES(2,'Uncommon');
INSERT INTO "Rarity" VALUES(3,'Rare');
INSERT INTO "Rarity" VALUES(4,'Epic');
INSERT INTO "Rarity" VALUES(5,'Legendary');

INSERT INTO "EquipmentSlots" VALUES(1,'Head',2);
INSERT INTO "EquipmentSlots" VALUES(2,'Chest',2);
INSERT INTO "EquipmentSlots" VALUES(3,'Legs',2);
INSERT INTO "EquipmentSlots" VALUES(4,'Weapon',1);
INSERT INTO "EquipmentSlots" VALUES(5,'Shield',2);
INSERT INTO "EquipmentSlots" VALUES(6,'Boots',2);
INSERT INTO "EquipmentSlots" VALUES(7,'Accessory',6);

INSERT INTO "Item" VALUES(101,'Iron Sword',100,5,0,1,1,1,4,'A guild-forged blade with a sturdy leather grip.','gui/assets/items/sword.png');
INSERT INTO "Item" VALUES(102,'Iron Helmet',80,3,0,1,2,1,1,'Protective gear made for long journeys through the ashlands.','gui/assets/items/helmet.png');
INSERT INTO "Item" VALUES(103,'Health Potion',25,1,1,20,3,1,NULL,'A stoppered alchemical draught packed for travel.','gui/assets/items/potion.png');
INSERT INTO "Item" VALUES(1001,'Iron Ore',10,2,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/ore.png');
INSERT INTO "Item" VALUES(1002,'Coal',5,1,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/coal.png');
INSERT INTO "Item" VALUES(1003,'Wood',8,2,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/wood.png');
INSERT INTO "Item" VALUES(1004,'Leather',15,1,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/leather.png');
INSERT INTO "Item" VALUES(1005,'Herb',12,1,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/herb.png');
INSERT INTO "Item" VALUES(1006,'Water',2,1,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/water.png');
INSERT INTO "Item" VALUES(1007,'Mana Herb',25,1,1,50,4,2,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/herb.png');
INSERT INTO "Item" VALUES(1008,'Crystal',50,1,1,30,4,3,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/crystal.png');
INSERT INTO "Item" VALUES(1009,'Wheat',5,1,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/ore.png');
INSERT INTO "Item" VALUES(1010,'Raw Meat',10,2,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/ore.png');
INSERT INTO "Item" VALUES(1011,'Fiber',6,1,1,50,4,1,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/fiber.png');
INSERT INTO "Item" VALUES(1012,'Iron Ingot',30,3,1,50,4,2,NULL,'Smelted iron from the guild crucible. The basis of tempered gear.','gui/assets/items/ingot.png');
INSERT INTO "Item" VALUES(1013,'Wooden Sword',40,4,0,1,1,1,4,'A weapon from the guild arsenal.','gui/assets/items/sword.png');
INSERT INTO "Item" VALUES(1014,'Tempered Iron Sword',100,5,0,1,1,2,4,'The forge quench leaves a dark spine and a bright cutting edge.','gui/assets/items/sword.png');
INSERT INTO "Item" VALUES(1015,'Steel Sword',250,6,0,1,1,3,4,'A weapon from the guild arsenal.','gui/assets/items/sword.png');
INSERT INTO "Item" VALUES(1016,'Leather Helmet',60,2,0,1,2,1,1,'Protective gear made for long journeys through the ashlands.','gui/assets/items/helmet.png');
INSERT INTO "Item" VALUES(1017,'Tempered Iron Helmet',120,4,0,1,2,2,1,'Layered iron plates shelter the brow beneath a hammered crest.','gui/assets/items/helmet.png');
INSERT INTO "Item" VALUES(1018,'Leather Armor',100,5,0,1,2,1,2,'Protective gear made for long journeys through the ashlands.','gui/assets/items/armor.png');
INSERT INTO "Item" VALUES(1019,'Iron Armor',220,8,0,1,2,2,2,'Protective gear made for long journeys through the ashlands.','gui/assets/items/armor.png');
INSERT INTO "Item" VALUES(1020,'Wooden Shield',70,4,0,1,2,1,5,'Protective gear made for long journeys through the ashlands.','gui/assets/items/shield.png');
INSERT INTO "Item" VALUES(1021,'Iron Shield',150,6,0,1,2,2,5,'Protective gear made for long journeys through the ashlands.','gui/assets/items/shield.png');
INSERT INTO "Item" VALUES(1022,'Brewed Health Potion',25,1,1,20,3,1,NULL,'A stoppered alchemical draught packed for travel.','gui/assets/items/potion.png');
INSERT INTO "Item" VALUES(1023,'Mana Potion',35,1,1,20,3,1,NULL,'A stoppered alchemical draught packed for travel.','gui/assets/items/potion.png');
INSERT INTO "Item" VALUES(1024,'Greater Health Potion',70,1,1,20,3,2,NULL,'A stoppered alchemical draught packed for travel.','gui/assets/items/potion.png');
INSERT INTO "Item" VALUES(1025,'Bread',10,1,1,20,5,1,NULL,'A provision for the road and the workshop.','gui/assets/items/food.png');
INSERT INTO "Item" VALUES(1026,'Cooked Meat',20,2,1,20,5,1,NULL,'A provision for the road and the workshop.','gui/assets/items/food.png');
INSERT INTO "Item" VALUES(1027,'Grilled Fish',25,2,1,20,5,1,NULL,'A provision for the road and the workshop.','gui/assets/items/fish.png');
INSERT INTO "Item" VALUES(1028,'Steel Ingot',80,3,1,50,4,3,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/ingot.png');
INSERT INTO "Item" VALUES(1029,'Crystal Dust',40,1,1,50,4,2,NULL,'A material kept in reserve for work at the forge.','gui/assets/items/crystal.png');
INSERT INTO "Item" VALUES(1030,'Fish',12,2,1,50,5,1,NULL,'A provision for the road and the workshop.','gui/assets/items/fish.png');
INSERT INTO "Item" VALUES(1031,'Ember Signet',180,1,0,1,6,3,7,'A copper seal whose ember never quite cools.','gui/assets/items/ring.png');
INSERT INTO "Item" VALUES(1032,'Scout Greaves',115,3,0,1,2,2,3,'Protective gear made for long journeys through the ashlands.','gui/assets/items/greaves.png');
INSERT INTO "Item" VALUES(1033,'Wayfarer Boots',80,2,0,1,2,1,6,'Protective gear made for long journeys through the ashlands.','gui/assets/items/boots.png');
INSERT INTO "Item" VALUES(1034,'Ashen Ward',350,6,0,1,2,4,5,'A dark shield with hammered rays around an obsidian boss.','gui/assets/items/shield.png');
INSERT INTO "Item" VALUES(1035,'Sunken Star',560,1,0,1,6,5,7,'A gold band cut from a relic dredged from the drowned vault.','gui/assets/items/ring.png');

INSERT INTO "ItemStatus" VALUES(101,9,0,0,0.0,1.0);
INSERT INTO "ItemStatus" VALUES(102,0,5,3,0.0,0.0);
INSERT INTO "ItemStatus" VALUES(1013,5,0,0,0.5,0.0);
INSERT INTO "ItemStatus" VALUES(1014,12,0,0,0.0,0.0);
INSERT INTO "ItemStatus" VALUES(1015,25,0,0,0.0,4.0);
INSERT INTO "ItemStatus" VALUES(1016,0,3,2,0.0,0.0);
INSERT INTO "ItemStatus" VALUES(1017,0,8,5,0.0,0.0);
INSERT INTO "ItemStatus" VALUES(1018,0,6,5,0.5,0.0);
INSERT INTO "ItemStatus" VALUES(1019,0,15,10,0.0,0.0);
INSERT INTO "ItemStatus" VALUES(1020,0,5,3,0.0,0.0);
INSERT INTO "ItemStatus" VALUES(1021,0,12,8,0.0,0.0);
INSERT INTO "ItemStatus" VALUES(1031,2,0,4,0.8,6.0);
INSERT INTO "ItemStatus" VALUES(1032,0,5,5,1.2,0.0);
INSERT INTO "ItemStatus" VALUES(1033,0,2,2,2.0,0.0);
INSERT INTO "ItemStatus" VALUES(1034,0,19,15,0.0,2.0);
INSERT INTO "ItemStatus" VALUES(1035,5,3,15,3.0,10.0);

INSERT INTO "Character" VALUES(1,'Rowan',1,0,100,15,10,1000,20,10.0,5.0,100,0);
INSERT INTO "Character" VALUES(2,'Forge Guild',1,0,100,0,0,0,20,10.0,5.0,100,0);

INSERT INTO "CharacterState" VALUES(1,20,10,100,10.5,5.0);

INSERT INTO "InventoryItem" VALUES(1,1,1001,0,5);
INSERT INTO "InventoryItem" VALUES(2,1,1002,1,3);
INSERT INTO "InventoryItem" VALUES(3,1,1003,2,4);
INSERT INTO "InventoryItem" VALUES(4,1,1004,3,3);
INSERT INTO "InventoryItem" VALUES(5,1,103,4,2);
INSERT INTO "InventoryItem" VALUES(6,1,1018,5,1);
INSERT INTO "InventoryItem" VALUES(7,1,1020,6,1);
INSERT INTO "InventoryItem" VALUES(8,1,1013,24,1);

INSERT INTO "CharacterEquipment" VALUES(1,1,8,4);

INSERT INTO "GameShop" VALUES(101,2,200.0);
INSERT INTO "GameShop" VALUES(102,2,160.0);
INSERT INTO "GameShop" VALUES(103,10,250.0);
INSERT INTO "GameShop" VALUES(1001,5,50.0);
INSERT INTO "GameShop" VALUES(1002,30,150.0);
INSERT INTO "GameShop" VALUES(1003,30,240.0);
INSERT INTO "GameShop" VALUES(1004,20,300.0);
INSERT INTO "GameShop" VALUES(1005,30,360.0);
INSERT INTO "GameShop" VALUES(1006,30,60.0);
INSERT INTO "GameShop" VALUES(1007,30,750.0);
INSERT INTO "GameShop" VALUES(1008,30,1500.0);
INSERT INTO "GameShop" VALUES(1009,30,150.0);
INSERT INTO "GameShop" VALUES(1010,30,300.0);
INSERT INTO "GameShop" VALUES(1011,30,180.0);
INSERT INTO "GameShop" VALUES(1029,30,1200.0);
INSERT INTO "GameShop" VALUES(1030,30,360.0);
INSERT INTO "GameShop" VALUES(1033,2,160.0);

INSERT INTO "ListingStatus" VALUES(1,'Active');
INSERT INTO "ListingStatus" VALUES(2,'Sold');
INSERT INTO "ListingStatus" VALUES(3,'Cancelled');
INSERT INTO "ListingStatus" VALUES(4,'Expired');

INSERT INTO "MarketListing" VALUES(1,1008,2,8,45,1);
INSERT INTO "MarketListing" VALUES(2,1012,2,8,27,1);
INSERT INTO "MarketListing" VALUES(3,1015,2,2,225,1);
INSERT INTO "MarketListing" VALUES(4,1017,2,2,108,1);
INSERT INTO "MarketListing" VALUES(5,1019,2,2,198,1);
INSERT INTO "MarketListing" VALUES(6,1021,2,2,135,1);
INSERT INTO "MarketListing" VALUES(7,1024,2,8,63,1);
INSERT INTO "MarketListing" VALUES(8,1031,2,2,162,1);
INSERT INTO "MarketListing" VALUES(9,1033,2,2,72,1);

INSERT INTO "QuestDifficulty" VALUES(1,'Easy',15);
INSERT INTO "QuestDifficulty" VALUES(2,'Medium',10);
INSERT INTO "QuestDifficulty" VALUES(3,'Hard',5);

INSERT INTO "Quest" VALUES(1,'First Hunt','Supply iron ore for the first expedition into the ashlands.',1,1,100,50);
INSERT INTO "Quest" VALUES(2,'Iron Collection','Collect iron ingots for the village blacksmith.',1,2,150,75);
INSERT INTO "Quest" VALUES(3,'Herbalist Request','Deliver mana herbs to the herbalist for a new guild tincture.',2,2,250,120);
INSERT INTO "Quest" VALUES(4,'Arm Yourself','Forge a tempered blade and deliver it to the village armory.',2,3,400,200);
INSERT INTO "Quest" VALUES(5,'Goblin Leader','Supply an iron shield before the guild takes on the goblin leader.',3,4,700,400);
INSERT INTO "Quest" VALUES(6,'Ancient Treasure','Bring crystals to unlock the seal on the drowned vault.',3,6,1200,800);

INSERT INTO "QuestStatus" VALUES(1,'InProgress');
INSERT INTO "QuestStatus" VALUES(2,'Completed');
INSERT INTO "QuestStatus" VALUES(3,'Failed');
INSERT INTO "QuestStatus" VALUES(4,'Abandoned');

INSERT INTO "QuestDependency" VALUES(2,1);
INSERT INTO "QuestDependency" VALUES(3,2);
INSERT INTO "QuestDependency" VALUES(4,3);
INSERT INTO "QuestDependency" VALUES(5,4);
INSERT INTO "QuestDependency" VALUES(6,5);

INSERT INTO "QuestRequirement" VALUES(1,1001,2);
INSERT INTO "QuestRequirement" VALUES(2,1012,2);
INSERT INTO "QuestRequirement" VALUES(3,1007,2);
INSERT INTO "QuestRequirement" VALUES(4,1014,1);
INSERT INTO "QuestRequirement" VALUES(5,1021,1);
INSERT INTO "QuestRequirement" VALUES(6,1008,3);

INSERT INTO "QuestRewards" VALUES(1,1,1002,3);
INSERT INTO "QuestRewards" VALUES(2,2,1007,1);
INSERT INTO "QuestRewards" VALUES(3,3,1031,1);
INSERT INTO "QuestRewards" VALUES(4,4,1032,1);
INSERT INTO "QuestRewards" VALUES(5,5,1034,1);
INSERT INTO "QuestRewards" VALUES(6,6,1035,1);

INSERT INTO "Recipes" VALUES(1,1,5,1012);
INSERT INTO "Recipes" VALUES(2,1,10,1028);
INSERT INTO "Recipes" VALUES(3,1,5,1013);
INSERT INTO "Recipes" VALUES(4,1,15,1014);
INSERT INTO "Recipes" VALUES(5,1,10,1016);
INSERT INTO "Recipes" VALUES(6,1,15,1017);
INSERT INTO "Recipes" VALUES(7,1,10,1020);
INSERT INTO "Recipes" VALUES(8,1,5,1022);
INSERT INTO "Recipes" VALUES(9,1,5,1023);
INSERT INTO "Recipes" VALUES(10,1,10,1024);
INSERT INTO "Recipes" VALUES(11,2,5,1025);
INSERT INTO "Recipes" VALUES(12,1,5,1026);
INSERT INTO "Recipes" VALUES(13,1,10,1018);
INSERT INTO "Recipes" VALUES(14,1,20,1019);
INSERT INTO "Recipes" VALUES(15,1,5,1027);
INSERT INTO "Recipes" VALUES(16,1,12,1031);
INSERT INTO "Recipes" VALUES(17,1,16,1015);
INSERT INTO "Recipes" VALUES(18,1,12,1021);

INSERT INTO "RecipesMaterials" VALUES(1,2,1,1001);
INSERT INTO "RecipesMaterials" VALUES(2,1,1,1002);
INSERT INTO "RecipesMaterials" VALUES(3,2,2,1012);
INSERT INTO "RecipesMaterials" VALUES(4,1,2,1002);
INSERT INTO "RecipesMaterials" VALUES(5,3,3,1003);
INSERT INTO "RecipesMaterials" VALUES(6,2,3,1011);
INSERT INTO "RecipesMaterials" VALUES(7,3,4,1012);
INSERT INTO "RecipesMaterials" VALUES(8,1,4,1003);
INSERT INTO "RecipesMaterials" VALUES(9,3,5,1004);
INSERT INTO "RecipesMaterials" VALUES(10,1,5,1011);
INSERT INTO "RecipesMaterials" VALUES(11,2,6,1012);
INSERT INTO "RecipesMaterials" VALUES(12,1,6,1004);
INSERT INTO "RecipesMaterials" VALUES(13,4,7,1003);
INSERT INTO "RecipesMaterials" VALUES(14,2,7,1004);
INSERT INTO "RecipesMaterials" VALUES(15,2,8,1005);
INSERT INTO "RecipesMaterials" VALUES(16,1,8,1006);
INSERT INTO "RecipesMaterials" VALUES(17,2,9,1007);
INSERT INTO "RecipesMaterials" VALUES(18,1,9,1006);
INSERT INTO "RecipesMaterials" VALUES(19,2,10,1022);
INSERT INTO "RecipesMaterials" VALUES(20,1,10,1029);
INSERT INTO "RecipesMaterials" VALUES(21,2,11,1009);
INSERT INTO "RecipesMaterials" VALUES(22,1,11,1006);
INSERT INTO "RecipesMaterials" VALUES(23,1,12,1010);
INSERT INTO "RecipesMaterials" VALUES(24,5,13,1004);
INSERT INTO "RecipesMaterials" VALUES(25,2,13,1011);
INSERT INTO "RecipesMaterials" VALUES(26,5,14,1012);
INSERT INTO "RecipesMaterials" VALUES(27,3,14,1004);
INSERT INTO "RecipesMaterials" VALUES(28,1,15,1030);
INSERT INTO "RecipesMaterials" VALUES(29,1,16,1012);
INSERT INTO "RecipesMaterials" VALUES(30,1,16,1008);
INSERT INTO "RecipesMaterials" VALUES(31,2,17,1028);
INSERT INTO "RecipesMaterials" VALUES(32,1,17,1003);
INSERT INTO "RecipesMaterials" VALUES(33,3,18,1012);
INSERT INTO "RecipesMaterials" VALUES(34,1,18,1004);

INSERT INTO "WorldRevision" VALUES(1,0);

INSERT INTO Item
    (ItemID, Name, Price, Weight, IsStackable, MaxStack, TypeID, RarityID, Description, ImagePath)
VALUES (1036, 'Fieldstone', 3, 1, 1, 50, 4, 1, 'Stone from the Ashwild. Build walls and bridges with it.', 'gui/assets/items/ore.png'),
       (1037, 'Packed Earth', 1, 1, 1, 50, 4, 1, 'A block of earth for shaping the ground and making trails.', 'gui/assets/items/ore.png');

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
