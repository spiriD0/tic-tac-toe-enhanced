import random
import json
import os
import tkinter as tk
from tkinter import messagebox, ttk as tk_ttk
import ttkbootstrap as ttk
import pygame
import numpy as np
import threading
import time
from datetime import datetime, timedelta

# === Sound Setup ===
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    SOUND_ENABLED = True
except:
    SOUND_ENABLED = False
    print("Sound disabled - pygame not available")

def create_sound(freq, duration=0.3, wave_type='sine'):
    if not SOUND_ENABLED:
        return None
    sample_rate = 22050
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    if wave_type == 'sine':
        wave = np.sin(2 * np.pi * freq * t) * 0.2
    elif wave_type == 'square':
        wave = np.sign(np.sin(2 * np.pi * freq * t)) * 0.1
    else:  # sawtooth
        wave = 2 * (t * freq - np.floor(0.5 + t * freq)) * 0.1
    
    # Add envelope for smoother sound
    envelope = np.exp(-t * 3)
    wave = wave * envelope
    
    stereo = np.column_stack((wave, wave))
    return pygame.sndarray.make_sound((stereo * 32767).astype(np.int16))

# Enhanced sound effects
click_sound = create_sound(600, 0.15)
win_sound = create_sound(800, 0.7, 'sine')
draw_sound = create_sound(400, 0.5, 'square')
hover_sound = create_sound(1000, 0.05)
achievement_sound = create_sound(1200, 0.8)
countdown_sound = create_sound(500, 0.2)

# === Achievement System ===
ACHIEVEMENTS = {
    'first_win': {'name': 'First Victory!', 'desc': 'Win your first game', 'icon': '🏆'},
    'streak_3': {'name': 'Hat Trick', 'desc': 'Win 3 games in a row', 'icon': '🎩'},
    'streak_5': {'name': 'Unstoppable', 'desc': 'Win 5 games in a row', 'icon': '🔥'},
    'streak_10': {'name': 'Legendary', 'desc': 'Win 10 games in a row', 'icon': '👑'},
    'perfectionist': {'name': 'Perfectionist', 'desc': 'Win without letting AI score', 'icon': '💎'},
    'hard_mode': {'name': 'Challenge Accepted', 'desc': 'Win on Hard difficulty', 'icon': '⚔️'},
    'speed_demon': {'name': 'Speed Demon', 'desc': 'Win in under 10 seconds', 'icon': '⚡'},
    'comeback_kid': {'name': 'Comeback Kid', 'desc': 'Win after being behind', 'icon': '🚀'},
    'century': {'name': 'Centurion', 'desc': 'Play 100 games', 'icon': '💯'},
    'marathon': {'name': 'Marathon Player', 'desc': 'Play for over an hour', 'icon': '⏰'}
}

# === Data Management ===
SCORE_FILE = "tictactoe_scores.json"

def load_game_data():
    if os.path.exists(SCORE_FILE):
        try:
            with open(SCORE_FILE, 'r') as f:
                data = json.load(f)
                return {
                    "scores": data.get("scores", {"X": 0, "O": 0}),
                    "player_streak": data.get("player_streak", 0),
                    "ai_streak": data.get("ai_streak", 0),
                    "theme": data.get("theme", "cosmo"),
                    "sound_enabled": data.get("sound_enabled", True),
                    "achievements": data.get("achievements", []),
                    "total_games": data.get("total_games", 0),
                    "fastest_win": data.get("fastest_win", float('inf')),
                    "play_time": data.get("play_time", 0),
                    "session_start": data.get("session_start", time.time()),
                    "game_history": data.get("game_history", [])
                }
        except:
            pass
    return {
        "scores": {"X": 0, "O": 0}, 
        "player_streak": 0, 
        "ai_streak": 0, 
        "theme": "cosmo",
        "sound_enabled": True,
        "achievements": [],
        "total_games": 0,
        "fastest_win": float('inf'),
        "play_time": 0,
        "session_start": time.time(),
        "game_history": []
    }

def save_game_data(data_dict):
    try:
        with open(SCORE_FILE, 'w') as f:
            json.dump(data_dict, f)
    except Exception as e:
        print(f"Error saving data: {e}")

