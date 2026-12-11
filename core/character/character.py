from core.character.character_state import CharacterState
from core.equipment.equipment import Equipment
from core.inventory.inventory import Inventory
from core.quests.character_quest import CharacterQuest


class Character:

    def __init__(
        self,
        character_id,
        name,
        level=1,
        experience=0,
        base_health=100,
        base_attack=10,
        base_defense=5,
        gold=0,
        inventory_capacity=20,
        state: CharacterState = None,
        inventory: Inventory = None,
        equipment: Equipment = None,
        quests: list[CharacterQuest] = None,
    ):
        self.character_id = character_id
        self.name = name
        self.level = level
        self.experience = experience
        self.base_health = base_health
        self.base_attack = base_attack
        self.base_defense = base_defense
        self.gold = gold
        self.inventory_capacity = inventory_capacity

        self.state = (
            state
            if state is not None
            else CharacterState(
                total_health=base_health,
                total_attack=base_attack,
                total_defense=base_defense,
            )
        )
        self.inventory = (
            inventory
            if inventory is not None
            else Inventory(capacity=inventory_capacity)
        )
        self.equipment = equipment if equipment is not None else Equipment()
        self.quests = list(quests) if quests else []