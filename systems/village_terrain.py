"""Author small buildings and landmarks on the generated voxel heightfield."""


def build_settlements(block, ground, villages):
    features = {}

    def add(x, y, z, material):
        features.setdefault((x, z), {})[y] = material

    def floor(x, z, width, length, material):
        for xx in range(x, x + width):
            for zz in range(z, z + length):
                add(xx, 4, zz, material)

    def cottage(x, z, width, length, door_side, wall, roof):
        """Place a walkable cottage with an open doorway and stepped roof."""
        floor(x, z, width, length, block.TIMBER)
        for xx in range(width):
            for zz in range(length):
                if xx not in (0, width - 1) and zz not in (0, length - 1):
                    continue
                for y in range(5, 9):
                    gate = (xx == 0 if door_side == -1 else xx == width - 1) and zz == length // 2
                    if gate and y <= 6:
                        continue
                    corner = xx in (0, width - 1) and zz in (0, length - 1)
                    window = (zz in (0, length - 1) and xx in (1, width - 2)
                              or xx in (0, width - 1) and zz in (1, length - 2)) and not corner
                    material = block.TIMBER if corner or y == 8 else block.WINDOW if window and y == 6 else wall
                    add(x + xx, y, z + zz, material)
        for xx in range(-1, width + 1):
            pitch = min(xx + 1, width - xx)
            for zz in range(-1, length + 1):
                add(x + xx, 9 + pitch, z + zz, roof)
                if zz in (0, length - 1) and xx in range(width):
                    for y in range(9, 9 + pitch):
                        add(x + xx, y, z + zz, wall)
        chimney_x = x + 1
        for y in range(9, 13):
            add(chimney_x, y, z + length - 2, block.MORTAR)

    def lamp(x, z):
        level = ground(x, z) + 1
        add(x, level, z, block.MORTAR)
        for y in range(level + 1, level + 3):
            add(x, y, z, block.TIMBER)
        add(x, level + 3, z, block.LANTERN)

    for village in villages:
        x, z = village.x, village.z
        wall = {"willow": block.PLASTER, "copper": block.MORTAR, "lantern": block.BRICKS}[village.style]
        roof = {"willow": block.TERRACOTTA, "copper": block.COPPER, "lantern": block.SLATE}[village.style]
        banner = {"willow": block.FABRIC_TEAL, "copper": block.FABRIC_RUST, "lantern": block.FABRIC_IRIS}[village.style]
        floor(x - 3, z - 3, 7, 7, block.BRICKS)
        for xx in range(-2, 3):
            for zz in range(-7, 8):
                if abs(zz) > 3:
                    add(x + xx, 4, z + zz, block.EARTH)
        if village.style != "willow":
            north = 9 if village.style == "copper" else 5
            cottage(x - 9, z - north, 6, 4, 1, wall, roof)
            cottage(x + 4, z + 1, 5, 6, -1, wall, roof)
            if village.style == "copper":
                cottage(x + 3, z - 8, 4, 4, -1, wall, roof)
            else:
                cottage(x + 5, z - 8, 5, 4, -1, wall, roof)
        else:
            cottage(x - 9, z - 6, 6, 5, 1, wall, roof)
            cottage(x + 4, z + 1, 5, 6, -1, wall, roof)
            # Open market stall and a workbench on the west road.
            floor(x - 5, z + 4, 4, 4, block.TIMBER)
            for xx in (-5, -2):
                for zz in (4, 7):
                    for yy in range(5, 9):
                        add(x + xx, yy, z + zz, block.TIMBER)
            for xx in range(-6, 0):
                for zz in range(3, 9):
                    add(x + xx, 9, z + zz, banner if xx % 2 else wall)
        # Each village has both a public plaza and a recognizable gate.
        for xx in (-3, 3):
            lamp(x + xx, z - 6)
            lamp(x + xx, z + 6)
        for xx in (-5, 5):
            for zz in (-2, 2):
                add(x + xx, 5, z + zz, block.TIMBER)
                add(x + xx, 6, z + zz, banner)
                add(x + xx, 7, z + zz, block.LANTERN)
            for zz in (-1, 0, 1):
                add(x + xx, 8, z + zz, banner)
        for xx in range(3, 7):
            for zz in range(-1, 1):
                add(x + xx, 4, z + zz, block.EARTH)
                if (xx + zz) % 2:
                    add(x + xx, 5, z + zz, block.BLOOM)
        # The cistern is off the walking loop, but visible from the square.
        for xx in (3, 4, 5):
            for zz in (-4, -3, -2):
                add(x + xx, 5, z + zz, block.WATER if xx == 4 and zz == -3 else block.MORTAR)

    # Carve the water beneath the plank crossing and leave both banks walkable.
    for xx in range(-21, -18):
        for zz in range(17, 28):
            add(xx, 1, zz, block.WATER)
            add(xx, 2, zz, block.WATER)
            for yy in range(3, ground(xx, zz) + 1):
                add(xx, yy, zz, block.AIR)
    for xx in range(-23, -16):
        for zz in range(20, 24):
            add(xx, 4, zz, block.TIMBER)
            if zz == 20 or zz == 23:
                add(xx, 5, zz, block.TIMBER)
    lamp(-22, 19)
    lamp(-17, 23)
    for xx in range(-29, -23):
        for zz in range(-8, -3):
            if (xx + zz) % 3 == 0:
                add(xx, ground(xx, zz) + 1, zz, block.BLOOM)
    lamp(-25, -5)

    # Chime Quarry's exposed faces are distinct from the ordinary hills.
    for zz in range(14, 20):
        for xx in (33, 38):
            for yy in range(5, 9):
                add(xx, yy, zz, block.CRYSTAL if (zz + yy) % 5 == 0 else block.STONE)
    for xx, yy, zz in ((34, 5, 18), (36, 5, 17), (37, 5, 19)):
        add(xx, yy, zz, block.CRYSTAL)
    lamp(34, 14)

    # Lanternrest's trail gains an actual elevated crossing and a slate cupola.
    for xx in range(19, 27):
        for zz in (-61, -60, -59):
            add(xx, 4, zz, block.TIMBER)
            if zz != -60 and xx % 2:
                add(xx, 5, zz, block.TIMBER)
    lamp(20, -62)
    lamp(26, -58)
    cottage(18, -75, 5, 5, -1, block.MORTAR, block.SLATE)
    for xx, zz in ((18, -72), (21, -74), (18, -75)):
        add(xx, 12, zz, block.COPPER)
    lamp(17, -71)
    for xx, zz in ((23, -78), (26, -78), (25, -79), (27, -76)):
        add(xx, ground(xx, zz) + 1, zz, block.CRYSTAL)
    lamp(24, -76)
    return features
