class Node:
    def __init__(self, data, next_node = None):
        self.data = data
        self.next = next_node


class LinkedList:
    def __init__(self):
        self.head = None
        self.size =0

    def __len__(self):
        return self.size

    def iter(self):
        node = self.head
        while node is not None:
            yield node.data
            node = node.next

    def contains(self, value):
        return self.search(value) is not None
    
    @property
    def is_empty(self):
        return self.head is None

    def _check_index(self, index, allow_end=False):
        limit = self.size if allow_end else self.size - 1
        if not 0 <= index <= limit:
            raise IndexError("index out of range")
    
    def append(self, data):
        new_node = Node(data)
        if self.is_empty: 
            self.head = new_node
        else:
            tail = self.nodeat(self.size - 1)
            tail.next = new_node
        self.size += 1

    def prepend(self, data):
        new_node = Node(data, self.head)
        self.head = new_node
        self.size+=1

    def nodeat(self, index):
        self._check_index(index)
        node = self.head
        for _ in range(index):
            node = node.next
        return node

    def insert_at(self, data, index):
        if index < 0 or index > self.size:
            raise IndexError("index out of range")
        if index == 0:
            return self.prepend(data)
        if index == self.size:
            return self.append(data)
        prev = self.nodeat(index - 1)
        prev.next = Node(data, prev.next)
        self.size += 1
        
        
    def delete_by_value(self,data):
        if self.is_empty: 
            return False
        if self.head.data == data:
            self.head = self.head.next
            self.size-=1
            return True
        current = self.head             
        while current.next is not None:
            if current.next.data == data:
                    current.next = current.next.next
                    self.size-=1
                    return True
            current = current.next
        return False
    
    def delete_at(self, index):
        if index < 0 or index >= self.size:
            raise IndexError("index out of range")
        if index == 0:
            if self.is_empty: 
                return
            self.head = self.head.next
            self.size-=1
            return 
        prev = self.nodeat(index - 1)
        node = self.nodeat(index)
        prev.next = node.next   
        self.size-=1
        
    def search(self,data):        
        current = self.head             
        while current is not None:
            if current.data == data:
                return current  #returns node
            current = current.next
        return None
    
    def get(self,index):
        return self.nodeat(index).data
    
        
