class GameLogic:
    @staticmethod
    def calculate_pair_value(pair):
        return (pair[0].get_value() + pair[1].get_value()) % 10
    
    @staticmethod
    def is_shuiyu(cards):
        if len(cards) != 4:
            return False
        ranks = [card.rank for card in cards]
        from collections import Counter
        rank_counts = Counter(ranks)
        pairs = [rank for rank, count in rank_counts.items() if count == 2]
        return len(pairs) == 2 or (len(pairs) == 1 and rank_counts[pairs[0]] == 4)
    
    @staticmethod
    def is_mama(cards):
        if len(cards) != 4:
            return False
        from itertools import combinations
        for combo in combinations(cards, 2):
            pair1 = list(combo)
            pair2 = [c for c in cards if c not in pair1]
            val1 = GameLogic.calculate_pair_value(pair1)
            val2 = GameLogic.calculate_pair_value(pair2)
            if val1 == 0 and val2 == 0:
                return True
        return False
    
    @staticmethod
    def compare_pairs(player_pair, dealer_pair):
        player_val = GameLogic.calculate_pair_value(player_pair)
        dealer_val = GameLogic.calculate_pair_value(dealer_pair)
        if player_val > dealer_val:
            return 1
        elif player_val < dealer_val:
            return -1
        else:
            return -1
    
    @staticmethod
    def compare_hands(player, dealer):
        player_is_shuiyu = player.is_shuiyu()
        dealer_is_shuiyu = dealer.is_shuiyu()
        player_is_mama = player.is_mama()
        dealer_is_mama = dealer.is_mama()
        
        if player_is_mama and dealer_is_shuiyu:
            return "player_win", 2
        if dealer_is_mama and player_is_shuiyu:
            return "dealer_win", 2
        
        if player_is_shuiyu and not dealer_is_shuiyu:
            return "player_win", 2
        if dealer_is_shuiyu and not player_is_shuiyu:
            return "dealer_win", 2
        
        head_result = GameLogic.compare_pairs(player.head, dealer.head)
        tail_result = GameLogic.compare_pairs(player.tail, dealer.tail)
        
        if head_result > 0 and tail_result > 0:
            return "player_win", 1
        elif head_result < 0 and tail_result < 0:
            return "dealer_win", 1
        else:
            return "draw", 0
    
    @staticmethod
    def get_best_split(cards):
        from itertools import combinations
        
        best_score = -1
        best_head = []
        best_tail = []
        
        indices = list(range(4))
        for head_combo in combinations(indices, 2):
            tail_combo = [i for i in indices if i not in head_combo]
            head = [cards[i] for i in head_combo]
            tail = [cards[i] for i in tail_combo]
            
            head_val = GameLogic.calculate_pair_value(head)
            tail_val = GameLogic.calculate_pair_value(tail)
            
            total_score = head_val + tail_val * 0.1
            if head_val < tail_val:
                head_val, tail_val = tail_val, head_val
                total_score = head_val + tail_val * 0.1
            
            if total_score > best_score:
                best_score = total_score
                if GameLogic.calculate_pair_value(head) >= GameLogic.calculate_pair_value(tail):
                    best_head = head
                    best_tail = tail
                else:
                    best_head = tail
                    best_tail = head
        
        return best_head, best_tail
