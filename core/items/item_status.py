class ItemStatus:

    def __init__(self, attack_bonus, defense_bonus, health_bonus):
        self._attack_bonus = attack_bonus
        self._defense_bonus = defense_bonus
        self._health_bonus = health_bonus

    @property
    def attack_bonus(self):
        return self._attack_bonus

    @property
    def defense_bonus(self):
        return self._defense_bonus

    @property
    def health_bonus(self):
        return self._health_bonus