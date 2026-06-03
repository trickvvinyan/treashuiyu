from deck import Deck
from player import Player
from game_logic import GameLogic

class GameController:
    def __init__(self):
        self.deck = Deck()
        self.dealer = Player("庄家", is_dealer=True)
        self.player = Player("玩家")
        self.game_state = "idle"
        self.attack_mode = None
        self.message = ""
        self.base_bet = 10
    
    def start_new_game(self):
        self.deck.reset()
        self.dealer.reset_hand()
        self.player.reset_hand()
        
        self.player.receive_cards(self.deck.deal(4))
        self.dealer.receive_cards(self.deck.deal(4))
        
        for card in self.dealer.cards:
            card.face_up = False
        
        if GameLogic.is_shuiyu(self.player.cards):
            self.game_state = "shuiyu_auto"
            self.message = "恭喜！你摸到水鱼，自动通杀！"
            self._resolve_shuiyu()
        else:
            self.game_state = "splitting"
            self.message = "请选择两张牌作为头，两张牌作为尾"
        
        return self.game_state
    
    def _resolve_shuiyu(self):
        self.player.split_cards([0, 1], [2, 3])
        self.dealer.split_cards()
        
        for card in self.dealer.cards:
            card.face_up = True
        
        result, multiplier = GameLogic.compare_hands(self.player, self.dealer)
        
        if result == "player_win":
            win_amount = self.base_bet * 2
            self.player.update_score(win_amount)
            self.dealer.update_score(-win_amount)
            self.message = f"水鱼通杀！赢了 {win_amount} 积分！"
        elif result == "dealer_win":
            lose_amount = self.base_bet * 2
            self.player.update_score(-lose_amount)
            self.dealer.update_score(lose_amount)
            self.message = f"庄家也是水鱼，你输了 {lose_amount} 积分！"
        else:
            self.message = "平局！"
        
        self.game_state = "game_over"
    
    def split_player_cards(self, head_indices, tail_indices):
        if self.game_state != "splitting":
            return False
        
        self.player.split_cards(head_indices, tail_indices)
        self.game_state = "choosing_attack"
        self.message = "请选择进攻方式"
        return True
    
    def choose_attack(self, attack_mode, revealed_card_index=None):
        if self.game_state != "choosing_attack":
            return False
        
        self.attack_mode = attack_mode
        
        if attack_mode == "zoushui":
            self.game_state = "zoushui_dealer_choice"
            for card in self.player.cards:
                card.face_up = False
            self.message = "庄家选择中..."
        elif attack_mode == "qianggong":
            self.game_state = "qianggong"
            for i, card in enumerate(self.player.cards):
                card.face_up = (i == revealed_card_index)
            self.message = "强攻！强制开牌比拼"
            self._resolve_qianggong()
        elif attack_mode == "quankai":
            self.game_state = "quankai_dealer_choice"
            for card in self.player.cards:
                card.face_up = True
            self.message = "全开！庄家选择中..."
        
        return True
    
    def dealer_zoushui_choice(self, kill):
        if self.game_state != "zoushui_dealer_choice":
            return False
        
        if not kill:
            self.message = "庄家放行，本局作废！"
            self.game_state = "game_over"
        else:
            self.message = "庄家杀牌！开牌比拼"
            self._resolve_zoushui_kill()
        
        return True
    
    def _resolve_zoushui_kill(self):
        self.dealer.split_cards()
        
        for card in self.player.cards:
            card.face_up = True
        for card in self.dealer.cards:
            card.face_up = True
        
        head_win = GameLogic.compare_pairs(self.player.head, self.dealer.head) > 0
        tail_win = GameLogic.compare_pairs(self.player.tail, self.dealer.tail) > 0
        
        if head_win and tail_win:
            win_amount = self.base_bet
            self.player.update_score(win_amount)
            self.dealer.update_score(-win_amount)
            self.message = f"你赢了！头尾全胜，获得 {win_amount} 积分"
        elif not head_win and not tail_win:
            lose_amount = self.base_bet
            self.player.update_score(-lose_amount)
            self.dealer.update_score(lose_amount)
            self.message = f"你输了！头尾全输，失去 {lose_amount} 积分"
        else:
            self.message = "一赢一负，平局！"
        
        self.game_state = "game_over"
    
    def _resolve_qianggong(self):
        self.dealer.split_cards()
        
        for card in self.player.cards:
            card.face_up = True
        for card in self.dealer.cards:
            card.face_up = True
        
        result, multiplier = GameLogic.compare_hands(self.player, self.dealer)
        multiplier *= 2
        
        if result == "player_win":
            win_amount = self.base_bet * multiplier
            self.player.update_score(win_amount)
            self.dealer.update_score(-win_amount)
            self.message = f"强攻胜利！赢了 {win_amount} 积分！"
        elif result == "dealer_win":
            lose_amount = self.base_bet * multiplier
            self.player.update_score(-lose_amount)
            self.dealer.update_score(lose_amount)
            self.message = f"强攻失败！输了 {lose_amount} 积分！"
        else:
            self.message = "平局！"
        
        self.game_state = "game_over"
    
    def dealer_quankai_choice(self, surrender):
        if self.game_state != "quankai_dealer_choice":
            return False
        
        if surrender:
            win_amount = self.base_bet
            self.player.update_score(win_amount)
            self.dealer.update_score(-win_amount)
            self.message = f"庄家认输！你赢了 {win_amount} 积分"
            self.game_state = "game_over"
        else:
            self.message = "庄家选择开牌比拼！"
            self._resolve_quankai()
        
        return True
    
    def _resolve_quankai(self):
        self.dealer.split_cards()
        
        for card in self.dealer.cards:
            card.face_up = True
        
        head_lose = GameLogic.compare_pairs(self.player.head, self.dealer.head) < 0
        tail_lose = GameLogic.compare_pairs(self.player.tail, self.dealer.tail) < 0
        
        if head_lose or tail_lose:
            lose_amount = self.base_bet
            self.player.update_score(-lose_amount)
            self.dealer.update_score(lose_amount)
            self.message = f"你有一组牌更小，输了 {lose_amount} 积分"
        else:
            win_amount = self.base_bet
            self.player.update_score(win_amount)
            self.dealer.update_score(-win_amount)
            self.message = f"两组都更大！赢了 {win_amount} 积分"
        
        self.game_state = "game_over"
    
    def player_surrender(self):
        if self.game_state == "zoushui_dealer_choice" or self.game_state == "zoushui_kill":
            lose_amount = self.base_bet // 2
            self.player.update_score(-lose_amount)
            self.dealer.update_score(lose_amount)
            self.message = f"投降！输一半 {lose_amount} 积分"
            self.game_state = "game_over"
            return True
        return False
    
    def get_game_info(self):
        return {
            "player_cards": self.player.cards,
            "dealer_cards": self.dealer.cards,
            "player_head": self.player.head,
            "player_tail": self.player.tail,
            "dealer_head": self.dealer.head,
            "dealer_tail": self.dealer.tail,
            "player_score": self.player.score,
            "dealer_score": self.dealer.score,
            "game_state": self.game_state,
            "message": self.message,
            "attack_mode": self.attack_mode
        }
