class HashNode:
    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next =  None
        

class HashTable:
    def __init__(self, capacity=10):
        if capacity <= 0 :
            raise ValueError("Capacity must be greater than zero")
        self.capacity = capacity
        self.table = [None] * capacity
        self.count = 0
        self.max_load_factor = 0.75

    def __len__(self):
        return self.count

    def __contains__(self, key):
        return self._find_node(key) is not None

    def _index(self,key):
        return hash(key) % self.capacity
    
    @property
    def load_factor(self):
        return self.count / self.capacity

    def _find_node(self, key):
        index = self._index(key)
        current = self.table[index]
        while current is not None:
            if current.key == key:
                return current
            current = current.next
        return None        

    def search(self, key, default=None):
        node = self._find_node(key)
        if node is not None:
            return node.value
        return default

    def insert(self, key, value):
        current = self._find_node(key)
        if current is not None:
            current.value = value
            return
        index = self._index(key)
        new_node = HashNode(key, value)
        new_node.next = self.table[index]
        self.table[index] = new_node
        self.count+=1
        if self.load_factor >= self.max_load_factor:
            self.rehash()
            
    def delete(self, key):
        index = self._index(key)
        current = self.table[index]
        previous = None
        while current is not None:
            if current.key == key:
                if previous is None:
                    self.table[index] = current.next
                else:
                    previous.next = current.next
                self.count-=1
                return True 
            previous = current
            current = current.next
        return False
    
    def is_empty(self):
        return not self.count
    
    def keys(self):
        result = []
        for head in self.table:
            current = head
            while current is not None:
                result.append(current.key)
                current = current.next
        return result
    
    def values(self):
            result = []
            for head in self.table:
                current = head
                while current is not None:
                    result.append(current.value)
                    current = current.next
            return result
    
    def rehash(self):
        old_table = self.table
        self.capacity *= 2
        self.table = [None] * self.capacity
        self.count = 0
        for head in old_table:
            current = head
            while current is not None:
                next_node = current.next
                index = self._index(current.key)
                current.next = self.table[index]
                self.table[index] = current
                self.count+=1
                current = next_node
