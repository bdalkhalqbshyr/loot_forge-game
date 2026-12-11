"""Quest availability, dependency traversal, and atomic rewards."""

from data_structures.graph import Graph
from data_structures.hash_table import HashTable
from data_structures.heap import PriorityQueue
from systems.errors import GameError


class QuestSystem:
    """Rank larger numeric priorities first. Equal priorities keep quest ID order."""

    def __init__(self, quests=(), states=()):
        self.quests = HashTable()
        self.graph = Graph()
        for quest in quests:
            self.quests.insert(quest.quest_id, quest)
            self.graph.add_vertex(quest.quest_id)
        for quest in quests:
            for prerequisite in quest.prerequisites:
                if prerequisite not in self.quests:
                    raise GameError("A quest dependency refers to an unknown quest.")
                self.graph.add_edge(prerequisite, quest.quest_id)
        if self.graph.has_cycle():
            raise GameError("Quest dependencies form a cycle.")
        self.restore(states)

    def restore(self, states):
        self.states = HashTable()
        for quest_id, status in states:
            self.states.insert(quest_id, status)

    def snapshot(self):
        return tuple(sorted((key, self.states.search(key)) for key in self.states.keys()))

    def status(self, quest_id):
        return self.states.search(quest_id, "Available")

    def ranked(self):
        """Return the quest journal in O(q log q) time."""
        queue = PriorityQueue(higher_priority_first=True)
        for quest in sorted(self.quests.values(), key=lambda entry: entry.quest_id):
            queue.push(quest, quest.difficulty_priority)
        return queue.to_sorted_list()

    def get(self, quest_id):
        return self.quests.search(quest_id)

    def _require(self, quest_id):
        quest = self.quests.search(quest_id)
        if quest is None:
            raise GameError("Unknown quest.")
        return quest

    def blockers(self, quest, character):
        if self.status(quest.quest_id) == "Completed":
            return ("Reward already claimed",)
        messages = []
        if character.level < quest.required_level:
            messages.append(f"Requires level {quest.required_level}")
        for prerequisite in quest.prerequisites:
            if self.status(prerequisite) != "Completed":
                messages.append(f"Complete {self._require(prerequisite).name}")
        return tuple(messages)

    def missing_items(self, quest, inventory):
        return tuple(f"{quantity} × {item.name}" for item, quantity in quest.requirements
                     if not inventory.has_item(item.item_id, quantity))

    def accept(self, quest_id, character):
        quest = self._require(quest_id)
        blockers = self.blockers(quest, character)
        if blockers:
            raise GameError(". ".join(blockers) + ".")
        if self.status(quest_id) == "InProgress":
            raise GameError("This quest is already active.")
        self.states.insert(quest_id, "InProgress")

    def complete(self, quest_id, character, inventory, award_xp, objectives=()):
        quest = self._require(quest_id)
        if self.status(quest_id) != "InProgress":
            raise GameError("Accept this quest before claiming its reward.")
        blockers = self.blockers(quest, character)
        missing = self.missing_items(quest, inventory)
        pending = tuple(goal.label for goal in objectives if not goal.complete)
        if blockers or missing or pending:
            raise GameError(". ".join((*blockers, *(f"Missing {item}" for item in missing), *pending)) + ".")
        before = inventory.snapshot()
        try:
            for item, quantity in quest.requirements:
                if not inventory.remove_item_by_id(item.item_id, quantity):
                    raise GameError("The required items are unavailable.")
            for reward in quest.rewards:
                if not inventory.add_item(reward.item, reward.quantity):
                    raise GameError("Your pack has no room for the quest rewards.")
        except Exception:
            inventory.restore(before)
            raise
        character.gold += quest.reward_gold
        award_xp(quest.reward_xp)
        self.states.insert(quest_id, "Completed")
        return quest
