"""The two tavern games. Views are immutable and every input is checked."""

from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Trinket:
    name: str
    icon: str
    color: str
    remark: str


TRINKETS = (
    Trinket("Grumpy crystal", "crystal", "#bca3f3", "It was having a perfectly good sulk."),
    Trinket("Midnight snack", "fish", "#9fc9d7", "It has three more appointments before breakfast."),
    Trinket("Suspicious stew", "potion", "#f3a097", "The ladle filed for hazard pay."),
    Trinket("Left boots", "boots", "#e9b088", "Finally, a pair for the guild’s worst dancer."),
    Trinket("Royal onion ring", "ring", "#f6ca7b", "Its Majesty requests a side of fries."),
    Trinket("Emergency loaf", "food", "#d4ca94", "In case of dragons, break bread."),
)


@dataclass(frozen=True)
class MatchView:
    cards: tuple
    turns: int
    pairs: int
    total_pairs: int
    started: bool
    mismatch: bool
    finished: bool
    message: str


class MimicMatch:
    """Reveal pairs on a shuffled 12-card board. A mismatch locks input until covered."""

    def __init__(self, rng=None):
        self.rng = rng if rng is not None else Random()
        self.deck = []
        self.flipped = []
        self.paired = set()
        self.turns = 0
        self.message = "Start a new round to see what the chest is hiding."

    def start(self):
        self.deck = list(TRINKETS) * 2
        self.rng.shuffle(self.deck)
        self.flipped.clear()
        self.paired.clear()
        self.turns = 0
        self.message = "Turn over two cards. Find all six pairs."
        return self.view()

    def flip(self, index):
        if (not self.deck or type(index) is not int or not 0 <= index < len(self.deck)
                or index in self.paired or index in self.flipped or len(self.flipped) == 2):
            return self.view()
        self.flipped.append(index)
        trinket = self.deck[index]
        self.message = f"{trinket.name}. Find its twin."
        if len(self.flipped) == 2:
            self.turns += 1
            first, second = self.flipped
            if self.deck[first] == self.deck[second]:
                self.paired.update(self.flipped)
                self.flipped.clear()
                self.message = trinket.remark
                if len(self.paired) == len(self.deck):
                    self.message = f"You emptied the mimic in {self.turns} turns. It would like a receipt."
            else:
                self.message = "Different trinkets. The chest is trying very hard to look innocent."
        return self.view()

    def cover(self):
        if len(self.flipped) == 2:
            self.flipped.clear()
            self.message = "Cards covered. Think you remember where they were?"
        return self.view()

    def view(self):
        size = len(TRINKETS) * 2
        cards = tuple(
            (self.deck[index], "paired" if index in self.paired else "revealed")
            if index in self.flipped or index in self.paired else (None, "hidden")
            for index in range(size)
        )
        return MatchView(cards, self.turns, len(self.paired) // 2, len(TRINKETS), bool(self.deck),
                         len(self.flipped) == 2, len(self.paired) == size, self.message)


@dataclass(frozen=True)
class ShiftView:
    tiles: tuple
    wave: int
    total_waves: int
    score: int
    streak: int
    hits: int
    state: str
    practice: bool
    resolved: bool
    delay_ms: int
    message: str


class GoblinShift:
    """Resolve one strike per wave, with consecutive hits increasing the award."""

    TOTAL_WAVES = 15
    EMPTY = ("empty",) * 9
    GOBLINS = ("green", "plum", "moss")
    MISSES = (
        "You bonked a barrel. The barrel is considering legal action.",
        "That was an excellent swing at absolutely nothing.",
        "The goblin ducked. It’s calling this a management technique.",
    )

    def __init__(self, rng=None):
        self.rng = rng if rng is not None else Random()
        self.practice = False
        self.tiles = self.EMPTY
        self.wave = self.score = self.streak = self.hits = 0
        self.resolved = False
        self.state = "ready"
        self.message = "The pantry is suspiciously quiet."

    def start(self, practice=False):
        self.practice = practice
        self.wave = self.score = self.streak = self.hits = 0
        self.state = "playing"
        return self.next_wave()

    def next_wave(self):
        if self.state != "playing":
            return self.view()
        previous_miss = self.wave > 0 and not self.resolved
        if previous_miss:
            self.streak = 0
        if self.wave == self.TOTAL_WAVES:
            self.finish()
            return self.view()
        self.wave += 1
        self.resolved = False
        target, foreman = self.rng.sample(range(9), 2)
        tiles = list(self.EMPTY)
        tiles[target] = self.rng.choice(self.GOBLINS)
        if self.wave % 3 != 0:
            tiles[foreman] = "foreman"
        self.tiles = tuple(tiles)
        self.message = "The last goblin escaped. Here comes another!" if previous_miss else "Find the goblin!"
        return self.view()

    def strike(self, index):
        if self.state != "playing" or self.resolved or type(index) is not int or not 0 <= index < len(self.tiles):
            return self.view()
        target = self.tiles[index]
        self.resolved = True
        tiles = list(self.tiles)
        if target in self.GOBLINS:
            self.streak += 1
            self.hits += 1
            points = 2 + min(self.streak - 1, 4)
            self.score += points
            tiles[index] = "hit"
            self.message = f"+{points} points. The goblin drops its snacks and bolts."
        else:
            self.streak = 0
            if target == "foreman":
                self.score = max(0, self.score - 2)
                tiles[index] = "scold"
                self.message = "Ow! That’s the foreman. He’s docking two points and your biscuit."
            else:
                tiles[index] = "miss"
                self.message = self.MISSES[(self.wave - 1) % len(self.MISSES)]
        self.tiles = tuple(tiles)
        return self.view()

    def stop(self):
        """Leave an incomplete shift without posting a finished score."""
        self.state = "ready"
        self.tiles = self.EMPTY
        self.wave = self.score = self.streak = self.hits = 0
        self.resolved = False
        self.message = "Shift ended. The foreman has the pantry covered."
        return self.view()

    def finish(self):
        if self.state == "playing":
            self.tiles = self.EMPTY
            self.state = "finished"
            self.message = f"Shift over. You sent {self.hits} goblins packing. The pantry salutes you."

    def view(self):
        delay_ms = 1320 if self.wave <= 5 else 1140 if self.wave <= 10 else 960
        return ShiftView(self.tiles, self.wave, self.TOTAL_WAVES, self.score, self.streak, self.hits,
                         self.state, self.practice, self.resolved, delay_ms, self.message)
