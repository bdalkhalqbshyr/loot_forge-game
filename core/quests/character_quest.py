from typing import Optional


class CharacterQuest:
    def __init__(
        self,
        character_id: int,
        quest_id: int,
        status_id: int = 1,
        status_name: Optional[str] = "InProgress",
        character_quest_id: Optional[int] = None,
    ) -> None:
        self._character_quest_id = character_quest_id
        self.character_id = character_id
        self.quest_id = quest_id
        self.status_id = status_id
        self.status_name = status_name

    @property
    def character_quest_id(self) -> Optional[int]:
        return self._character_quest_id

    @character_quest_id.setter
    def character_quest_id(self, value: Optional[int]) -> None:
        self._character_quest_id = value

    @property
    def character_id(self) -> int:
        return self._character_id

    @character_id.setter
    def character_id(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError(f"Invalid character_id: {value}")
        self._character_id = value

    @property
    def quest_id(self) -> int:
        return self._quest_id

    @quest_id.setter
    def quest_id(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError(f"Invalid quest_id: {value}")
        self._quest_id = value

    @property
    def status_id(self) -> int:
        return self._status_id

    @status_id.setter
    def status_id(self, value: int) -> None:
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError(f"Invalid quest status_id: {value}")
        self._status_id = value

    @property
    def status_name(self) -> Optional[str]:
        return self._status_name

    @status_name.setter
    def status_name(self, value: Optional[str]) -> None:
        self._status_name = value
