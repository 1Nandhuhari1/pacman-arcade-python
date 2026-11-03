import os
import sys
import tkinter as tk
import random
try:
    import winsound
except ImportError:
    winsound = None

try:
    import cloud_backend
except ImportError:
    cloud_backend = None

# --- Audio Placeholders ---
# YOU CAN ADD YOUR OWN CUSTOM AUDIO HERE!
# Just put your .wav files in this folder and uncomment the lines below.

def play_sound_waka():
    # Example: winsound.PlaySound("waka.wav", winsound.SND_ASYNC)
    pass

def play_sound_power_pill():
    # Example: winsound.PlaySound("power_pill.wav", winsound.SND_ASYNC)
    pass

def play_sound_ghost_eaten():
    # Example: winsound.PlaySound("ghost_eaten.wav", winsound.SND_ASYNC)
    pass

def play_sound_game_over():
    # Example: winsound.PlaySound("game_over.wav", winsound.SND_ASYNC)
    pass

# --- Constants ---
TILE_SIZE = 24
WIDTH = 19
HEIGHT = 15
FPS = 30
TICK_MS = 1000 // FPS

SPEED = 4
GHOST_SPEED = 3
SCARED_SPEED = 2

C_BG = "black"
C_WALL = "blue"
C_DOT = "white"
C_POWER = "orange"
C_PACMAN = "yellow"
GHOST_COLORS = ["red", "pink", "cyan", "orange"]
GHOST_EMOJIS = ["👻", "👿", "👾", "👺"]

DIRS = {
    'Up': (0, -1),
    'Down': (0, 1),
    'Left': (-1, 0),
    'Right': (1, 0),
    'Stop': (0, 0)
}

OPPOSITE = {
    'Up': 'Down', 'Down': 'Up',
    'Left': 'Right', 'Right': 'Left',
    'Stop': 'Stop'
}

MAZE_LAYOUTS = [
    [
        "###################",
        "#........#........#",
        "#o##.###.#.###.##o#",
        "#.................#",
        "#.##.#.#####.#.##.#",
        "#....#.......#....#",
        "####.####-####.####",
        "    .###   ###.    ",
        "####.#########.####",
        "#.................#",
        "#.##.###.#.###.##.#",
        "#o.#..... .....#.o#",
        "##.#.#.#####.#.#.##",
        "#....#.......#....#",
        "###################"
    ],
    [
        "###################",
        "#........#........#",
        "#o####.#.#.#.####o#",
        "#......#.#.#......#",
        "####.#.#####.#.####",
        "     #.......#     ",
        "####.#.##-##.#.####",
        ".......#   #.......",
        "####.#.#####.#.####",
        "     #.......#     ",
        "####.#.#####.#.####",
        "#o.....#...#.....o#",
        "#.####.#.#.#.####.#",
        "#........#........#",
        "###################"
    ],
    [
        "###################",
        "#o...............o#",
        "#.###.#######.###.#",
        "#.#.............#.#",
        "#.#.###.###.###.#.#",
        "#.......#.........#",
        "###.###.#-###.#####",
        "    #...# #...#    ",
        "###.#########.#####",
        "#.................#",
        "#.###.#######.###.#",
        "#.#.............#.#",
        "#.###.#######.###.#",
        "#o...............o#",
        "###################"
    ]
]

