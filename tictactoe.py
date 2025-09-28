import random
import json
import os
import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
import pygame
import numpy as np

# === Sound Setup ===
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

def create_sound(freq, duration=0.3):
    sample_rate = 22050
    t = np.linspace(0, duration, int(sample_rate * duration))
    wave = np.sin(2 * np.pi * freq * t) * 0.2
    stereo = np.column_stack((wave, wave))
    return pygame.sndarray.make_sound((stereo * 32767).astype(np.int16))

click_sound = create_sound(600)
win_sound = create_sound(800, 0.5)
draw_sound = create_sound(400, 0.4)

# === Score File ===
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
                    "theme": data.get("theme", "cosmo")
                }
        except:
            pass
    return {"scores": {"X": 0, "O": 0}, "player_streak": 0, "ai_streak": 0, "theme": "cosmo"}

def save_game_data(scores, player_streak, ai_streak, theme):
    try:
        with open(SCORE_FILE, 'w') as f:
            json.dump({
                "scores": scores,
                "player_streak": player_streak,
                "ai_streak": ai_streak,
                "theme": theme
            }, f)
    except Exception as e:
        print(f"Error saving data: {e}")

# === Confetti Particle ===
class ConfettiParticle:
    def __init__(self, canvas, x, y, color):
        self.canvas = canvas
        self.x = x
        self.y = y
        self.size = random.randint(3, 7)
        self.color = color
        self.shape = random.choice(['oval', 'rect'])
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-8, -4)
        self.gravity = 0.1
        self.id = None
        self.alive = True
        self.draw()

    def draw(self):
        if self.id:
            try:
                self.canvas.delete(self.id)
            except tk.TclError:
                pass
        
        try:
            if self.shape == 'oval':
                self.id = self.canvas.create_oval(
                    self.x, self.y,
                    self.x + self.size, self.y + self.size,
                    fill=self.color, outline=""
                )
            else:
                self.id = self.canvas.create_rectangle(
                    self.x, self.y,
                    self.x + self.size, self.y + self.size,
                    fill=self.color, outline=""
                )
        except tk.TclError:
            self.alive = False

    def update(self):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.draw()
        if self.y > 600 or self.x < -50 or self.x > 500:
            self.alive = False

