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
INSERT INTO Item
    (ItemID, Name, Price, Weight, IsStackable, MaxStack, TypeID, RarityID, Description, ImagePath)
VALUES (1036, 'Fieldstone', 3, 1, 1, 50, 4, 1, 'Stone from the Ashwild. Build walls and bridges with it.', 'gui/assets/items/ore.png'),
       (1037, 'Packed Earth', 1, 1, 1, 50, 4, 1, 'A block of earth for shaping the ground and making trails.', 'gui/assets/items/ore.png');
PRAGMA user_version = 4;
