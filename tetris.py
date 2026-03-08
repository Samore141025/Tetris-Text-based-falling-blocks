import curses
import random
import time
import os
import json
import locale

# Set locale for Unicode support
try:
    locale.setlocale(locale.LC_ALL, '')
except:
    pass

# =============================================================================
# GAME CONFIGURATION & CONSTANTS
# =============================================================================
BOARD_WIDTH = 10
BOARD_HEIGHT = 20
HIDDEN_ROWS = 2  # Spawn area
TOTAL_HEIGHT = BOARD_HEIGHT + HIDDEN_ROWS

# Visual Assets (Unicode)
BLOCK_CHAR = "██"
GHOST_CHAR = "░░"
EMPTY_CHAR = "  "
BORDER_UL = "╔"
BORDER_UR = "╗"
BORDER_LL = "╚"
BORDER_LR = "╝"
BORDER_H  = "═"
BORDER_V  = "║"

# SRS Wall Kick Data (Offset values: [x, y])
# 0: Spawning position, 1: 90 deg clockwise, 2: 180 deg, 3: 90 deg counter-clockwise
WALL_KICK_STANDARD = {
    '0->1': [(0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)],
    '1->0': [(0, 0), (1, 0), (1, -1), (0, 2), (1, 2)],
    '1->2': [(0, 0), (1, 0), (1, -1), (0, 2), (1, 2)],
    '2->1': [(0, 0), (-1, 0), (-1, 1), (0, -2), (-1, -2)],
    '2->3': [(0, 0), (1, 0), (1, 1), (0, -2), (1, -2)],
    '3->2': [(0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)],
    '3->0': [(0, 0), (-1, 0), (-1, -1), (0, 2), (-1, 2)],
    '0->3': [(0, 0), (1, 0), (1, 1), (0, -2), (1, -2)],
}

WALL_KICK_I = {
    '0->1': [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)],
    '1->0': [(0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)],
    '1->2': [(0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)],
    '2->1': [(0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)],
    '2->3': [(0, 0), (2, 0), (-1, 0), (2, 1), (-1, -2)],
    '3->2': [(0, 0), (-2, 0), (1, 0), (-2, -1), (1, 2)],
    '3->0': [(0, 0), (1, 0), (-2, 0), (1, -2), (-2, 1)],
    '0->3': [(0, 0), (-1, 0), (2, 0), (-1, 2), (2, -1)],
}

# Vibrant Color Palette
# Pairs 1-7: Classic, Pair 11-17: Neon variants
# Pair 8: Ghost, 9: Invert, 10: Dim, 20+: Level-specific gradients
TETROMINO_BASE = {
    'I': {'shape': [(0,1), (1,1), (2,1), (3,1)], 'color': 1},
    'O': {'shape': [(1,0), (2,0), (1,1), (2,1)], 'color': 2},
    'T': {'shape': [(1,0), (0,1), (1,1), (2,1)], 'color': 3},
    'S': {'shape': [(1,0), (2,0), (0,1), (1,1)], 'color': 4},
    'Z': {'shape': [(0,0), (1,0), (1,1), (2,1)], 'color': 5},
    'J': {'shape': [(0,0), (0,1), (1,1), (2,1)], 'color': 6},
    'L': {'shape': [(2,0), (0,1), (1,1), (2,1)], 'color': 7}
}

