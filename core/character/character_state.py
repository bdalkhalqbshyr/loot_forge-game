from dataclasses import dataclass


@dataclass(frozen=True)
class CharacterState:
    """Calculated totals or a stat delta for an equipment comparison."""

    total_health: int
    total_attack: int
    total_defense: int
    speed: float = 0
    critical_chance: float = 0

    def delta(self, other):
        return CharacterState(
            self.total_health - other.total_health,
            self.total_attack - other.total_attack,
            self.total_defense - other.total_defense,
            round(self.speed - other.speed, 2),
            round(self.critical_chance - other.critical_chance, 2),
        )
