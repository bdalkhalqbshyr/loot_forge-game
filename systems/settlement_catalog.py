"""Original settlements, local routes, residents, and conversation topics."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Settlement:
    key: str
    name: str
    x: int
    z: int
    style: str
    accent: str


@dataclass(frozen=True)
class Resident:
    key: str
    name: str
    role: str
    home: str
    coat: str
    skin: str
    hair: str
    routes: tuple
    greeting: str
    topics: tuple


VILLAGES = (
    Settlement("willowcross", "Willowcross", -15, 5, "willow", "#72bba2"),
    Settlement("copperwick", "Copperwick", 21, 8, "copper", "#e19861"),
    Settlement("lanternrest", "Lanternrest", 10, -53, "lantern", "#a99dd9"),
)

OUTPOSTS = (
    ("moonwater", "Moonwater Ford", -20, 22),
    ("orchard", "Hushleaf Orchard", -25, -6),
    ("quarry", "Chime Quarry", 35, 17),
    ("galespan", "Galespan Bridge", 23, -60),
    ("windcall", "Windcall Observatory", 17, -70),
    ("skyglass", "Skyglass Shelf", 25, -78),
)

VILLAGE_KEYS = {village.key: village for village in VILLAGES}
VILLAGE_SITES = tuple((v.key, v.name, v.x, v.z) for v in VILLAGES)
SOCIAL_SITES = VILLAGE_SITES + OUTPOSTS
BY_SITE = {key: (name, x, z) for key, name, x, z in SOCIAL_SITES}

# Cardinal road segments join plazas and trails. The old beacon road stays intact.
ROADS = (
    (-15, 5, -15, 22), (-15, 22, -20, 22),
    (-15, 5, -25, 5), (-25, 5, -25, -6),
    (21, 5, 21, 17), (21, 17, 35, 17),
    (21, 8, 28, 8), (28, 8, 28, -46), (28, -46, 10, -46), (10, -46, 10, -53),
    (0, -44, 10, -44), (10, -44, 10, -53),
    (10, -53, 10, -60), (10, -60, 23, -60),
    (17, -60, 17, -70), (17, -70, 17, -76), (17, -76, 25, -76), (25, -76, 25, -78),
)

RESIDENTS = (
    Resident(
        "mara", "Mara Reed", "Quartermaster", "willowcross", "#568f85", "#b88066", "#482f33",
        ((-16.5, 5.5), (-15.1, 5.5), (-15.1, 7.5), (-16.5, 7.5)),
        "Welcome to Willowcross. If you heard a kettle whistle, that was my shop. If you heard three, Tovin has borrowed it again.",
        (("What do you sell?", "I keep food, fieldstones, spare shields, and whatever travelers bring back. I pay a little extra for herbs."),
         ("Where should I start?", "Follow the south path to Moonwater Ford. Fen took the letter bag, but left the letter I actually needed him to carry."),
         ("Tell me about the road.", "Copperwick sits east along the old road. Ask for Iona. If her hammer has gone quiet, she’s probably eating lunch.")),
    ),
    Resident(
        "tovin", "Tovin Moss", "Orchard keeper", "willowcross", "#9c8751", "#d2a172", "#5e4742",
        ((-12.6, 7.5), (-12.6, 4.3), (-14.2, 4.3), (-14.2, 7.5)),
        "I've named every apple tree here. The one that keeps leaning over the fence is Trouble.",
        (("What grows here?", "Herbs grow along the river grass. Hushleaf Orchard to the northwest is wilder, with better herbs and less advice from the trees."),
         ("How is the village?", "We leave lamps on at the bridge. It keeps the late travelers on the road and the frogs critical of our lighting.")),
    ),
    Resident(
        "fen", "Fen Quill", "Ford courier", "moonwater", "#b08358", "#8f604b", "#392e39",
        ((-20.5, 21.5), (-19.5, 21.5), (-19.5, 22.6), (-20.5, 22.6)),
        "The ford is shallow, the bag is dry, and the goose insists it was here first. Who sent you?",
        (("Mara sent me.", "She was right about the missing letter. Tell her I can carry it as soon as these wet boots stop arguing with each other."),
         ("Where can I cross?", "Cross on the planks. Take the south trail back to the junction and then turn north for Willowcross.")),
    ),
    Resident(
        "iona", "Iona Flint", "Copperwick smith", "copperwick", "#a05742", "#966350", "#332f3b",
        ((19.8, 8.5), (21.5, 8.5), (21.5, 7.0), (19.8, 7.0)),
        "Mind the tongs. They’ve claimed more sleeves than the Ashwild has.",
        (("Show me your work.", "I buy ore and coal, and sell forge stock and gear. Prices are set here at the anvil."),
         ("What is Chime Quarry?", "East, then south. The rock rings when you strike it. Something down there has been ringing back."),
         ("Who lives up north?", "The ridge road leads to Lanternrest. Nera maps the paths, and Orrin keeps lamps beside the climbs.")),
    ),
    Resident(
        "bran", "Bran Cask", "Publican", "copperwick", "#748f67", "#d8a887", "#604238",
        ((23.6, 9.4), (23.6, 7.2), (22.4, 7.2), (22.4, 9.4)),
        "A bed, a loaf, a chair with only three good legs. Copperwick has everything.",
        (("How far is Lanternrest?", "Follow the eastern ridge road north, then turn west at the high crossing. It’s a long walk, so leave with a full pack and a little patience."),
         ("Any rumors?", "Someone heard the quarry ringing at dawn. Iona claims it’s the rock. The rock hasn’t come in to settle the bill.")),
    ),
    Resident(
        "nera", "Nera Vale", "Cartographer", "lanternrest", "#7f74a7", "#b98166", "#39334a",
        ((9.0, -52.5), (10.9, -52.5), (10.9, -53.8), (9.0, -53.8)),
        "You made it up the ridge. Set your pack down, unless it’s holding you up.",
        (("What are you mapping?", "Sable watches the sky from Windcall Observatory. Follow the lamps north and cross east after the junction."),
         ("Do you trade?", "I sell boots, dried food, and travel materials. Bring me spare maps’ worth of herbs and crystals.")),
    ),
    Resident(
        "orrin", "Orrin Wick", "Lamplighter", "lanternrest", "#a47b49", "#8c6458", "#c1aba2",
        ((12.7, -50.4), (12.7, -55.4), (12.15, -55.4), (12.15, -50.4)),
        "Keep to the lantern side of the path. I lit those with my own hands and only burnt one glove.",
        (("What fuels the lamps?", "Skyglass bends the light. There’s a shelf beyond Windcall where it grows straight out of the stone."),
         ("How is the crossing?", "Galespan creaks when the wind turns, but the new boards are sound. Sable is probably on the far side.")),
    ),
    Resident(
        "sable", "Sable Noake", "Observatory surveyor", "windcall", "#728ca7", "#d2a287", "#473746",
        ((17.5, -69.0), (18.8, -69.0), (18.8, -68.0), (17.5, -68.0)),
        "If you’ve come to ask what’s beyond the ridge, you’re standing in it.",
        (("Nera sent me.", "The weather cleared yesterday. I took bearings from the bridge and marked a route back to Lanternrest."),
         ("Where next?", "Visit Galespan on your way back. The lamps show the old span below the struts. I can add that to Nera’s chart when you return.")),
    ),
)
PEOPLE = {resident.key: resident for resident in RESIDENTS}


def in_settlement(x, z, extra=0):
    """Return the settlement containing a position, including its outer lanes."""
    return next((village for village in VILLAGES
                 if max(abs(x - village.x), abs(z - village.z)) <= 7 + extra), None)


def trail_distance(x, z):
    """Chebyshev distance to the nearest authored road, for gentle terrain ramps."""
    return min(
        max(min(ax, bx) - x, x - max(ax, bx), min(az, bz) - z, z - max(az, bz), 0)
        for ax, az, bx, bz in ROADS
    )