# Full Rotations (SRS)
TETROMINOES = {
    'I': {
        'rotations': [
            [(0,1), (1,1), (2,1), (3,1)], # 0
            [(2,0), (2,1), (2,2), (2,3)], # 1
            [(0,2), (1,2), (2,2), (3,2)], # 2
            [(1,0), (1,1), (1,2), (1,3)]  # 3
        ]
    },
    'O': {
        'rotations': [
            [(1,0), (2,0), (1,1), (2,1)],
            [(1,0), (2,0), (1,1), (2,1)],
            [(1,0), (2,0), (1,1), (2,1)],
            [(1,0), (2,0), (1,1), (2,1)]
        ]
    },
    'T': {
        'rotations': [
            [(1,0), (0,1), (1,1), (2,1)],
            [(1,0), (1,1), (2,1), (1,2)],
            [(0,1), (1,1), (2,1), (1,2)],
            [(1,0), (0,1), (1,1), (1,2)]
        ]
    },
    # Copying other rotations for stability...
    'S': { 'rotations': [[(1,0), (2,0), (0,1), (1,1)], [(1,0), (1,1), (2,1), (2,2)], [(1,1), (2,1), (0,2), (1,2)], [(0,0), (0,1), (1,1), (1,2)]] },
    'Z': { 'rotations': [[(0,0), (1,0), (1,1), (2,1)], [(2,0), (1,1), (2,1), (1,2)], [(0,1), (1,1), (1,2), (2,2)], [(1,0), (0,1), (1,1), (0,2)]] },
    'J': { 'rotations': [[(0,0), (0,1), (1,1), (2,1)], [(1,0), (2,0), (1,1), (1,2)], [(0,1), (1,1), (2,1), (2,2)], [(1,0), (1,1), (0,2), (1,2)]] },
    'L': { 'rotations': [[(2,0), (0,1), (1,1), (2,1)], [(1,0), (1,1), (1,2), (2,2)], [(0,1), (1,1), (2,1), (0,2)], [(0,0), (1,0), (1,1), (1,2)]] }
}

# =============================================================================
# LOGIC CLASSES
# =============================================================================

class Piece:
    def __init__(self, type_id, color_id=None):
        self.type = type_id
        self.rotation = 0
        self.x = BOARD_WIDTH // 2 - 2
        self.y = 0
        # If color_id is provided, use it (randomized), otherwise use classic
        self.color = color_id if color_id else (TETROMINO_BASE[type_id]['color'])
        
    def get_cells(self, x=None, y=None, rot=None):
        if x is None: x = self.x
        if y is None: y = self.y
        if rot is None: rot = self.rotation
        
        cells = []
        for dx, dy in TETROMINOES[self.type]['rotations'][rot]:
            cells.append((x + dx, y + dy))
        return cells