class Entity:
    def __init__(self, canvas, cx, cy, color, size_factor=0.8):
        self.canvas = canvas
        self.start_cx = cx
        self.start_cy = cy
        self.cx = cx
        self.cy = cy
        self.color = color
        self.size_factor = size_factor
        r = (TILE_SIZE // 2) * self.size_factor
        self.id = self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=color)
        self.dir = 'Stop'
        self.next_dir = 'Stop'
        self.speed = SPEED

    def reset_pos(self):
        self.cx = self.start_cx
        self.cy = self.start_cy
        self.dir = 'Stop'
        self.next_dir = 'Stop'
        self.update_draw()

    def update_draw(self):
        r = (TILE_SIZE // 2) * self.size_factor
        self.canvas.coords(self.id, self.cx - r, self.cy - r, self.cx + r, self.cy + r)
        self.canvas.itemconfig(self.id, fill=self.color)

    def is_aligned(self):
        return self.cx % TILE_SIZE == TILE_SIZE // 2 and self.cy % TILE_SIZE == TILE_SIZE // 2

    def can_move(self, d, maze):
        dx, dy = DIRS[d]
        tx = (self.cx // TILE_SIZE) + dx
        ty = (self.cy // TILE_SIZE) + dy
        if tx < 0 or tx >= WIDTH: return True
        if ty < 0 or ty >= HEIGHT: return False
        char = maze[ty][tx]
        if isinstance(self, Pacman) and char == '-': return False
        return char != '#'

    def move(self, maze):
        if OPPOSITE[self.dir] == self.next_dir and self.next_dir != 'Stop':
            self.dir = self.next_dir

        if self.is_aligned():
            if self.next_dir != 'Stop' and self.can_move(self.next_dir, maze):
                self.dir = self.next_dir
            elif not self.can_move(self.dir, maze):
                self.dir = 'Stop'

        dx, dy = DIRS[self.dir]
        self.cx += dx * self.speed
        self.cy += dy * self.speed

        if self.cx < 0:
            self.cx = WIDTH * TILE_SIZE
        elif self.cx > WIDTH * TILE_SIZE:
            self.cx = 0

        self.update_draw()


class Pacman(Entity):
    def __init__(self, canvas):
        super().__init__(canvas, 9 * TILE_SIZE + 12, 11 * TILE_SIZE + 12, C_PACMAN, 0.8)
        self.mouth_open = True
        self.anim_timer = 0
        self.last_dir = 'Right'
        r = (TILE_SIZE // 2) * self.size_factor
        self.canvas.delete(self.id)
        self.id = self.canvas.create_arc(self.cx - r, self.cy - r, self.cx + r, self.cy + r, fill=self.color, start=30, extent=300, style=tk.PIESLICE, outline="")

    def reset_pos(self):
        super().reset_pos()
        self.last_dir = 'Right'
        self.mouth_open = True
        self.anim_timer = 0

    def update_draw(self):
        r = (TILE_SIZE // 2) * self.size_factor
        self.canvas.coords(self.id, self.cx - r, self.cy - r, self.cx + r, self.cy + r)
        
        if self.dir != 'Stop':
            self.last_dir = self.dir
            self.anim_timer += 1
            if self.anim_timer >= 4:
                self.mouth_open = not self.mouth_open
                self.anim_timer = 0

        if not self.mouth_open:
            start_angle = 0
            extent_angle = 359.9
        else:
            if self.last_dir == 'Right': start_angle = 30
            elif self.last_dir == 'Up': start_angle = 120
            elif self.last_dir == 'Left': start_angle = 210
            elif self.last_dir == 'Down': start_angle = 300
            else: start_angle = 30
            extent_angle = 300

        self.canvas.itemconfig(self.id, start=start_angle, extent=extent_angle, fill=self.color)


class Ghost(Entity):
    def __init__(self, canvas, idx, base_speed):
        super().__init__(canvas, 9 * TILE_SIZE + 12, 7 * TILE_SIZE + 12, GHOST_COLORS[idx], 0.8)
        self.idx = idx
        self.base_color = GHOST_COLORS[idx]
        self.state = 'IN_HOUSE'
        self.delay = [0, 30, 90, 150][idx]
        self.timer = 0
        self.base_speed = base_speed
        self.speed = base_speed
        
        r = (TILE_SIZE // 2) * self.size_factor
        self.canvas.delete(self.id) 
        self.id = self.canvas.create_text(self.cx, self.cy, text=GHOST_EMOJIS[idx], font=("Segoe UI Emoji", int(r*1.8)), fill=self.base_color)

    def reset_pos(self):
        super().reset_pos()
        self.state = 'IN_HOUSE'
        self.timer = 0
        self.speed = self.base_speed

    def update_draw(self):
        self.canvas.coords(self.id, self.cx, self.cy)
        if self.state == 'SCARED':
            self.canvas.itemconfig(self.id, text="😨", fill="blue")
        else:
            self.canvas.itemconfig(self.id, text=GHOST_EMOJIS[self.idx], fill=self.base_color)

    def can_move(self, d, maze):
        dx, dy = DIRS[d]
        tx = (self.cx // TILE_SIZE) + dx
        ty = (self.cy // TILE_SIZE) + dy
        if tx < 0 or tx >= WIDTH: return True
        if ty < 0 or ty >= HEIGHT: return False
        char = maze[ty][tx]
        if char == '-':
            return self.state in ('IN_HOUSE', 'LEAVING')
        return char != '#'

    def get_target(self, game):
        if self.state == 'IN_HOUSE': return (9, 6)
        if self.state == 'LEAVING': return (9, 5)
        tx, ty = game.pacman.cx // TILE_SIZE, game.pacman.cy // TILE_SIZE
        if random.random() < max(0.0, 0.2 - game.level * 0.02):
            return (random.randint(0, WIDTH-1), random.randint(0, HEIGHT-1))
        if self.idx == 0: return (tx, ty)
        elif self.idx == 1:
            dx, dy = DIRS[game.pacman.dir]
            return (tx + dx*4, ty + dy*4)
        elif self.idx == 2:
            dx, dy = DIRS[game.pacman.dir]
            px, py = tx + dx*2, ty + dy*2
            rx, ry = game.ghosts[0].cx // TILE_SIZE, game.ghosts[0].cy // TILE_SIZE
            return (px + (px - rx), py + (py - ry))
        else:
            gx, gy = self.cx // TILE_SIZE, self.cy // TILE_SIZE
            if abs(tx - gx) + abs(ty - gy) > 8: return (tx, ty)
            else: return (0, HEIGHT-1)

    def logic(self, game):
        if self.state == 'IN_HOUSE':
            if getattr(game, 'pacman_move_timer', 0) >= 150:
                self.timer += 1
                if self.timer > self.delay:
                    self.state = 'LEAVING'
                    self.dir = 'Up'
            return

        if self.state == 'SCARED':
            self.speed = SCARED_SPEED
        else:
            self.speed = self.base_speed

        if self.is_aligned():
            if self.state == 'LEAVING' and (self.cx // TILE_SIZE, self.cy // TILE_SIZE) == (9, 5):
                self.state = 'CHASE'

            valid = []
            for d in ['Up', 'Left', 'Down', 'Right']:
                if d == OPPOSITE[self.dir] and self.state != 'LEAVING': continue
                if self.can_move(d, game.maze): valid.append(d)

            if len(valid) == 0:
                self.dir = OPPOSITE[self.dir]
            elif self.state == 'SCARED':
                self.dir = random.choice(valid)
            else:
                target = self.get_target(game)
                best_d = valid[0]
                best_dist = 999999
                for d in valid:
                    dx, dy = DIRS[d]
                    nx, ny = (self.cx // TILE_SIZE) + dx, (self.cy // TILE_SIZE) + dy
                    dist = (nx - target[0])**2 + (ny - target[1])**2
                    if dist < best_dist:
                        best_dist = dist
                        best_d = d
                self.dir = best_d


class Game:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=WIDTH*TILE_SIZE, height=HEIGHT*TILE_SIZE+40, bg=C_BG)
        self.canvas.pack()

        self.score = 0
        self.high_score = cloud_backend.get_high_score() if cloud_backend else 0
        self.lives = 3
        self.level = 1
        
        self.difficulty = "MID"  
        self.map_idx = 0         
        
        self.dots = {} 
        self.powers = {}
        self.scared_timer = 0
        self.ghost_combo = 200
        
        self.timer_text = self.canvas.create_text(WIDTH*TILE_SIZE/2, HEIGHT*TILE_SIZE/2 + 20, fill="yellow", font=("Arial", 16))
        self.hud_id = self.canvas.create_text(10, HEIGHT*TILE_SIZE+20, fill="white", font=("Arial", 12), anchor="w")

        self.root.bind('<KeyPress>', self.key_press)
        
        self.show_menu()
        self.update()

    @property
    def maze(self):
        return MAZE_LAYOUTS[self.map_idx]

    def show_menu(self):
        self.state = 'MENU'
        self.canvas.delete("all")
        self.hud_id = self.canvas.create_text(10, HEIGHT*TILE_SIZE+20, fill="white", font=("Arial", 12), anchor="w")
        self.timer_text = self.canvas.create_text(WIDTH*TILE_SIZE/2, HEIGHT*TILE_SIZE/2 + 20, fill="yellow", font=("Arial", 16))
        
        menu_text = (
            "--- MAIN MENU ---\n\n"
            f"DIFFICULTY: {self.difficulty}\n"
            "(Press 1=EASY, 2=MID, 3=HARD)\n\n"
            f"MAP: Map {self.map_idx + 1}\n"
            "(Press 4=Map 1, 5=Map 2, 6=Map 3)\n\n"
            "PRESS SPACE TO START"
        )
        self.canvas.itemconfig(self.timer_text, text=menu_text, state="normal")

    def apply_difficulty(self):
        global SPEED
        if self.difficulty == "EASY":
            SPEED = 3
            g_speed = 2
        elif self.difficulty == "MID":
            SPEED = 4
            g_speed = 3
        else: 
            SPEED = 6
            g_speed = 4
            
        self.pacman.speed = SPEED
        for g in self.ghosts:
            g.base_speed = g_speed

    def init_game_objects(self):
        self.canvas.delete("all")
        self.draw_maze()
        self.hud_id = self.canvas.create_text(10, HEIGHT*TILE_SIZE+20, fill="white", font=("Arial", 12), anchor="w")
        self.timer_text = self.canvas.create_text(WIDTH*TILE_SIZE/2, HEIGHT*TILE_SIZE/2 + 20, fill="yellow", font=("Arial", 16))
        self.pacman = Pacman(self.canvas)
        self.ghosts = [Ghost(self.canvas, i, GHOST_SPEED) for i in range(4)]
        self.apply_difficulty()

    def draw_maze(self):
        self.canvas.delete("maze")
        for ty, row in enumerate(self.maze):
            for tx, char in enumerate(row):
                x1, y1 = tx * TILE_SIZE, ty * TILE_SIZE
                x2, y2 = x1 + TILE_SIZE, y1 + TILE_SIZE
                if char == '#':
                    self.canvas.create_rectangle(x1, y1, x2, y2, fill=C_WALL, outline="blue", tags="maze")
                elif char == '-':
                    self.canvas.create_line(x1, y1+TILE_SIZE//2, x2, y1+TILE_SIZE//2, fill="white", width=2, tags="maze")

    def reset_level(self):
        for i in self.dots.values(): self.canvas.delete(i)
        for i in self.powers.values(): self.canvas.delete(i)
        self.dots.clear()
        self.powers.clear()

        for ty, row in enumerate(self.maze):
            for tx, char in enumerate(row):
                cx, cy = tx * TILE_SIZE + 12, ty * TILE_SIZE + 12
                if char == '.':
                    self.dots[(tx, ty)] = self.canvas.create_oval(cx-3, cy-3, cx+3, cy+3, fill=C_DOT)
                elif char == 'o':
                    self.powers[(tx, ty)] = self.canvas.create_oval(cx-6, cy-6, cx+6, cy+6, fill=C_POWER)

        self.pacman.reset_pos()
        for g in self.ghosts: g.reset_pos()
        self.scared_timer = 0
        self.pacman_moved = False
        self.pacman_move_timer = 0

        self.state = 'READY'
        self.canvas.itemconfig(self.timer_text, text="READY!", state="normal")
        self.root.after(2000, self.start_play)

    def start_play(self):
        if self.state == 'READY':
            self.state = 'PLAY'
            self.canvas.itemconfig(self.timer_text, state="hidden")

    def key_press(self, e):
        k = e.keysym
        
        if self.state == 'MENU':
            if k == '1': self.difficulty = "EASY"; self.show_menu()
            elif k == '2': self.difficulty = "MID"; self.show_menu()
            elif k == '3': self.difficulty = "HARD"; self.show_menu()
            elif k == '4': self.map_idx = 0; self.show_menu()
            elif k == '5': self.map_idx = 1; self.show_menu()
            elif k == '6': self.map_idx = 2; self.show_menu()
            elif k == 'space':
                self.lives = 3
                self.score = 0
                self.level = 1
                self.init_game_objects()
                self.reset_level()
            return
            
        if k in ('Up', 'w', 'W'): getattr(self, 'pacman', None) and setattr(self.pacman, 'next_dir', 'Up')
        elif k in ('Down', 's', 'S'): getattr(self, 'pacman', None) and setattr(self.pacman, 'next_dir', 'Down')
        elif k in ('Left', 'a', 'A'): getattr(self, 'pacman', None) and setattr(self.pacman, 'next_dir', 'Left')
        elif k in ('Right', 'd', 'D'): getattr(self, 'pacman', None) and setattr(self.pacman, 'next_dir', 'Right')
        elif k in ('p', 'P') and self.state in ('PLAY', 'PAUSE'):
            self.state = 'PLAY' if self.state == 'PAUSE' else 'PAUSE'
            self.canvas.itemconfig(self.timer_text, text="PAUSED", state="normal" if self.state == 'PAUSE' else "hidden")
        elif k in ('m', 'M'):
            self.show_menu()
        elif self.state == 'ENTER_NAME':
            if k.isalpha() and len(k) == 1 and len(getattr(self, 'player_name', '')) < 5:
                self.player_name = getattr(self, 'player_name', '') + k.upper()
                fmt_name = " ".join(self.player_name.ljust(5, "_"))
                self.canvas.itemconfig(self.timer_text, text=f"GAME OVER!\nENTER NAME:\n{fmt_name}")
            elif k == 'BackSpace' and len(getattr(self, 'player_name', '')) > 0:
                self.player_name = self.player_name[:-1]
                fmt_name = " ".join(self.player_name.ljust(5, "_"))
                self.canvas.itemconfig(self.timer_text, text=f"GAME OVER!\nENTER NAME:\n{fmt_name}")
            elif k == 'Return' and len(getattr(self, 'player_name', '')) > 0:
                if cloud_backend:
                    cloud_backend.save_score_to_leaderboard(self.player_name, self.score)
                self.show_leaderboard()
        elif k == 'space':
            if self.state in ('OVER', 'LEADERBOARD'):
                self.show_menu()
            elif self.state == 'WIN':
                self.level += 1
                self.reset_level()
        elif k == 'Escape':
            self.root.destroy()

    def show_leaderboard(self):
        self.state = 'LEADERBOARD'
        self.canvas.create_rectangle(0, 0, WIDTH*TILE_SIZE, HEIGHT*TILE_SIZE+40, fill="black", tags="leaderboard")
        self.canvas.create_text(WIDTH*TILE_SIZE/2, 50, text="TOP 5 SCORES", fill="yellow", font=("Arial", 20, "bold"), tags="leaderboard")
        
        if cloud_backend:
            top_scores = cloud_backend.get_top_scores()
            y = 110
            for i, s in enumerate(top_scores):
                name = s.get('name', '???')
                score = s.get('score', 0)
                self.canvas.create_text(WIDTH*TILE_SIZE/2, y, text=f"{i+1}. {name} - {score}", fill="white", font=("Courier", 18, "bold"), tags="leaderboard")
                y += 40
        else:
            self.canvas.create_text(WIDTH*TILE_SIZE/2, 120, text="Cloud Backend Offline", fill="red", font=("Arial", 16), tags="leaderboard")
        
        self.canvas.create_text(WIDTH*TILE_SIZE/2, HEIGHT*TILE_SIZE - 20, text="PRESS SPACE TO RETURN TO MENU", fill="yellow", font=("Arial", 14), tags="leaderboard")

    def check_collisions(self):
        tx, ty = self.pacman.cx // TILE_SIZE, self.pacman.cy // TILE_SIZE
        if (tx, ty) in self.dots:
            self.canvas.delete(self.dots.pop((tx, ty)))
            self.score += 10
            play_sound_waka()
        if (tx, ty) in self.powers:
            self.canvas.delete(self.powers.pop((tx, ty)))
            self.score += 50
            play_sound_power_pill()
            self.scared_timer = max(200 - self.level * 20, 30)
            self.ghost_combo = 200
            for g in self.ghosts:
                if g.state in ('CHASE', 'SCARED'):
                    g.state = 'SCARED'
                    g.dir = OPPOSITE[g.dir]

        if self.score > self.high_score:
            self.high_score = self.score
            if cloud_backend:
                cloud_backend.save_high_score(self.score)

        if not self.dots and not self.powers:
            self.state = 'WIN'
            self.canvas.itemconfig(self.timer_text, text="LEVEL CLEARED! PRESS SPACE", state="normal")
            return

        for g in self.ghosts:
            dist = abs(self.pacman.cx - g.cx) + abs(self.pacman.cy - g.cy)
            if dist < TILE_SIZE: 
                if g.state == 'SCARED':
                    self.score += self.ghost_combo
                    self.ghost_combo *= 2
                    play_sound_ghost_eaten()
                    g.reset_pos()
                elif g.state != 'IN_HOUSE':
                    self.lives -= 1
                    if self.lives > 0:
                        self.state = 'READY'
                        self.canvas.itemconfig(self.timer_text, text="READY!", state="normal")
                        self.pacman.reset_pos()
                        for gh in self.ghosts: gh.reset_pos()
                        self.scared_timer = 0
                        self.pacman_moved = False
                        self.pacman_move_timer = 0
                        self.root.after(2000, self.start_play)
                    else:
                        play_sound_game_over()
                        if cloud_backend:
                            cloud_backend.save_high_score(self.high_score)
                            cloud_backend.save_game_log_to_storage(self.score, self.level, "ghost_collision")
                        if self.score > 0:
                            self.state = 'ENTER_NAME'
                            self.player_name = ""
                            self.canvas.itemconfig(self.timer_text, text="GAME OVER!\nENTER NAME:\n_ _ _ _ _", state="normal")
                        else:
                            self.state = 'OVER'
                            self.canvas.itemconfig(self.timer_text, text="GAME OVER! PRESS SPACE", state="normal")
                    return

    def update(self):
        if self.state == 'PLAY':
            self.pacman.move(self.maze)
            
            if self.pacman.dir != 'Stop' and not getattr(self, 'pacman_moved', False):
                self.pacman_moved = True
            
            if getattr(self, 'pacman_moved', False):
                self.pacman_move_timer += 1

            for g in self.ghosts:
                g.logic(self)
                g.move(self.maze)
                g.update_draw()
            self.check_collisions()

            if self.scared_timer > 0:
                self.scared_timer -= 1
                if self.scared_timer == 0:
                    for g in self.ghosts:
                        if g.state == 'SCARED': g.state = 'CHASE'

        if self.state not in ('MENU', 'LEADERBOARD', 'ENTER_NAME'):
            hud = f"Score: {self.score}  High: {self.high_score}  Lvl: {self.level}  Lives: {self.lives}"
            self.canvas.itemconfig(self.hud_id, text=hud)

        self.root.after(TICK_MS, self.update)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("PACMAN")
    app = Game(root)
    root.mainloop()