# === Enhanced Particles ===
class EnhancedParticle:
    def __init__(self, canvas, x, y, color, particle_type='confetti'):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.original_x = x
        self.size = random.randint(3, 8)
        self.color = color
        self.type = particle_type
        self.rotation = 0
        self.rotation_speed = random.uniform(-5, 5)
        
        if particle_type == 'firework':
            self.vx = random.uniform(-8, 8)
            self.vy = random.uniform(-12, -6)
            self.gravity = 0.2
            self.fade = 1.0
            self.fade_speed = random.uniform(0.02, 0.04)
        else:  # confetti
            self.vx = random.uniform(-3, 3)
            self.vy = random.uniform(-8, -4)
            self.gravity = 0.1
            self.fade = 1.0
            self.fade_speed = 0.01
            
        self.shape = random.choice(['oval', 'rect', 'star'])
        self.id = None
        self.alive = True
        self.draw()

    def draw(self):
        if self.id:
            try:
                self.canvas.delete(self.id)
            except tk.TclError:
                pass
        
        if self.fade <= 0:
            self.alive = False
            return
            
        try:
            alpha_color = self.color
            if self.shape == 'star':
                points = []
                for i in range(10):
                    angle = i * np.pi / 5 + self.rotation
                    radius = self.size if i % 2 == 0 else self.size // 2
                    px = self.x + radius * np.cos(angle)
                    py = self.y + radius * np.sin(angle)
                    points.extend([px, py])
                self.id = self.canvas.create_polygon(points, fill=alpha_color, outline="")
            elif self.shape == 'oval':
                self.id = self.canvas.create_oval(
                    self.x - self.size//2, self.y - self.size//2,
                    self.x + self.size//2, self.y + self.size//2,
                    fill=alpha_color, outline=""
                )
            else:
                self.id = self.canvas.create_rectangle(
                    self.x - self.size//2, self.y - self.size//2,
                    self.x + self.size//2, self.y + self.size//2,
                    fill=alpha_color, outline=""
                )
        except tk.TclError:
            self.alive = False

    def update(self):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.rotation += self.rotation_speed
        self.fade -= self.fade_speed
        
        if self.type == 'firework':
            self.vx *= 0.98  # Air resistance
            self.vy *= 0.98
        
        self.draw()
        
        if (self.y > 600 or self.x < -50 or self.x > 500 or self.fade <= 0):
            self.alive = False

