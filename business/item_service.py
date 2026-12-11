from data_structures.hash_table import HashTable
from data_structures.linked_list import LinkedList


class ItemManager:

    def __init__(self, items=()):
        self._by_id = HashTable()       
        self._by_name = HashTable()     
        self._by_type = HashTable()    
        self._by_rarity = HashTable()   
        self._all = LinkedList()
        for item in items:
            self.add_item(item)

    @staticmethod
    def _bucket(table, key):
        bucket = table.search(key)
        if bucket is None:
            bucket = LinkedList()
            table.insert(key, bucket)
        return bucket

    # ---------- Add / Remove ----------

    def add_item(self, item):
        if item.item_id in self._by_id:
            raise ValueError(f"item id {item.item_id} already exists")
        self._all.prepend(item)
        self._by_id.insert(item.item_id, item)
        self._bucket(self._by_name, item.name.lower()).prepend(item)
        self._bucket(self._by_type, item.item_type).prepend(item)
        self._bucket(self._by_rarity, item.rarity).prepend(item)

    def remove_item(self, item_id):
        """Returns True if removed, False if the id is unknown."""
        item = self._by_id.search(item_id)
        if item is None:
            return False
        self._by_id.delete(item_id)
        self._all.delete_by_value(item)
        self._by_name.search(item.name.lower()).delete_by_value(item)
        self._by_type.search(item.item_type).delete_by_value(item)
        self._by_rarity.search(item.rarity).delete_by_value(item)
        return True

    # ---------- Search ----------

    def search_by_id(self, item_id):
        """Average O(1). Returns the item or None."""
        return self._by_id.search(item_id)

    def search_by_name(self, name):
        """Returns all items with that name (case-insensitive)."""
        bucket = self._by_name.search(name.strip().lower())
        return list(bucket.iter()) if bucket is not None else []

    # ---------- Classification ----------

    def classify_by_type(self):
        return self._classify(self._by_type)

    def classify_by_rarity(self):
        return self._classify(self._by_rarity)

    @staticmethod
    def _classify(table):
        groups = {}
        for key in table.keys():
            bucket = table.search(key)
            if not bucket.is_empty:       
                groups[key] = list(bucket.iter())
        return groups

    # ---------- Filtering ----------

    def filter(self, item_type=None, rarity=None):
        type_bucket = self._by_type.search(item_type) if item_type is not None else None
        rarity_bucket = self._by_rarity.search(rarity) if rarity is not None else None

        if (item_type is not None and type_bucket is None) or (rarity is not None and rarity_bucket is None):
            return []

        if type_bucket is not None and rarity_bucket is not None:
            chosen_bucket = type_bucket if len(type_bucket) <= len(rarity_bucket) else rarity_bucket
            candidates = chosen_bucket.iter()
        elif type_bucket is not None:
            candidates = type_bucket.iter()
        elif rarity_bucket is not None:
            candidates = rarity_bucket.iter()
        else:
            candidates = self._all.iter()

        return [
            item for item in candidates
            if (item_type is None or item.item_type == item_type)
            and (rarity is None or item.rarity == rarity)
        ]

    def __len__(self):
            return len(self._all)

