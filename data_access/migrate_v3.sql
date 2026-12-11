-- Give common materials distinct procedural sprites.
UPDATE Item SET ImagePath = 'gui/assets/items/' || CASE ItemID
    WHEN 1002 THEN 'coal'
    WHEN 1003 THEN 'wood'
    WHEN 1004 THEN 'leather'
    WHEN 1006 THEN 'water'
    WHEN 1011 THEN 'fiber'
    WHEN 1027 THEN 'fish'
    WHEN 1030 THEN 'fish'
END || '.png'
WHERE ItemID IN (1002, 1003, 1004, 1006, 1011, 1027, 1030);
PRAGMA user_version = 3;
