from core.quests.quest_reward import QuestReward


class Quest:

    def __init__(
        self,
        quest_id,
        name,
        description,
        difficulty_name,
        difficulty_priority,
        required_level,
        reward_xp,
        reward_gold,
        rewards: list[QuestReward] = None,
        prerequisites=(),
        requirements=(),
        objectives=(),
        giver=None,
    ):
        self._quest_id = quest_id
        self._name = name
        self._description = description
        self._difficulty_name = difficulty_name
        self._difficulty_priority = difficulty_priority
        self._required_level = required_level
        self._reward_xp = reward_xp
        self._reward_gold = reward_gold
        self._rewards = tuple(rewards) if rewards else ()
        self.prerequisites = tuple(prerequisites)
        self.requirements = tuple(requirements)
        self.objectives = tuple(objectives)
        self.giver = giver

    @property
    def quest_id(self):
        return self._quest_id

    @property
    def name(self):
        return self._name

    @property
    def description(self):
        return self._description

    @property
    def difficulty_name(self):
        return self._difficulty_name

    @property
    def difficulty_priority(self):
        return self._difficulty_priority

    @property
    def required_level(self):
        return self._required_level

    @property
    def reward_xp(self):
        return self._reward_xp

    @property
    def reward_gold(self):
        return self._reward_gold

    @property
    def rewards(self) -> tuple[QuestReward, ...]:
        return self._rewards
