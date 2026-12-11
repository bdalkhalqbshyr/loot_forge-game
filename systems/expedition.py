"""Presentation snapshots of the expedition, shared by renderers."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CreatureView:
    key: str
    kind: str
    pose: tuple
    stagger: bool
    winding_up: bool


@dataclass(frozen=True)
class TrackedQuest:
    title: str
    objective: str
    progress: str
    location: tuple | None
    ready: bool


@dataclass(frozen=True)
class ExpeditionView:
    pose: tuple
    zone: str
    aim_name: str
    target: tuple
    health: int
    max_health: int
    stamina: float
    guard: bool
    swing: float
    hurt: float
    message: str
    foes: tuple
    selected: int
    explored: int
    markers: tuple
    selected_block: object
    combo: int
    dodging: bool
    parry: bool
    quest: TrackedQuest | None
    beacons: tuple
    interaction: str
    residents: tuple
    villages: tuple
    nearby_resident: str
    daylight: float
    peaceful: bool
