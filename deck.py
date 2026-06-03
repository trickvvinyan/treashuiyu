import random
from card import Card

class Deck:
    def __init__(self):
        self.cards = []
        self._create_deck()
    
    def _create_deck(self):
        self.cards = []
        for suit in Card.SUITS:
            for rank in Card.RANKS:
                self.cards.append(Card(suit, rank))
    
    def shuffle(self):
        random.shuffle(self.cards)
    
    def deal(self, num_cards=4):
        if len(self.cards) < num_cards:
            self._create_deck()
            self.shuffle()
        dealt_cards = self.cards[:num_cards]
        self.cards = self.cards[num_cards:]
        return dealt_cards
    
    def reset(self):
        self._create_deck()
        self.shuffle()
    
    def __len__(self):
        return len(self.cards)
