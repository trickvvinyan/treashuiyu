class Player:
    def __init__(self, name, is_dealer=False):
        self.name = name
        self.is_dealer = is_dealer
        self.cards = []
        self.head = []
        self.tail = []
        self.score = 100
    
    def receive_cards(self, cards):
        self.cards = cards
        self.head = []
        self.tail = []
    
    def split_cards(self, head_indices=None, tail_indices=None):
        if self.is_dealer:
            self._auto_split()
        else:
            if head_indices is not None and tail_indices is not None:
                self.head = [self.cards[i] for i in head_indices]
                self.tail = [self.cards[i] for i in tail_indices]
                self._ensure_head_larger()
    
    def _auto_split(self):
        from itertools import combinations
        
        best_score = -1
        best_head = []
        best_tail = []
        
        indices = list(range(4))
        for head_combo in combinations(indices, 2):
            tail_combo = [i for i in indices if i not in head_combo]
            head = [self.cards[i] for i in head_combo]
            tail = [self.cards[i] for i in tail_combo]
            
            head_val = self._calculate_pair_value(head)
            tail_val = self._calculate_pair_value(tail)
            
            if max(head_val, tail_val) > best_score:
                best_score = max(head_val, tail_val)
                if head_val >= tail_val:
                    best_head = head
                    best_tail = tail
                else:
                    best_head = tail
                    best_tail = head
        
        self.head = best_head
        self.tail = best_tail
    
    def _ensure_head_larger(self):
        head_val = self._calculate_pair_value(self.head)
        tail_val = self._calculate_pair_value(self.tail)
        if tail_val > head_val:
            self.head, self.tail = self.tail, self.head
    
    def _calculate_pair_value(self, pair):
        return (pair[0].get_value() + pair[1].get_value()) % 10
    
    def get_head_value(self):
        if not self.head:
            return -1
        return self._calculate_pair_value(self.head)
    
    def get_tail_value(self):
        if not self.tail:
            return -1
        return self._calculate_pair_value(self.tail)
    
    def is_shuiyu(self):
        if len(self.head) != 2 or len(self.tail) != 2:
            return False
        return self.head[0].rank == self.head[1].rank and self.tail[0].rank == self.tail[1].rank
    
    def is_mama(self):
        if len(self.head) != 2 or len(self.tail) != 2:
            return False
        return self.get_head_value() == 0 and self.get_tail_value() == 0
    
    def update_score(self, amount):
        self.score += amount
    
    def reset_hand(self):
        self.cards = []
        self.head = []
        self.tail = []
