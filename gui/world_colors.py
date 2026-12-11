"""Shared terrain palette for the 3D meshes and the map."""

from systems.world_terrain import Block

BLOCK_COLORS = {
    Block.AIR: (100, 122, 95), Block.MEADOW: (104, 146, 77), Block.EARTH: (139, 101, 69),
    Block.STONE: (117, 113, 110), Block.WOOD: (149, 103, 64), Block.LEAVES: (74, 125, 70),
    Block.IRON: (158, 124, 103), Block.COAL: (84, 84, 89), Block.CRYSTAL: (160, 122, 204),
    Block.SAND: (204, 180, 124), Block.WATER: (90, 151, 174), Block.BRICKS: (135, 130, 123),
    Block.EMBERSTONE: (251, 174, 78), Block.BEDROCK: (67, 65, 63),
    Block.NEEDLES: (52, 111, 88), Block.BLOOM: (231, 173, 89),
    Block.PLASTER: (222, 202, 164), Block.TERRACOTTA: (163, 91, 64), Block.SLATE: (87, 100, 123),
    Block.WINDOW: (113, 167, 177), Block.FABRIC_TEAL: (70, 151, 131), Block.FABRIC_RUST: (185, 104, 69),
    Block.FABRIC_IRIS: (126, 104, 172), Block.TIMBER: (109, 77, 55), Block.MORTAR: (166, 141, 118),
    Block.LANTERN: (255, 186, 82), Block.COPPER: (117, 153, 125),
}
