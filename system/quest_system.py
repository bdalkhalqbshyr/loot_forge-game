from data_structures.queue import Queue
from data_structures.heap import PriorityQueue


class Quest:
    """Represents a single quest in the game."""
    def __init__(self, quest_id, title, difficulty, reward_gold=0, reward_xp=0,
                 reward_items=None, required_level=1, priority=1, status="Pending"):
        self.quest_id = quest_id
        self.title = title
        self.difficulty = difficulty          # e.g., "Easy", "Medium", "Hard", "Boss"
        self.reward_gold = reward_gold
        self.reward_xp = reward_xp
        self.reward_items = reward_items or []
        self.required_level = required_level
        self.priority = priority              # Higher number = higher priority
        self.status = status                  # "Pending", "Active", "Completed"

    def __repr__(self):
        return (f"Quest(id={self.quest_id!r}, title={self.title!r}, "
                f"diff={self.difficulty!r}, priority={self.priority}, status={self.status!r})")


class PendingRequest:
    """Represents a pending action/order waiting in a FIFO queue (e.g., Market or Crafting)."""
    def __init__(self, request_id, request_type, payload):
        self.request_id = request_id
        self.request_type = request_type      # e.g., "MARKET_BUY", "CRAFT_ITEM"
        self.payload = payload                # dict with details (item_id, quantity, etc.)

    def __repr__(self):
        return f"PendingRequest(id={self.request_id!r}, type={self.request_type!r}, payload={self.payload})"


class QuestSystem:
    """
    Manages game quests and pending execution requests using custom Queue and PriorityQueue:
    - PriorityQueue: Ranks active/available quests by priority or reward value.
    - Queue (waiting_quests): Holds incoming quests waiting to be activated.
    - Queue (pending_requests): Manages pending market/crafting execution requests in FIFO order.
    """
    def __init__(self):
        self.priority_quests = PriorityQueue(higher_priority_first=True)
        self.waiting_quests = Queue()
        self.pending_requests = Queue()
        self.quests_by_id = {}
        self.completed_quests = []

    # --- Quest Management ---
    def add_quest(self, quest, auto_activate=True):
        """
        Register a new quest. If auto_activate is True, place directly into the
        PriorityQueue; otherwise place in the waiting FIFO Queue.
        """
        self.quests_by_id[quest.quest_id] = quest
        if auto_activate:
            quest.status = "Active"
            self.priority_quests.push(quest, quest.priority)
        else:
            quest.status = "Pending"
            self.waiting_quests.enqueue(quest)

    def activate_next_waiting_quest(self):
        """Move the oldest waiting quest from the FIFO Queue into the PriorityQueue."""
        if self.waiting_quests.is_empty():
            return None
        quest = self.waiting_quests.dequeue()
        quest.status = "Active"
        self.priority_quests.push(quest, quest.priority)
        return quest

    def get_highest_priority_quest(self):
        """Peek at the highest-priority active quest without removing it."""
        return self.priority_quests.peek()

    def complete_next_quest(self, player=None):
        """
        Pop and complete the highest-priority quest.
        Optionally awards XP and Gold if a player object is passed.
        """
        if self.priority_quests.is_empty():
            return None
        quest = self.priority_quests.pop()
        quest.status = "Completed"
        self.completed_quests.append(quest)

        if player is not None:
            if hasattr(player, "gold"):
                player.gold += quest.reward_gold
            if hasattr(player, "experience"):
                player.experience += quest.reward_xp

        return quest

    def get_ranked_quests(self):
        """Return all active quests sorted from highest to lowest priority."""
        return self.priority_quests.to_sorted_list()

    def get_waiting_quests(self):
        """Return all waiting quests in FIFO order."""
        return self.waiting_quests.to_list()

    # --- Pending Requests Queue (Market / Crafting Execution) ---
    def enqueue_request(self, request):
        """Add a pending market/crafting request to the execution queue."""
        self.pending_requests.enqueue(request)

    def process_next_request(self):
        """Dequeue and return the next pending request to execute."""
        if self.pending_requests.is_empty():
            return None
        return self.pending_requests.dequeue()

    def get_pending_requests(self):
        """View all pending requests currently waiting in the queue."""
        return self.pending_requests.to_list()
