import tkinter as tk
from tkinter import messagebox
from game_controller import GameController
from game_logic import GameLogic

class CardWidget(tk.Label):
    def __init__(self, master, card, index, callback=None, **kwargs):
        super().__init__(master, **kwargs)
        self.card = card
        self.index = index
        self.callback = callback
        self.selected = False
        self.config(width=8, height=4, relief=tk.RAISED, borderwidth=2)
        self.update_display()
        if callback:
            self.bind('<Button-1>', self.on_click)
    
    def update_display(self):
        if self.card.face_up:
            text = str(self.card)
            if self.card.suit in ['♥', '♦']:
                self.config(fg='red', bg='white', font=('Arial', 14, 'bold'))
            else:
                self.config(fg='black', bg='white', font=('Arial', 14, 'bold'))
        else:
            text = "🂠"
            self.config(fg='blue', bg='lightblue', font=('Arial', 16, 'bold'))
        
        self.config(text=text)
        
        if self.selected:
            self.config(bg='lightgreen')
        elif self.card.face_up:
            self.config(bg='white')
    
    def on_click(self, event):
        if self.callback:
            self.callback(self.index)
    
    def set_selected(self, selected):
        self.selected = selected
        self.update_display()

class ShuiyuGameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("水鱼扑克牌游戏")
        self.root.geometry("900x700")
        self.root.configure(bg='#2E7D32')
        
        self.game = GameController()
        self.selected_cards = []
        self.card_widgets = []
        
        self.create_widgets()
        self.update_display()
    
    def create_widgets(self):
        self.title_label = tk.Label(self.root, text="🎴 水鱼 🎴", 
                                    font=('Arial', 28, 'bold'), 
                                    bg='#2E7D32', fg='gold')
        self.title_label.pack(pady=10)
        
        self.score_frame = tk.Frame(self.root, bg='#2E7D32')
        self.score_frame.pack(pady=5)
        
        self.player_score_label = tk.Label(self.score_frame, text="玩家积分: 100", 
                                           font=('Arial', 14), bg='#2E7D32', fg='white')
        self.player_score_label.pack(side=tk.LEFT, padx=30)
        
        self.dealer_score_label = tk.Label(self.score_frame, text="庄家积分: 100", 
                                           font=('Arial', 14), bg='#2E7D32', fg='white')
        self.dealer_score_label.pack(side=tk.LEFT, padx=30)
        
        self.message_label = tk.Label(self.root, text="点击开始游戏", 
                                      font=('Arial', 14), bg='#1B5E20', fg='white',
                                      width=50, height=2, relief=tk.RIDGE)
        self.message_label.pack(pady=10)
        
        self.dealer_frame = tk.Frame(self.root, bg='#2E7D32')
        self.dealer_frame.pack(pady=10)
        
        tk.Label(self.dealer_frame, text="庄家", font=('Arial', 12, 'bold'), 
                 bg='#2E7D32', fg='white').pack()
        self.dealer_cards_frame = tk.Frame(self.dealer_frame, bg='#2E7D32')
        self.dealer_cards_frame.pack()
        
        self.vs_label = tk.Label(self.root, text="VS", font=('Arial', 20, 'bold'),
                                 bg='#2E7D32', fg='gold')
        self.vs_label.pack(pady=5)
        
        self.player_frame = tk.Frame(self.root, bg='#2E7D32')
        self.player_frame.pack(pady=10)
        
        tk.Label(self.player_frame, text="玩家", font=('Arial', 12, 'bold'), 
                 bg='#2E7D32', fg='white').pack()
        self.player_cards_frame = tk.Frame(self.player_frame, bg='#2E7D32')
        self.player_cards_frame.pack()
        
        self.split_info_frame = tk.Frame(self.root, bg='#2E7D32')
        self.split_info_frame.pack(pady=5)
        
        self.head_label = tk.Label(self.split_info_frame, text="头: --", 
                                   font=('Arial', 12), bg='#2E7D32', fg='yellow')
        self.head_label.pack(side=tk.LEFT, padx=20)
        
        self.tail_label = tk.Label(self.split_info_frame, text="尾: --", 
                                   font=('Arial', 12), bg='#2E7D32', fg='yellow')
        self.tail_label.pack(side=tk.LEFT, padx=20)
        
        self.button_frame = tk.Frame(self.root, bg='#2E7D32')
        self.button_frame.pack(pady=20)
        
        self.start_button = tk.Button(self.button_frame, text="开始游戏", 
                                      command=self.start_game,
                                      font=('Arial', 12), width=15, height=2,
                                      bg='#FFD700', fg='black')
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.confirm_split_button = tk.Button(self.button_frame, text="确认分组", 
                                              command=self.confirm_split,
                                              font=('Arial', 12), width=15, height=2,
                                              bg='#4CAF50', fg='white', state=tk.DISABLED)
        self.confirm_split_button.pack(side=tk.LEFT, padx=5)
        
        self.attack_frame = tk.Frame(self.root, bg='#2E7D32')
        self.attack_frame.pack(pady=5)
        
        self.zoushui_button = tk.Button(self.attack_frame, text="走水 (全盖)", 
                                        command=lambda: self.choose_attack("zoushui"),
                                        font=('Arial', 11), width=18, height=2,
                                        bg='#2196F3', fg='white', state=tk.DISABLED)
        self.zoushui_button.pack(side=tk.LEFT, padx=5)
        
        self.qianggong_button = tk.Button(self.attack_frame, text="强攻 (明一张)", 
                                          command=self.choose_qianggong,
                                          font=('Arial', 11), width=18, height=2,
                                          bg='#F44336', fg='white', state=tk.DISABLED)
        self.qianggong_button.pack(side=tk.LEFT, padx=5)
        
        self.quankai_button = tk.Button(self.attack_frame, text="全开 (全亮)", 
                                        command=lambda: self.choose_attack("quankai"),
                                        font=('Arial', 11), width=18, height=2,
                                        bg='#9C27B0', fg='white', state=tk.DISABLED)
        self.quankai_button.pack(side=tk.LEFT, padx=5)
        
        self.dealer_choice_frame = tk.Frame(self.root, bg='#2E7D32')
        self.dealer_choice_frame.pack(pady=5)
        
        self.release_button = tk.Button(self.dealer_choice_frame, text="庄家: 放行", 
                                        command=lambda: self.dealer_choice(False),
                                        font=('Arial', 11), width=15, height=2,
                                        bg='#8BC34A', fg='white', state=tk.DISABLED)
        self.release_button.pack(side=tk.LEFT, padx=5)
        
        self.kill_button = tk.Button(self.dealer_choice_frame, text="庄家: 杀牌", 
                                     command=lambda: self.dealer_choice(True),
                                     font=('Arial', 11), width=15, height=2,
                                     bg='#F44336', fg='white', state=tk.DISABLED)
        self.kill_button.pack(side=tk.LEFT, padx=5)
        
        self.surrender_button = tk.Button(self.dealer_choice_frame, text="投降(输一半)", 
                                          command=self.player_surrender,
                                          font=('Arial', 11), width=15, height=2,
                                          bg='#FF9800', fg='white', state=tk.DISABLED)
        self.surrender_button.pack(side=tk.LEFT, padx=5)
        
        self.quankai_dealer_frame = tk.Frame(self.root, bg='#2E7D32')
        self.quankai_dealer_frame.pack(pady=5)
        
        self.dealer_surrender_button = tk.Button(self.quankai_dealer_frame, text="庄家: 认输", 
                                                  command=lambda: self.dealer_quankai_choice(True),
                                                  font=('Arial', 11), width=15, height=2,
                                                  bg='#8BC34A', fg='white', state=tk.DISABLED)
        self.dealer_surrender_button.pack(side=tk.LEFT, padx=5)
        
        self.dealer_fight_button = tk.Button(self.quankai_dealer_frame, text="庄家: 比拼", 
                                             command=lambda: self.dealer_quankai_choice(False),
                                             font=('Arial', 11), width=15, height=2,
                                             bg='#F44336', fg='white', state=tk.DISABLED)
        self.dealer_fight_button.pack(side=tk.LEFT, padx=5)
        
        self.help_button = tk.Button(self.root, text="游戏规则", 
                                     command=self.show_rules,
                                     font=('Arial', 10), width=10,
                                     bg='#607D8B', fg='white')
        self.help_button.pack(pady=5)
    
    def start_game(self):
        self.selected_cards = []
        self.game.start_new_game()
        self.update_display()
    
    def on_card_click(self, index):
        game_state = self.game.get_game_info()['game_state']
        
        if game_state == 'splitting':
            if index in self.selected_cards:
                self.selected_cards.remove(index)
            elif len(self.selected_cards) < 2:
                self.selected_cards.append(index)
            
            for i, widget in enumerate(self.card_widgets):
                widget.set_selected(i in self.selected_cards)
            
            if len(self.selected_cards) == 2:
                self.confirm_split_button.config(state=tk.NORMAL)
            else:
                self.confirm_split_button.config(state=tk.DISABLED)
        
        elif game_state == 'choosing_attack' and hasattr(self, 'qianggong_mode') and self.qianggong_mode:
            self.game.choose_attack("qianggong", index)
            self.qianggong_mode = False
            self.update_display()
    
    def confirm_split(self):
        if len(self.selected_cards) == 2:
            head_indices = self.selected_cards
            tail_indices = [i for i in range(4) if i not in head_indices]
            self.game.split_player_cards(head_indices, tail_indices)
            self.selected_cards = []
            self.update_display()
    
    def choose_attack(self, mode):
        self.game.choose_attack(mode)
        self.update_display()
    
    def choose_qianggong(self):
        self.qianggong_mode = True
        messagebox.showinfo("强攻", "请点击要亮出的一张牌")
        self.game.message = "请点击要亮出的一张牌"
        self.update_display()
    
    def dealer_choice(self, kill):
        self.game.dealer_zoushui_choice(kill)
        self.update_display()
    
    def dealer_quankai_choice(self, surrender):
        self.game.dealer_quankai_choice(surrender)
        self.update_display()
    
    def player_surrender(self):
        self.game.player_surrender()
        self.update_display()
    
    def update_display(self):
        info = self.game.get_game_info()
        
        self.player_score_label.config(text=f"玩家积分: {info['player_score']}")
        self.dealer_score_label.config(text=f"庄家积分: {info['dealer_score']}")
        self.message_label.config(text=info['message'])
        
        for widget in self.dealer_cards_frame.winfo_children():
            widget.destroy()
        
        for i, card in enumerate(info['dealer_cards']):
            widget = CardWidget(self.dealer_cards_frame, card, i)
            widget.pack(side=tk.LEFT, padx=5)
        
        for widget in self.player_cards_frame.winfo_children():
            widget.destroy()
        
        self.card_widgets = []
        for i, card in enumerate(info['player_cards']):
            widget = CardWidget(self.player_cards_frame, card, i, self.on_card_click)
            widget.pack(side=tk.LEFT, padx=5)
            self.card_widgets.append(widget)
        
        if info['player_head'] and info['player_tail']:
            head_val = GameLogic.calculate_pair_value(info['player_head'])
            tail_val = GameLogic.calculate_pair_value(info['player_tail'])
            head_cards = " ".join([str(c) for c in info['player_head']])
            tail_cards = " ".join([str(c) for c in info['player_tail']])
            self.head_label.config(text=f"头: {head_cards} = {head_val}点")
            self.tail_label.config(text=f"尾: {tail_cards} = {tail_val}点")
        else:
            self.head_label.config(text="头: --")
            self.tail_label.config(text="尾: --")
        
        game_state = info['game_state']
        
        self.start_button.config(state=tk.NORMAL if game_state in ['idle', 'game_over', 'shuiyu_auto'] else tk.DISABLED)
        self.confirm_split_button.config(state=tk.NORMAL if game_state == 'splitting' and len(self.selected_cards) == 2 else tk.DISABLED)
        self.zoushui_button.config(state=tk.NORMAL if game_state == 'choosing_attack' else tk.DISABLED)
        self.qianggong_button.config(state=tk.NORMAL if game_state == 'choosing_attack' else tk.DISABLED)
        self.quankai_button.config(state=tk.NORMAL if game_state == 'choosing_attack' else tk.DISABLED)
        self.release_button.config(state=tk.NORMAL if game_state == 'zoushui_dealer_choice' else tk.DISABLED)
        self.kill_button.config(state=tk.NORMAL if game_state == 'zoushui_dealer_choice' else tk.DISABLED)
        self.surrender_button.config(state=tk.NORMAL if game_state == 'zoushui_dealer_choice' else tk.DISABLED)
        self.dealer_surrender_button.config(state=tk.NORMAL if game_state == 'quankai_dealer_choice' else tk.DISABLED)
        self.dealer_fight_button.config(state=tk.NORMAL if game_state == 'quankai_dealer_choice' else tk.DISABLED)
    
    def show_rules(self):
        rules = """
🎴 水鱼游戏规则 🎴

一、基础配置
1. 1副扑克牌，去掉大小王
2. 每家4张手牌，分成头尾两组，点数大的为头

二、点数换算
1. A=1点，2~9按原点数，10/J/Q/K=0点
2. 两张相加只留个位
3. 9点最大，0点最小

三、特殊牌型
- 水鱼：头尾都是对子，2倍赔付
- 麻麻：头尾都是0点，克制水鱼

四、进攻方式
1. 走水（全盖）：庄家可放行或杀牌，可投降输一半
2. 强攻（明一张）：强制开牌，双倍结算
3. 全开（全亮）：庄家可认输或比拼，一组小则输

五、比牌规则
- 头对头、尾对尾比较
- 两组都赢：闲家胜
- 两组都输：闲家输
- 一赢一负：平局
- 同点数：庄家胜
        """
        messagebox.showinfo("游戏规则", rules)