class TetrisEngine:
    def __init__(self):
        self.board = [[0 for _ in range(BOARD_WIDTH)] for _ in range(TOTAL_HEIGHT)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.bag = []
        self.current_piece = self.spawn_piece()
        self.next_piece = self.spawn_piece()
        self.hold_piece = None
        self.can_hold = True
        self.game_over = False
        self.paused = False
        self.highscore = self.load_highscore()
        
        # Timing constants (approximate frames/NES speed)
        self.fall_time = 0
        self.last_tick = time.time()
        
        # Stats
        self.combo = -1
        self.back_to_back = False
        
        self.cleared_lines_anim = [] # Store lines for animation
        self.anim_timer = 0

    def load_highscore(self):
        try:
            if os.path.exists("highscore.txt"):
                with open("highscore.txt", "r") as f:
                    return int(f.read().strip())
        except: pass
        return 0

    def save_highscore(self):
        if self.score > self.highscore:
            with open("highscore.txt", "w") as f:
                f.write(str(self.score))

    def spawn_piece(self):
        if not self.bag:
            self.bag = list(TETROMINOES.keys())
            random.shuffle(self.bag)
        type_id = self.bag.pop()
        # Randomize color from 1-7 for "interesting" mode, or alternate between classic and neon (11-17)
        color_pool = [1, 2, 3, 4, 5, 6, 7]
        # Occasionally use "neon" or random if level is high
        if self.level > 5: color_pool += [1,2,3,4,5,6,7] # Extra randomization weight
        return Piece(type_id, random.choice(color_pool))

    def check_collision(self, cells):
        for x, y in cells:
            if x < 0 or x >= BOARD_WIDTH or y >= TOTAL_HEIGHT:
                return True
            if y >= 0 and self.board[y][x] != 0:
                return True
        return False

    def get_ghost_y(self):
        gy = self.current_piece.y
        while not self.check_collision(self.current_piece.get_cells(y=gy + 1)):
            gy += 1
        return gy

    def rotate(self, clockwise=True):
        old_rot = self.current_piece.rotation
        new_rot = (old_rot + (1 if clockwise else -1)) % 4
        
        kick_key = f"{old_rot}->{new_rot}"
        kicks = WALL_KICK_I[kick_key] if self.current_piece.type == 'I' else WALL_KICK_STANDARD[kick_key]
        
        for dx, dy in kicks:
            # Note: SRS y-coordinates are inverted from our array logic
            new_cells = self.current_piece.get_cells(x=self.current_piece.x + dx, y=self.current_piece.y - dy, rot=new_rot)
            if not self.check_collision(new_cells):
                self.current_piece.x += dx
                self.current_piece.y -= dy
                self.current_piece.rotation = new_rot
                return True
        return False

    def lock_piece(self):
        cells = self.current_piece.get_cells()
        for x, y in cells:
            if 0 <= y < TOTAL_HEIGHT:
                self.board[y][x] = self.current_piece.color
            if y < HIDDEN_ROWS:
                self.game_over = True
        
        self.clear_lines()
        self.current_piece = self.next_piece
        self.next_piece = self.spawn_piece()
        self.can_hold = True
        
        if self.check_collision(self.current_piece.get_cells()):
            self.game_over = True

    def clear_lines(self):
        lines_to_clear = []
        for i in range(TOTAL_HEIGHT):
            if all(self.board[i]):
                lines_to_clear.append(i)
        
        num_lines = len(lines_to_clear)
        if num_lines > 0:
            # Animation trigger
            self.cleared_lines_anim = lines_to_clear
            self.anim_timer = 10 # 10 frames flash
            
            # Scoring (Classic NES / Guideline-ish)
            base_scores = {1: 40, 2: 100, 3: 300, 4: 1200}
            line_score = base_scores.get(num_lines, 0) * self.level
            
            # Combo & Back-to-back
            if num_lines == 4:
                if self.back_to_back: line_score = int(line_score * 1.5)
                self.back_to_back = True
            else:
                self.back_to_back = False
            
            self.combo += 1
            if self.combo > 0:
                line_score += self.combo * 50 * self.level
                
            self.score += line_score
            self.lines_cleared += num_lines
            
            # New board state
            for i in lines_to_clear:
                del self.board[i]
                self.board.insert(0, [0 for _ in range(BOARD_WIDTH)])
            
            # Level Progression
            new_level = (self.lines_cleared // 10) + 1
            if new_level > self.level:
                self.level = min(new_level, 29)
        else:
            self.combo = -1

    def hold(self):
        if not self.can_hold: return
        if self.hold_piece is None:
            self.hold_piece = self.current_piece.type
            self.current_piece = self.next_piece
            self.next_piece = self.spawn_piece()
        else:
            prev_hold = self.hold_piece
            self.hold_piece = self.current_piece.type
            self.current_piece = Piece(prev_hold)
        
        self.current_piece.x = BOARD_WIDTH // 2 - 2
        self.current_piece.y = 0
        self.can_hold = False

    def get_speed(self):
        # NES speed scaling (approximate seconds per frame)
        # 0: 0.8, 1: 0.71, ... 29: 0.016
        speeds = [
            0.8, 0.71, 0.63, 0.55, 0.46, 0.38, 0.3, 0.21, 0.13, 0.1, 
            0.08, 0.08, 0.08, 0.06, 0.06, 0.06, 0.05, 0.05, 0.05, 0.03
        ]
        if self.level < len(speeds): return speeds[self.level-1]
        return 0.016

    def update(self):
        if self.game_over or self.paused: 
            self.last_tick = time.time()
            return

        now = time.time()
        dt = now - self.last_tick
        self.last_tick = now
        
        self.fall_time += dt
        if self.fall_time >= self.get_speed():
            if not self.check_collision(self.current_piece.get_cells(y=self.current_piece.y + 1)):
                self.current_piece.y += 1
            else:
                self.lock_piece()
            self.fall_time = 0
        
        if self.anim_timer > 0:
            self.anim_timer -= 1

# =============================================================================
# CURSES UI
# =============================================================================

def draw_box(win, y, x, h, w, title=""):
    try:
        # Avoid redundant inner clearing in high-speed loop if erase() is used
        # We only draw the frame and the title
        win.addch(y, x, BORDER_UL)
        win.addch(y, x + w - 1, BORDER_UR)
        win.addch(y + h - 1, x, BORDER_LL)
        win.addch(y + h - 1, x + w - 1, BORDER_LR)
        
        for dx in range(1, w - 1):
            win.addch(y, x + dx, BORDER_H)
            win.addch(y + h - 1, x + dx, BORDER_H)
        for dy in range(1, h - 1):
            win.addch(y + dy, x, BORDER_V)
            win.addch(y + dy, x + w - 1, BORDER_V)
            
        if title:
            pos = x + (w - len(title)) // 2
            win.addstr(y, pos, title, curses.A_BOLD)
    except: pass

def main(stdscr):
    # Terminal Setup
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.timeout(16) # ~60fps
    
    # Initialize Color Pairs
    curses.start_color()
    curses.use_default_colors()
    
    # Vibrant UI Colors
    # Standard NES
    curses.init_pair(1, curses.COLOR_CYAN, -1)
    curses.init_pair(2, curses.COLOR_YELLOW, -1)
    curses.init_pair(3, curses.COLOR_MAGENTA, -1)
    curses.init_pair(4, curses.COLOR_GREEN, -1)
    curses.init_pair(5, curses.COLOR_RED, -1)
    curses.init_pair(6, curses.COLOR_BLUE, -1)
    
    # 256 Color Support for extra spice
    if curses.COLORS >= 256:
        curses.init_pair(7, 208, -1)  # Orange
        curses.init_pair(11, 51, -1)  # Hot Cyan
        curses.init_pair(12, 226, -1) # Bright Yellow
        curses.init_pair(13, 201, -1) # Hot Pink
        curses.init_pair(14, 46, -1)  # Lime
        curses.init_pair(15, 196, -1) # Bright Red
        curses.init_pair(16, 21, -1)  # Electric Blue
        curses.init_pair(17, 214, -1) # Gold
    else:
        curses.init_pair(7, curses.COLOR_YELLOW, -1)
        for i in range(11, 18): curses.init_pair(i, (i-10), -1)

    curses.init_pair(8, curses.COLOR_WHITE, -1) # Ghost
    curses.init_pair(9, curses.COLOR_BLACK, curses.COLOR_CYAN) # UI Invert
    curses.init_pair(10, curses.COLOR_BLACK, curses.COLOR_BLACK) # Empty

    game = TetrisEngine()
    last_size = None
    
    # Windows
    field_win = None
    stats_win = None
    
    # Safe & Wide ASCII Header
    HEADER = [
        "████████╗███████╗████████╗██████╗ ██╗███████╗",
        "╚══██╔══╝██╔════╝╚══██╔══╝██╔══██╗██║██╔════╝",
        "   ██║   █████╗     ██║   ██████╔╝██║███████╗",
        "   ██║   ██╔══╝     ██║   ██╔══██╗██║╚════██║",
        "   ██║   ███████╗   ██║   ██║  ██║██║███████║",
        "   ╚═╝   ╚══════╝   ╚═╝   ╚═╝  ╚═╝╚═╝╚══════╝"
    ]

    while True:
        sh, sw = stdscr.getmaxyx()
        
        # --- RESIZE & LAYOUT INITIALIZATION ---
        if (sh, sw) != last_size:
            stdscr.clear()
            last_size = (sh, sw)
            
            # Minimum required space for the new layout
            MIN_H, MIN_W = 28, 65
            if sh < MIN_H or sw < MIN_W:
                try: stdscr.addstr(sh//2, (sw-25)//2, f"ENLARGE TERMINAL ({MIN_W}x{MIN_H})", curses.A_BOLD)
                except: pass
                stdscr.refresh()
                time.sleep(0.1)
                continue

            # Calculate Center Layout Positions
            # Total UI Width ~ 22(field) + 2(gap) + 24(stats) = 48
            # Total UI Height ~ 22
            layout_w = 52
            layout_h = 22
            start_y = (sh - layout_h) // 2 + 2 # Offset for header
            start_x = (sw - layout_w) // 2
            
            # Draw Main Header (Centered)
            for i, line in enumerate(HEADER):
                try: stdscr.addstr(1 + i, (sw - len(line)) // 2, line, curses.color_pair(1) | curses.A_BOLD)
                except: pass

            # --- RENDER STATIC BOXES ---
            # Playfield Box (Left)
            draw_box(stdscr, start_y, start_x, BOARD_HEIGHT + 2, BOARD_WIDTH * 2 + 2, " PLAYFIELD ")
            
            # Stats/Next/Hold Box (Right) - Nested logic replaced by one big sidebar
            side_x = start_x + (BOARD_WIDTH * 2 + 2) + 2
            draw_box(stdscr, start_y, side_x, BOARD_HEIGHT + 2, 24, " SYSTEMS ")

            # --- INITIALIZE SUBWINDOWS ---
            # Field: 20 rows x 20 cols (standard 10x2)
            field_win = curses.newwin(BOARD_HEIGHT, BOARD_WIDTH * 2, start_y + 1, start_x + 1)
            # Stats: 20 rows x 22 cols
            stats_win = curses.newwin(BOARD_HEIGHT, 22, start_y + 1, side_x + 1)
            
            field_win.nodelay(True)
            stats_win.nodelay(True)
            
            stdscr.refresh()

        if sh < 28 or sw < 65: continue

        # --- INPUT & LOGIC ---
        key = stdscr.getch()
        if key == ord('q') or key == 27: break
        if key == ord('p'): game.paused = not game.paused
        if key == ord('r'): 
            game = TetrisEngine()
            stdscr.clear()
            last_size = None
            continue
        
        if not game.paused and not game.game_over:
            if key in [ord('a'), curses.KEY_LEFT]:
                if not game.check_collision(game.current_piece.get_cells(x=game.current_piece.x - 1)):
                    game.current_piece.x -= 1
            elif key in [ord('d'), curses.KEY_RIGHT]:
                if not game.check_collision(game.current_piece.get_cells(x=game.current_piece.x + 1)):
                    game.current_piece.x += 1
            elif key in [ord('w'), curses.KEY_UP, ord('x')]:
                game.rotate(key != ord('x'))
            elif key in [ord('s'), curses.KEY_DOWN]:
                if not game.check_collision(game.current_piece.get_cells(y=game.current_piece.y + 1)):
                    game.current_piece.y += 1
                    game.score += 1
            elif key == ord(' '):
                # Hard Drop
                dist = game.get_ghost_y() - game.current_piece.y
                game.score += dist * 2
                game.current_piece.y = game.get_ghost_y()
                game.lock_piece()
            elif key == ord('c'):
                game.hold()

        game.update()

        # --- DYNAMIC RENDERING (No Flicker) ---
        field_win.erase()
        stats_win.erase()

        # 1. Render Playfield Content inside field_win
        for y in range(HIDDEN_ROWS, TOTAL_HEIGHT):
            is_clearing = (y in game.cleared_lines_anim and game.anim_timer > 0)
            target_y = y - HIDDEN_ROWS
            for x in range(BOARD_WIDTH):
                try:
                    val = game.board[y][x]
                    if is_clearing:
                        field_win.addstr(target_y, x * 2, "▒▒", curses.color_pair(8) if game.anim_timer % 2 == 0 else 0)
                    elif val != 0:
                        field_win.attron(curses.color_pair(val))
                        field_win.addstr(target_y, x * 2, BLOCK_CHAR)
                        field_win.attroff(curses.color_pair(val))
                except: pass

        # 2. Render Ghost & Current Piece
        if not game.game_over and not game.paused:
            # Ghost
            gy = game.get_ghost_y()
            for x, y in game.current_piece.get_cells(y=gy):
                ry = y - HIDDEN_ROWS
                rx = x * 2
                if 0 <= ry < BOARD_HEIGHT and 0 <= rx < BOARD_WIDTH * 2 - 1:
                    try: field_win.addstr(ry, rx, GHOST_CHAR, curses.color_pair(8) | curses.A_DIM)
                    except: pass
            
            # Current
            for x, y in game.current_piece.get_cells():
                ry = y - HIDDEN_ROWS
                rx = x * 2
                if 0 <= ry < BOARD_HEIGHT and 0 <= rx < BOARD_WIDTH * 2 - 1:
                    try:
                        field_win.attron(curses.color_pair(game.current_piece.color))
                        field_win.addstr(ry, rx, BLOCK_CHAR)
                        field_win.attroff(curses.color_pair(game.current_piece.color))
                    except: pass

        # --- STATS RENDERING ---
        try:
            # Stats (Top of Sidebar)
            stats_win.addstr(0, 1, "SCORE:", curses.A_DIM)
            stats_win.addstr(1, 1, f"{game.score:08d}", curses.color_pair(9) | curses.A_BOLD)
            
            stats_win.addstr(3, 1, f"LINES: {game.lines_cleared:03d}")
            stats_win.addstr(4, 1, f"LEVEL: {game.level:02d}")
            
            # Progress Bar
            progress = game.lines_cleared % 10
            bar = "█" * progress + "░" * (10 - progress)
            stats_win.addstr(6, 1, f"PROGRESS: [{bar}]", curses.color_pair(3))

            # NEXT PIECE (Middle)
            stats_win.addstr(8, 1, "NEXT PIECE:", curses.A_DIM)
            next_t = game.next_piece.type
            # Reset area
            for r in range(9, 13): stats_win.addstr(r, 1, "            ")
            for dx, dy in TETROMINOES[next_t]['rotations'][0]:
                try:
                    stats_win.attron(curses.color_pair(game.next_piece.color))
                    stats_win.addstr(9 + dy, 4 + dx * 2, BLOCK_CHAR)
                    stats_win.attroff(curses.color_pair(game.next_piece.color))
                except: pass

            # HOLD PIECE (Bottom)
            stats_win.addstr(14, 1, "HOLD PIECE:", curses.A_DIM)
            if game.hold_piece:
                for dx, dy in TETROMINOES[game.hold_piece]['rotations'][0]:
                    try:
                        stats_win.attron(curses.color_pair(TETROMINO_BASE[game.hold_piece]['color']))
                        stats_win.addstr(15 + dy, 4 + dx * 2, BLOCK_CHAR)
                        stats_win.attroff(curses.color_pair(TETROMINO_BASE[game.hold_piece]['color']))
                    except: pass
            else:
                stats_win.addstr(15, 4, "(NONE)", curses.A_DIM)

            # High Score
            stats_win.addstr(18, 1, f"BEST: {game.highscore:08d}", curses.A_REVERSE | curses.A_DIM)
            
            if game.combo > 0:
                stats_win.addstr(19, 1, f" COMBO x{game.combo + 1} ", curses.color_pair(4) | curses.A_BOLD)

        except: pass

        # --- FIELD OVERLAYS ---
        try:
            if game.game_over:
                game.save_highscore()
                # Center Overlay in field_win (20x20)
                field_win.attron(curses.color_pair(5) | curses.A_BOLD)
                field_win.addstr(9, 3, " ║ GAME OVER ║ ", curses.A_REVERSE)
                field_win.addstr(10, 5, " PRESS 'R' ", curses.A_DIM)
                field_win.attroff(curses.color_pair(5) | curses.A_BOLD)
            elif game.paused:
                field_win.addstr(9, 6, "║ PAUSED ║", curses.A_REVERSE | curses.A_BOLD | curses.color_pair(2))
        except: pass

        # Batch refresh for zero flicker
        field_win.noutrefresh()
        stats_win.noutrefresh()
        curses.doupdate()

if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
