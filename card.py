class Card:
    SUITS = ['♠', '♥', '♦', '♣']
    RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
    
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.face_up = True
    
    def get_value(self):
        if self.rank == 'A':
            return 1
        elif self.rank in ['10', 'J', 'Q', 'K']:
            return 0
        else:
            return int(self.rank)
    
    def __str__(self):
        return f"{self.suit}{self.rank}" if self.face_up else "??"
    
    def __repr__(self):
        return f"Card('{self.suit}', '{self.rank}')"
    
    def flip(self):
        self.face_up = not self.face_up