# === Main Game ===
class TicTacToeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic Tac Toe 🎉")
        self.root.geometry("420x680")
        self.root.resizable(False, False)

        # Load saved data
        data = load_game_data()
        self.scores = data["scores"]
        self.player_streak = data["player_streak"]
        self.ai_streak = data["ai_streak"]
        self.current_theme = data["theme"]

        # Apply theme
        self.style = ttk.Style()
        try:
            self.style.theme_use(self.current_theme)
        except tk.TclError:
            self.current_theme = "cosmo"
            self.style.theme_use(self.current_theme)

        # Game state
        self.board = [' ' for _ in range(9)]
        self.current_player = 'X'
        self.game_over = False
        self.difficulty = "Medium"
        self.winning_combinations = [
            [0,1,2],[3,4,5],[6,7,8],
            [0,3,6],[1,4,7],[2,5,8],
            [0,4,8],[2,4,6]
        ]
        self.confetti_active = False
        self.particles = []

        self.create_widgets()

    def create_widgets(self):
        # Header
        self.header_label = ttk.Label(self.root, text="Tic Tac Toe", font=("Arial", 18, "bold"))
        self.header_label.pack(pady=5)

        # Theme toggle
        theme_frame = ttk.Frame(self.root)
        theme_frame.pack(pady=5)
        self.theme_btn = ttk.Button(
            theme_frame,
            text="🌙 Dark Mode" if self.current_theme == "cosmo" else "☀️ Light Mode",
            command=self.toggle_theme,
            bootstyle="secondary"
        )
        self.theme_btn.pack()

        # Difficulty
        diff_frame = ttk.Frame(self.root)
        diff_frame.pack(pady=5)
        ttk.Label(diff_frame, text="AI Difficulty:").pack(side="left", padx=(0,10))
        self.diff_var = tk.StringVar(value=self.difficulty)
        for level in ["Easy", "Medium", "Hard"]:
            ttk.Radiobutton(
                diff_frame, text=level,
                variable=self.diff_var, value=level,
                command=self.on_diff_change
            ).pack(side="left", padx=5)

        # Score
        self.score_label = ttk.Label(
            self.root,
            text=f"Score — You (X): {self.scores['X']} | AI (O): {self.scores['O']}",
            font=("Arial", 13, "bold")
        )
        self.score_label.pack(pady=5)

        # Streak
        self.streak_label = ttk.Label(
            self.root,
            text=f"Streak — You: {self.player_streak} 🔥 | AI: {self.ai_streak} 🔥",
            font=("Arial", 11)
        )
        self.streak_label.pack(pady=2)

        # Board
        board_frame = ttk.Frame(self.root)
        board_frame.pack(pady=10)
        self.buttons = []
        for i in range(9):
            btn = ttk.Button(
                board_frame, text=' ', width=4,
                command=lambda idx=i: self.on_click(idx)
            )
            row, col = divmod(i, 3)
            btn.grid(row=row, column=col, padx=5, pady=5, ipadx=20, ipady=20)
            self.buttons.append(btn)

        # Confetti Canvas
        self.confetti_canvas = tk.Canvas(self.root, width=420, height=200, highlightthickness=0)
        self.confetti_canvas.pack_forget()

        # Control buttons
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=10)
        
        reset_btn = ttk.Button(control_frame, text="New Game", command=self.reset_game, bootstyle="info-outline")
        reset_btn.pack(side="left", padx=5)
        
        clear_scores_btn = ttk.Button(control_frame, text="Clear Scores", command=self.clear_scores, bootstyle="warning-outline")
        clear_scores_btn.pack(side="left", padx=5)

        # Initialize UI
        self.update_streak_colors()

    def toggle_theme(self):
        if self.current_theme == "cosmo":
            self.current_theme = "darkly"
            self.theme_btn.config(text="☀️ Light Mode")
        else:
            self.current_theme = "cosmo"
            self.theme_btn.config(text="🌙 Dark Mode")
        
        try:
            self.style.theme_use(self.current_theme)
        except tk.TclError:
            print(f"Theme '{self.current_theme}' not available")
        
        self.update_streak_colors()
        save_game_data(self.scores, self.player_streak, self.ai_streak, self.current_theme)

    def update_streak_colors(self):
        # Adjust streak label color for readability in dark mode
        try:
            if self.current_theme == "darkly":
                self.streak_label.config(foreground="lightgray")
            else:
                self.streak_label.config(foreground="black")
        except tk.TclError:
            pass

    def on_diff_change(self):
        self.difficulty = self.diff_var.get()

    def on_click(self, idx):
        if self.board[idx] != ' ' or self.current_player != 'X' or self.game_over:
            return
        
        try:
            click_sound.play()
        except pygame.error:
            pass
            
        self.board[idx] = 'X'
        self.buttons[idx].config(text='X', state='disabled')
        
        # Apply color styling
        try:
            self.buttons[idx].configure(bootstyle="info")
        except:
            pass

        if self.check_win('X'):
            self.animate_win('X')
            self.scores['X'] += 1
            self.player_streak += 1
            self.ai_streak = 0
            self.update_ui()
            try:
                win_sound.play()
            except pygame.error:
                pass
            self.confetti_celebrate('blue')
            self.end_game("You Win! 🎉")
            return
        elif self.is_board_full():
            try:
                draw_sound.play()
            except pygame.error:
                pass
            self.player_streak = 0
            self.ai_streak = 0
            self.update_ui()
            self.end_game("It's a Draw! 🤝")
            return

        self.current_player = 'O'
        self.root.after(600, self.ai_turn)

    def ai_turn(self):
        if self.game_over: 
            return
            
        move = self.get_ai_move()
        if move is not None:
            try:
                click_sound.play()
            except pygame.error:
                pass
                
            self.board[move] = 'O'
            self.buttons[move].config(text='O', state='disabled')
            
            # Apply color styling
            try:
                self.buttons[move].configure(bootstyle="danger")
            except:
                pass

            if self.check_win('O'):
                self.animate_win('O')
                self.scores['O'] += 1
                self.ai_streak += 1
                self.player_streak = 0
                self.update_ui()
                try:
                    win_sound.play()
                except pygame.error:
                    pass
                self.confetti_celebrate('red')
                self.end_game("AI Wins! 🤖")
                return
            elif self.is_board_full():
                try:
                    draw_sound.play()
                except pygame.error:
                    pass
                self.player_streak = 0
                self.ai_streak = 0
                self.update_ui()
                self.end_game("It's a Draw! 🤝")
                return

        self.current_player = 'X'

    def get_ai_move(self):
        empty = [i for i, c in enumerate(self.board) if c == ' ']
        if not empty: 
            return None

        if self.difficulty == "Easy":
            return random.choice(empty)

        if self.difficulty == "Medium" and random.random() < 0.4:
            return random.choice(empty)

        # Check for winning move
        for i in empty:
            self.board[i] = 'O'
            if self.check_win('O'):
                self.board[i] = ' '
                return i
            self.board[i] = ' '

        # Check for blocking move
        for i in empty:
            self.board[i] = 'X'
            if self.check_win('X'):
                self.board[i] = ' '
                return i
            self.board[i] = ' '

        # Strategic moves for hard difficulty
        if self.difficulty == "Hard":
            prefs = [4, 0, 2, 6, 8, 1, 3, 5, 7]  # Center, corners, edges
            for i in prefs:
                if i < len(self.board) and self.board[i] == ' ':
                    return i

        return random.choice(empty)

    def check_win(self, p):
        return any(all(self.board[i] == p for i in combo) for combo in self.winning_combinations)

    def is_board_full(self):
        return all(c != ' ' for c in self.board)

    def animate_win(self, player):
        win_combo = next((c for c in self.winning_combinations if all(self.board[i] == player for i in c)), None)
        if not win_combo: 
            return

        def flash(step=0):
            if step >= 6 or self.game_over:
                return
            
            try:
                if step % 2 == 0:
                    bootstyle = "warning" if player == 'X' else "warning"
                else:
                    bootstyle = "info" if player == 'X' else "danger"
                
                for i in win_combo:
                    self.buttons[i].configure(bootstyle=bootstyle)
            except:
                pass
                
            self.root.after(200, flash, step + 1)
        
        flash()

    def confetti_celebrate(self, win_color):
        if self.confetti_active: 
            return
            
        self.confetti_active = True
        bg = "#2b2b2b" if self.current_theme == "darkly" else "white"
        self.confetti_canvas.config(bg=bg)
        self.confetti_canvas.pack(pady=5)
        self.confetti_canvas.delete("all")
        self.particles = []

        colors = ['gold', 'red', 'blue', 'lime', 'magenta', 'cyan', win_color]
        for _ in range(80):  # Reduced particle count for performance
            x = random.randint(0, 420)
            y = random.randint(-50, 0)
            color = random.choice(colors)
            self.particles.append(ConfettiParticle(self.confetti_canvas, x, y, color))

        self.animate_confetti()

    def animate_confetti(self):
        if not self.confetti_active: 
            return
            
        alive = []
        for p in self.particles:
            if p.alive:
                p.update()
                if p.alive:
                    alive.append(p)
                    
        self.particles = alive
        
        if self.particles:
            self.root.after(50, self.animate_confetti)  # Slower animation
        else:
            self.confetti_active = False
            self.confetti_canvas.pack_forget()

    def update_ui(self):
        self.score_label.config(
            text=f"Score — You (X): {self.scores['X']} | AI (O): {self.scores['O']}"
        )
        self.streak_label.config(
            text=f"Streak — You: {self.player_streak} 🔥 | AI: {self.ai_streak} 🔥"
        )
        save_game_data(self.scores, self.player_streak, self.ai_streak, self.current_theme)

    def end_game(self, msg):
        self.game_over = True
        messagebox.showinfo("Game Over", msg)

    def reset_game(self):
        self.board = [' ' for _ in range(9)]
        self.current_player = 'X'
        self.game_over = False
        
        for btn in self.buttons:
            btn.config(text=' ', state='normal')
            try:
                btn.configure(bootstyle="default")
            except:
                pass
                
        # Hide confetti canvas
        self.confetti_active = False
        self.particles = []
        self.confetti_canvas.pack_forget()
        
        save_game_data(self.scores, self.player_streak, self.ai_streak, self.current_theme)

    def clear_scores(self):
        if messagebox.askyesno("Clear Scores", "Are you sure you want to reset all scores and streaks?"):
            self.scores = {"X": 0, "O": 0}
            self.player_streak = 0
            self.ai_streak = 0
            self.update_ui()

def main():
    try:
        app = ttk.Window(themename="cosmo")
        game = TicTacToeGUI(app)
        app.mainloop()
    except Exception as e:
        print(f"Error starting application: {e}")
        # Fallback to regular tkinter if ttkbootstrap fails
        root = tk.Tk()
        print("Using fallback tkinter interface...")
        root.title("Tic Tac Toe (Fallback Mode)")
        root.geometry("300x400")
        
        # Simple fallback game would go here
        label = tk.Label(root, text="Error loading full interface.\nPlease install required packages:\npip install ttkbootstrap pygame numpy")
        label.pack(pady=50)
        
        root.mainloop()

if __name__ == "__main__":
    main()