from core.character.character_state import CharacterState


class Character:
    """Persistent base stats and progress for one adventurer."""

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
        base_speed=10,
        base_critical_chance=5,
        current_health=None,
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
        self.base_speed = base_speed
        self.base_critical_chance = base_critical_chance
        self.current_health = base_health if current_health is None else current_health

    @property
    def xp_target(self):
        """XP is carried forward after each level."""
        return self.level * 100

    def grant_xp(self, amount):
        """Apply O(levels gained) progression and return the number of levels."""
        if type(amount) is not int or amount < 0:
            raise ValueError("Experience must be a nonnegative integer.")
        self.experience += amount
        gained = 0
        while self.experience >= self.xp_target:
            self.experience -= self.xp_target
            self.level += 1
            self.base_health += 10
            self.base_attack += 2
            self.base_defense += 1
            self.base_speed += 0.25
            self.base_critical_chance = min(100, self.base_critical_chance + 0.5)
            gained += 1
        return gained