# === Enhanced Game Class ===
class TicTacToeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Ultimate Tic Tac Toe 🎮")
        self.root.geometry("500x800")
        self.root.resizable(False, False)

        # Load saved data
        self.data = load_game_data()
        self.scores = self.data["scores"]
        self.player_streak = self.data["player_streak"]
        self.ai_streak = self.data["ai_streak"]
        self.current_theme = self.data["theme"]
        self.sound_enabled = self.data["sound_enabled"] and SOUND_ENABLED
        self.achievements = set(self.data["achievements"])
        self.total_games = self.data["total_games"]
        self.fastest_win = self.data["fastest_win"]
        self.play_time = self.data["play_time"]
        self.session_start = time.time()
        self.game_history = self.data["game_history"]

        # Game state
        self.board = [' ' for _ in range(9)]
        self.current_player = 'X'
        self.game_over = False
        self.game_start_time = None
        self.difficulty = "Medium"
        self.game_mode = "Classic"  # Classic, Speed, Survival
        self.timer_active = False
        self.time_remaining = 0
        
        # Animation state
        self.particles = []
        self.animation_active = False
        self.hover_effects = {}
        
        # Game patterns and strategies
        self.winning_combinations = [
            [0,1,2],[3,4,5],[6,7,8],
            [0,3,6],[1,4,7],[2,5,8],
            [0,4,8],[2,4,6]
        ]
        
        # AI personality modes
        self.ai_personalities = {
            "Aggressive": {"block_priority": 0.9, "win_priority": 1.0, "random_factor": 0.1},
            "Defensive": {"block_priority": 1.0, "win_priority": 0.8, "random_factor": 0.2},
            "Unpredictable": {"block_priority": 0.6, "win_priority": 0.7, "random_factor": 0.5}
        }
        self.ai_personality = "Aggressive"

        self.setup_ui()
        self.start_session_timer()

    def setup_ui(self):
        # Apply theme
        self.style = ttk.Style()
        try:
            self.style.theme_use(self.current_theme)
        except:
            self.current_theme = "cosmo"
            self.style.theme_use(self.current_theme)

        self.create_widgets()
        self.update_ui()

    def create_widgets(self):
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Header with animated title
        self.create_header(main_frame)
        
        # Statistics panel
        self.create_stats_panel(main_frame)
        
        # Game controls
        self.create_game_controls(main_frame)
        
        # Game board
        self.create_game_board(main_frame)
        
        # Timer display
        self.create_timer_display(main_frame)
        
        # Effects canvas
        self.effects_canvas = tk.Canvas(main_frame, width=480, height=200, highlightthickness=0)
        self.effects_canvas.pack_forget()
        
        # Control buttons
        self.create_control_buttons(main_frame)
        
        # Achievement notifications
        self.create_notification_area(main_frame)

    def create_header(self, parent):
        header_frame = ttk.Frame(parent)
        header_frame.pack(pady=5)
        
        self.header_label = ttk.Label(
            header_frame, 
            text="🎮 ULTIMATE TIC TAC TOE 🎮", 
            font=("Arial", 16, "bold")
        )
        self.header_label.pack()
        
        # Subtitle with current mode
        self.subtitle_label = ttk.Label(
            header_frame, 
            text=f"Mode: {self.game_mode} | AI: {self.ai_personality}",
            font=("Arial", 10)
        )
        self.subtitle_label.pack()

    def create_stats_panel(self, parent):
        stats_frame = ttk.LabelFrame(parent, text="📊 Statistics", padding=10)
        stats_frame.pack(fill=tk.X, pady=5)
        
        # Score display
        score_frame = ttk.Frame(stats_frame)
        score_frame.pack(fill=tk.X)
        
        self.score_label = ttk.Label(
            score_frame,
            text=f"Score — You: {self.scores['X']} | AI: {self.scores['O']}",
            font=("Arial", 12, "bold")
        )
        self.score_label.pack()
        
        # Streak and stats
        details_frame = ttk.Frame(stats_frame)
        details_frame.pack(fill=tk.X, pady=5)
        
        self.streak_label = ttk.Label(
            details_frame,
            text=f"🔥 Streak: You {self.player_streak} | AI {self.ai_streak}",
            font=("Arial", 10)
        )
        self.streak_label.pack(side=tk.LEFT)
        
        self.games_label = ttk.Label(
            details_frame,
            text=f"Games: {self.total_games}",
            font=("Arial", 10)
        )
        self.games_label.pack(side=tk.RIGHT)

    def create_game_controls(self, parent):
        controls_frame = ttk.LabelFrame(parent, text="⚙️ Game Settings", padding=10)
        controls_frame.pack(fill=tk.X, pady=5)
        
        # First row: Theme and Sound
        row1 = ttk.Frame(controls_frame)
        row1.pack(fill=tk.X, pady=2)
        
        self.theme_btn = ttk.Button(
            row1,
            text="🌙" if self.current_theme == "cosmo" else "☀️",
            command=self.toggle_theme,
            width=3
        )
        self.theme_btn.pack(side=tk.LEFT, padx=2)
        
        self.sound_btn = ttk.Button(
            row1,
            text="🔊" if self.sound_enabled else "🔇",
            command=self.toggle_sound,
            width=3
        )
        self.sound_btn.pack(side=tk.LEFT, padx=2)
        
        # Game mode selection
        ttk.Label(row1, text="Mode:").pack(side=tk.LEFT, padx=(10,2))
        self.mode_var = tk.StringVar(value=self.game_mode)
        mode_combo = ttk.Combobox(
            row1, 
            textvariable=self.mode_var,
            values=["Classic", "Speed", "Survival"],
            width=10,
            state="readonly"
        )
        mode_combo.pack(side=tk.LEFT, padx=2)
        mode_combo.bind('<<ComboboxSelected>>', self.on_mode_change)
        
        # Second row: Difficulty and AI Personality
        row2 = ttk.Frame(controls_frame)
        row2.pack(fill=tk.X, pady=2)
        
        ttk.Label(row2, text="Difficulty:").pack(side=tk.LEFT, padx=2)
        self.diff_var = tk.StringVar(value=self.difficulty)
        for level in ["Easy", "Medium", "Hard"]:
            ttk.Radiobutton(
                row2, text=level,
                variable=self.diff_var, value=level,
                command=self.on_diff_change
            ).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(row2, text="AI:").pack(side=tk.LEFT, padx=(10,2))
        self.ai_var = tk.StringVar(value=self.ai_personality)
        ai_combo = ttk.Combobox(
            row2,
            textvariable=self.ai_var,
            values=list(self.ai_personalities.keys()),
            width=12,
            state="readonly"
        )
        ai_combo.pack(side=tk.LEFT, padx=2)
        ai_combo.bind('<<ComboboxSelected>>', self.on_ai_change)

    def create_game_board(self, parent):
        board_frame = ttk.LabelFrame(parent, text="🎯 Game Board", padding=15)
        board_frame.pack(pady=10)
        
        # Board grid
        self.board_grid = ttk.Frame(board_frame)
        self.board_grid.pack()
        
        self.buttons = []
        for i in range(9):
            btn = ttk.Button(
                self.board_grid,
                text=' ',
                width=6,
                command=lambda idx=i: self.on_click(idx)
            )
            row, col = divmod(i, 3)
            btn.grid(row=row, column=col, padx=3, pady=3, ipadx=15, ipady=15)
            
            # Add hover effects
            btn.bind('<Enter>', lambda e, idx=i: self.on_hover_enter(idx))
            btn.bind('<Leave>', lambda e, idx=i: self.on_hover_leave(idx))
            
            self.buttons.append(btn)

    def create_timer_display(self, parent):
        self.timer_frame = ttk.Frame(parent)
        self.timer_frame.pack(pady=5)
        
        self.timer_label = ttk.Label(
            self.timer_frame,
            text="⏱️ Timer: --:--",
            font=("Arial", 12, "bold")
        )
        self.timer_label.pack()

    def create_control_buttons(self, parent):
        controls_frame = ttk.Frame(parent)
        controls_frame.pack(pady=10)
        
        ttk.Button(
            controls_frame,
            text="🆕 New Game",
            command=self.reset_game,
            bootstyle="success"
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            controls_frame,
            text="📊 Stats",
            command=self.show_detailed_stats,
            bootstyle="info-outline"
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            controls_frame,
            text="🏆 Achievements",
            command=self.show_achievements,
            bootstyle="warning-outline"
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            controls_frame,
            text="🗑️ Reset All",
            command=self.clear_all_data,
            bootstyle="danger-outline"
        ).pack(side=tk.LEFT, padx=5)

    def create_notification_area(self, parent):
        self.notification_frame = ttk.Frame(parent)
        self.notification_frame.pack(pady=5)
        
        self.notification_label = ttk.Label(
            self.notification_frame,
            text="",
            font=("Arial", 10, "bold"),
            foreground="gold"
        )

    # === Event Handlers ===
    def toggle_theme(self):
        themes = ["cosmo", "darkly", "superhero", "solar", "cyborg", "vapor"]
        current_idx = themes.index(self.current_theme)
        self.current_theme = themes[(current_idx + 1) % len(themes)]
        
        try:
            self.style.theme_use(self.current_theme)
            self.theme_btn.config(text="🌙" if "dark" not in self.current_theme else "☀️")
        except:
            self.current_theme = "cosmo"
            self.style.theme_use(self.current_theme)
        
        self.save_data()

    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled and SOUND_ENABLED
        self.sound_btn.config(text="🔊" if self.sound_enabled else "🔇")
        if self.sound_enabled:
            self.play_sound(hover_sound)
        self.save_data()

    def on_mode_change(self, event=None):
        self.game_mode = self.mode_var.get()
        self.subtitle_label.config(text=f"Mode: {self.game_mode} | AI: {self.ai_personality}")
        self.reset_game()

    def on_diff_change(self):
        self.difficulty = self.diff_var.get()

    def on_ai_change(self, event=None):
        self.ai_personality = self.ai_var.get()
        self.subtitle_label.config(text=f"Mode: {self.game_mode} | AI: {self.ai_personality}")

    def on_hover_enter(self, idx):
        if self.board[idx] == ' ' and not self.game_over:
            self.buttons[idx].configure(bootstyle="info-outline")
            self.play_sound(hover_sound)

    def on_hover_leave(self, idx):
        if self.board[idx] == ' ' and not self.game_over:
            self.buttons[idx].configure(bootstyle="default")

    def on_click(self, idx):
        if self.board[idx] != ' ' or self.current_player != 'X' or self.game_over:
            return
        
        if not self.game_start_time:
            self.game_start_time = time.time()
            if self.game_mode == "Speed":
                self.start_speed_timer()
        
        self.play_sound(click_sound)
        self.make_move(idx, 'X')
        
        if self.check_win('X'):
            self.handle_game_end('X')
        elif self.is_board_full():
            self.handle_game_end('Draw')
        else:
            self.current_player = 'O'
            self.root.after(random.randint(300, 800), self.ai_turn)

    def make_move(self, idx, player):
        self.board[idx] = player
        symbol = 'X' if player == 'X' else 'O'
        self.buttons[idx].config(text=symbol, state='disabled')
        
        # Visual styling
        if player == 'X':
            self.buttons[idx].configure(bootstyle="primary")
        else:
            self.buttons[idx].configure(bootstyle="danger")

    def ai_turn(self):
        if self.game_over:
            return
            
        move = self.get_enhanced_ai_move()
        if move is not None:
            self.play_sound(click_sound)
            self.make_move(move, 'O')
            
            if self.check_win('O'):
                self.handle_game_end('O')
            elif self.is_board_full():
                self.handle_game_end('Draw')
            else:
                self.current_player = 'X'

    def get_enhanced_ai_move(self):
        empty = [i for i, c in enumerate(self.board) if c == ' ']
        if not empty:
            return None

        personality = self.ai_personalities[self.ai_personality]
        
        # Easy mode - mostly random
        if self.difficulty == "Easy":
            return random.choice(empty)
        
        # Medium mode - some randomness
        if self.difficulty == "Medium" and random.random() < personality["random_factor"]:
            return random.choice(empty)
        
        # Check for winning move
        if random.random() < personality["win_priority"]:
            for i in empty:
                self.board[i] = 'O'
                if self.check_win('O'):
                    self.board[i] = ' '
                    return i
                self.board[i] = ' '
        
        # Check for blocking move
        if random.random() < personality["block_priority"]:
            for i in empty:
                self.board[i] = 'X'
                if self.check_win('X'):
                    self.board[i] = ' '
                    return i
                self.board[i] = ' '
        
        # Strategic positions (Hard mode)
        if self.difficulty == "Hard":
            return self.get_strategic_move(empty)
        
        return random.choice(empty)

    def get_strategic_move(self, empty):
        # Advanced AI strategy
        priorities = []
        
        # Center is strongest
        if 4 in empty:
            priorities.append((4, 3))
        
        # Corners are next best
        corners = [0, 2, 6, 8]
        for corner in corners:
            if corner in empty:
                priorities.append((corner, 2))
        
        # Edges last
        edges = [1, 3, 5, 7]
        for edge in edges:
            if edge in empty:
                priorities.append((edge, 1))
        
        # Sort by priority and add some randomness
        priorities.sort(key=lambda x: x[1] + random.random() * 0.5, reverse=True)
        
        return priorities[0][0] if priorities else random.choice(empty)

    def handle_game_end(self, winner):
        game_duration = time.time() - self.game_start_time if self.game_start_time else 0
        self.game_over = True
        
        # Update statistics
        self.total_games += 1
        
        if winner == 'X':
            self.scores['X'] += 1
            self.player_streak += 1
            self.ai_streak = 0
            self.animate_win('X')
            self.play_sound(win_sound)
            
            # Check for speed achievement
            if game_duration < 10:
                self.unlock_achievement('speed_demon')
            
            # Check for win record
            if game_duration < self.fastest_win:
                self.fastest_win = game_duration
            
            self.check_achievements()
            self.celebrate_win('blue')
            self.show_game_result("🎉 You Win! 🎉", "success")
            
        elif winner == 'O':
            self.scores['O'] += 1
            self.ai_streak += 1
            self.player_streak = 0
            self.animate_win('O')
            self.play_sound(win_sound)
            self.celebrate_win('red')
            self.show_game_result("🤖 AI Wins! 🤖", "danger")
            
        else:  # Draw
            self.player_streak = 0
            self.ai_streak = 0
            self.play_sound(draw_sound)
            self.show_game_result("🤝 It's a Draw! 🤝", "warning")
        
        # Record game in history
        self.game_history.append({
            'result': winner,
            'duration': game_duration,
            'difficulty': self.difficulty,
            'mode': self.game_mode,
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep only last 50 games
        if len(self.game_history) > 50:
            self.game_history = self.game_history[-50:]
        
        self.update_ui()
        self.save_data()

    def check_achievements(self):
        # First win
        if self.scores['X'] == 1 and 'first_win' not in self.achievements:
            self.unlock_achievement('first_win')
        
        # Streak achievements
        if self.player_streak >= 10:
            self.unlock_achievement('streak_10')
        elif self.player_streak >= 5:
            self.unlock_achievement('streak_5')
        elif self.player_streak >= 3:
            self.unlock_achievement('streak_3')
        
        # Difficulty achievements
        if self.difficulty == "Hard" and 'hard_mode' not in self.achievements:
            self.unlock_achievement('hard_mode')
        
        # Perfect game
        if self.scores['X'] > 0 and self.scores['O'] == 0 and 'perfectionist' not in self.achievements:
            self.unlock_achievement('perfectionist')
        
        # Games milestone
        if self.total_games >= 100:
            self.unlock_achievement('century')

    def unlock_achievement(self, achievement_id):
        if achievement_id not in self.achievements:
            self.achievements.add(achievement_id)
            achievement = ACHIEVEMENTS[achievement_id]
            self.play_sound(achievement_sound)
            self.show_achievement_notification(achievement)

    def show_achievement_notification(self, achievement):
        self.notification_label.config(
            text=f"🏆 ACHIEVEMENT UNLOCKED: {achievement['icon']} {achievement['name']}"
        )
        self.notification_label.pack()
        
        # Auto-hide after 3 seconds
        self.root.after(3000, lambda: self.notification_label.pack_forget())

    def animate_win(self, player):
        win_combo = self.get_winning_combo(player)
        if not win_combo:
            return
        
        def flash(step=0):
            if step >= 8:
                return
            
            try:
                style = "warning" if step % 2 == 0 else ("primary" if player == 'X' else "danger")
                for i in win_combo:
                    self.buttons[i].configure(bootstyle=style)
            except:
                pass
            
            self.root.after(150, flash, step + 1)
        
        flash()

    def get_winning_combo(self, player):
        for combo in self.winning_combinations:
            if all(self.board[i] == player for i in combo):
                return combo
        return None

    def celebrate_win(self, color):
        if self.animation_active:
            return
            
        self.animation_active = True
        self.effects_canvas.config(
            bg="#2b2b2b" if "dark" in self.current_theme else "white"
        )
        self.effects_canvas.pack(pady=5)
        self.effects_canvas.delete("all")
        self.particles = []

        # Create celebration particles
        colors = ['gold', 'red', 'blue', 'lime', 'magenta', 'cyan', color]
        
        # Firework effect
        for _ in range(60):
            x = random.randint(50, 430)
            y = random.randint(50, 150)
            particle_color = random.choice(colors)
            self.particles.append(EnhancedParticle(self.effects_canvas, x, y, particle_color, 'firework'))
        
        # Confetti shower
        for _ in range(40):
            x = random.randint(0, 480)
            y = random.randint(-50, 0)
            particle_color = random.choice(colors)
            self.particles.append(EnhancedParticle(self.effects_canvas, x, y, particle_color, 'confetti'))
        
        self.animate_particles()

    def animate_particles(self):
        if not self.animation_active:
            return
            
        alive_particles = []
        for particle in self.particles:
            if particle.alive:
                particle.update()
                if particle.alive:
                    alive_particles.append(particle)
        
        self.particles = alive_particles
        
        if self.particles:
            self.root.after(40, self.animate_particles)
        else:
            self.animation_active = False
            self.effects_canvas.pack_forget()

    def start_speed_timer(self):
        self.time_remaining = 30  # 30 seconds for speed mode
        self.timer_active = True
        self.update_timer()

    def update_timer(self):
        if not self.timer_active or self.game_over:
            return
            
        if self.time_remaining <= 0:
            self.handle_game_end('O')  # AI wins on timeout
            return
        
        minutes = self.time_remaining // 60
        seconds = self.time_remaining % 60
        self.timer_label.config(text=f"⏱️ Timer: {minutes:02d}:{seconds:02d}")
        
        if self.time_remaining <= 5:
            self.timer_label.config(foreground="red")
            self.play_sound(countdown_sound)
        
        self.time_remaining -= 1
        self.root.after(1000, self.update_timer)

    def start_session_timer(self):
        def update_session():
            if hasattr(self, 'root'):
                self.play_time += 1
                self.root.after(60000, update_session)  # Update every minute
        
        self.root.after(60000, update_session)

    def show_game_result(self, message, style):
        # Create a temporary result window
        result_window = tk.Toplevel(self.root)
        result_window.title("Game Result")
        result_window.geometry("300x150")
        result_window.transient(self.root)
        result_window.grab_set()
        
        # Center the window
        result_window.geometry("+{}+{}".format(
            self.root.winfo_rootx() + 100,
            self.root.winfo_rooty() + 100
        ))
        
        ttk.Label(
            result_window,
            text=message,
            font=("Arial", 16, "bold")
        ).pack(pady=20)
        
        ttk.Button(
            result_window,
            text="Continue",
            command=result_window.destroy,
            bootstyle=style
        ).pack(pady=10)
        
        # Auto-close after 3 seconds
        result_window.after(3000, result_window.destroy)

    def show_detailed_stats(self):
        stats_window = tk.Toplevel(self.root)
        stats_window.title("📊 Detailed Statistics")
        stats_window.geometry("400x500")
        stats_window.transient(self.root)
        
        # Create notebook for tabbed interface
        notebook = ttk.Notebook(stats_window)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # General stats tab
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="General")
        
        stats_text = f"""
🎮 GAME STATISTICS 🎮

Total Games Played: {self.total_games}
Games Won: {self.scores['X']}
Games Lost: {self.scores['O']}
Draws: {self.total_games - self.scores['X'] - self.scores['O']}

Win Rate: {(self.scores['X']/max(1,self.total_games)*100):.1f}%

Current Streak: {self.player_streak} wins
Best Win Streak: {max(self.player_streak, max([len([g for g in group]) for result, group in [(k, list(g)) for k, g in __import__('itertools').groupby([g['result'] for g in self.game_history])] if result == 'X'], default=0))}

Fastest Win: {self.fastest_win:.1f}s
Total Play Time: {self.play_time//60}h {self.play_time%60}m

Achievements Unlocked: {len(self.achievements)}/{len(ACHIEVEMENTS)}
        """
        
        ttk.Label(general_frame, text=stats_text, font=("Courier", 10)).pack(pady=20)
        
        # Recent games tab
        history_frame = ttk.Frame(notebook)
        notebook.add(history_frame, text="Recent Games")
        
        # Create treeview for game history
        tree = ttk.Treeview(history_frame, columns=('Result', 'Duration', 'Difficulty'), show='headings')
        tree.heading('Result', text='Result')
        tree.heading('Duration', text='Duration (s)')
        tree.heading('Difficulty', text='Difficulty')
        
        for game in self.game_history[-20:]:  # Last 20 games
            result_text = "Win" if game['result'] == 'X' else "Loss" if game['result'] == 'O' else "Draw"
            tree.insert('', 'end', values=(result_text, f"{game['duration']:.1f}", game['difficulty']))
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def show_achievements(self):
        achievement_window = tk.Toplevel(self.root)
        achievement_window.title("🏆 Achievements")
        achievement_window.geometry("500x600")
        achievement_window.transient(self.root)
        
        # Create scrollable frame
        canvas = tk.Canvas(achievement_window)
        scrollbar = ttk.Scrollbar(achievement_window, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Add achievements
        for achievement_id, achievement in ACHIEVEMENTS.items():
            frame = ttk.Frame(scrollable_frame)
            frame.pack(fill=tk.X, padx=10, pady=5)
            
            unlocked = achievement_id in self.achievements
            
            # Achievement icon and name
            icon_label = ttk.Label(
                frame,
                text=achievement['icon'] if unlocked else "🔒",
                font=("Arial", 20)
            )
            icon_label.pack(side=tk.LEFT, padx=10)
            
            info_frame = ttk.Frame(frame)
            info_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            name_label = ttk.Label(
                info_frame,
                text=achievement['name'],
                font=("Arial", 12, "bold"),
                foreground="gold" if unlocked else "gray"
            )
            name_label.pack(anchor="w")
            
            desc_label = ttk.Label(
                info_frame,
                text=achievement['desc'],
                font=("Arial", 10),
                foreground="black" if unlocked else "gray"
            )
            desc_label.pack(anchor="w")
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def clear_all_data(self):
        if messagebox.askyesno("Reset All Data", "Are you sure? This will delete all progress, achievements, and statistics!"):
            self.scores = {"X": 0, "O": 0}
            self.player_streak = 0
            self.ai_streak = 0
            self.achievements = set()
            self.total_games = 0
            self.fastest_win = float('inf')
            self.play_time = 0
            self.game_history = []
            self.update_ui()
            self.save_data()
            messagebox.showinfo("Reset Complete", "All data has been reset!")

    def reset_game(self):
        # Stop any active timers
        self.timer_active = False
        
        # Reset game state
        self.board = [' ' for _ in range(9)]
        self.current_player = 'X'
        self.game_over = False
        self.game_start_time = None
        self.time_remaining = 0
        
        # Reset UI
        for btn in self.buttons:
            btn.config(text=' ', state='normal')
            btn.configure(bootstyle="default")
        
        # Hide effects
        self.animation_active = False
        self.particles = []
        self.effects_canvas.pack_forget()
        self.notification_label.pack_forget()
        
        # Update timer display
        self.timer_label.config(text="⏱️ Timer: --:--", foreground="black")
        
        self.save_data()

    def check_win(self, player):
        return any(all(self.board[i] == player for i in combo) for combo in self.winning_combinations)

    def is_board_full(self):
        return all(c != ' ' for c in self.board)

    def play_sound(self, sound):
        if self.sound_enabled and sound and SOUND_ENABLED:
            try:
                sound.play()
            except:
                pass

    def update_ui(self):
        self.score_label.config(
            text=f"Score — You: {self.scores['X']} | AI: {self.scores['O']}"
        )
        self.streak_label.config(
            text=f"🔥 Streak: You {self.player_streak} | AI {self.ai_streak}"
        )
        self.games_label.config(text=f"Games: {self.total_games}")

    def save_data(self):
        data = {
            "scores": self.scores,
            "player_streak": self.player_streak,
            "ai_streak": self.ai_streak,
            "theme": self.current_theme,
            "sound_enabled": self.sound_enabled,
            "achievements": list(self.achievements),
            "total_games": self.total_games,
            "fastest_win": self.fastest_win,
            "play_time": self.play_time,
            "session_start": self.session_start,
            "game_history": self.game_history
        }
        save_game_data(data)

def main():
    try:
        app = ttk.Window(themename="cosmo")
        game = TicTacToeGUI(app)
        app.mainloop()
    except Exception as e:
        print(f"Error starting enhanced application: {e}")
        # Fallback to basic tkinter
        root = tk.Tk()
        root.title("Tic Tac Toe (Basic Mode)")
        root.geometry("300x400")
        
        label = tk.Label(
            root, 
            text="Enhanced features unavailable.\nInstall required packages:\n\npip install ttkbootstrap pygame numpy\n\nUsing basic mode...",
            font=("Arial", 10),
            justify=tk.CENTER
        )
        label.pack(pady=50)
        
        # Basic game implementation would go here
        tk.Button(root, text="Close", command=root.destroy).pack(pady=20)
        root.mainloop()

if __name__ == "__main__":
    main()