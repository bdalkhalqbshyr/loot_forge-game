from dataclasses import dataclass


@dataclass(frozen=True)
class ItemStatus:
    """Equipment modifiers. Critical chance is measured in percentage points."""

    attack_bonus: int
    defense_bonus: int
    health_bonus: int
    speed_bonus: float = 0
    critical_chance_bonus: float = 0
