from src.constants import BOARD_SIZE
import json
import os

class GameLogic:
    # Win rule options:
    #   "EXACT_5": 정확히 5목 일 때만 승리 (장목/오버라인은 승리 아님 — 렌주 표준에 가까움)
    #   "OPEN_5" : 5목 이상이면 승리 (장목도 승리로 인정)
    WIN_RULE_EXACT = "EXACT_5"
    WIN_RULE_OPEN = "OPEN_5"

    def __init__(self):
        self.board = [[0 for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.current_player = 1 # 1: Black, 2: White
        self.last_move = None
        self.winner = 0 # 0: Playing, 1: Black wins, 2: White wins, 3: Draw
        self.history = [] # To store (row, col, player) for Undo
        self.timers = {1: 300.0, 2: 300.0} # 5 minutes each in seconds
        self.win_line = [] # To store coordinates of winning stones
        self.win_rule = GameLogic.WIN_RULE_EXACT

    def update_timer(self, dt):
        if self.winner == 0:
            self.timers[self.current_player] -= dt
            if self.timers[self.current_player] <= 0:
                self.timers[self.current_player] = 0
                self.winner = 3 - self.current_player
                return True
        return False

    def place_stone(self, r, c):
        if self.board[r][c] == 0 and self.winner == 0:
            # Renju forbidden moves apply only in EXACT_5 mode (standard Renju).
            # OPEN_5 (free-style) allows overline / 3-3 / 4-4 for both players.
            if self.current_player == 1 and self.win_rule == GameLogic.WIN_RULE_EXACT:
                forbidden_type = self.check_forbidden(r, c)
                if forbidden_type:
                    print(f"Forbidden move: {forbidden_type}")
                    return False

            self.board[r][c] = self.current_player
            self.last_move = (r, c)
            self.history.append((r, c, self.current_player))
            
            if self.check_win(r, c):
                self.winner = self.current_player
            elif self.is_board_full():
                self.winner = 3
            else:
                self.current_player = 3 - self.current_player
            return True
        return False

    def undo(self):
        if not self.history or self.winner != 0: return False
        r, c, p = self.history.pop()
        self.board[r][c] = 0
        if self.history:
            self.last_move = (self.history[-1][0], self.history[-1][1])
            self.current_player = 3 - self.history[-1][2]
        else:
            self.last_move = None
            self.current_player = 1
        return True

    def check_win(self, r, c):
        player = self.board[r][c]
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            count = 1
            win_stones = [(r, c)]
            nr, nc = r + dr, c + dc
            while 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == player:
                count += 1; win_stones.append((nr, nc)); nr += dr; nc += dc
            nr, nc = r - dr, c - dc
            while 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == player:
                count += 1; win_stones.append((nr, nc)); nr -= dr; nc -= dc

            if self.win_rule == GameLogic.WIN_RULE_EXACT:
                if count == 5: self.win_line = win_stones; return True
            else:  # WIN_RULE_OPEN
                if count >= 5: self.win_line = win_stones; return True
        return False

    def set_win_rule(self, rule):
        if rule in (GameLogic.WIN_RULE_EXACT, GameLogic.WIN_RULE_OPEN):
            self.win_rule = rule

    def check_forbidden(self, r, c):
        # 0. Priority Rule: If making a Five, it's NOT forbidden
        self.board[r][c] = 1
        is_five = self._is_exact_five(r, c)
        self.board[r][c] = 0
        if is_five: return None

        # 1. Overline (6+)
        if self._is_overline(r, c): return "Overline"

        # 2. 4-4 Rule
        fours = self._count_fours(r, c)
        if fours >= 2: return "4-4"

        # 3. 3-3 Rule
        threes = self._count_threes(r, c)
        if threes >= 2: return "3-3"

        return None

    def _is_exact_five(self, r, c):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            if self._count_continuous(r, c, dr, dc, 1) == 5: return True
        return False

    def _is_overline(self, r, c):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            if self._count_continuous(r, c, dr, dc, 1) > 5: return True
        return False

    def _count_continuous(self, r, c, dr, dc, p):
        count = 1
        nr, nc = r + dr, c + dc
        while 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == p:
            count += 1; nr += dr; nc += dc
        nr, nc = r - dr, c - dc
        while 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == p:
            count += 1; nr -= dr; nc -= dc
        return count

    def _count_fours(self, r, c):
        self.board[r][c] = 1
        unique_fours = set()
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            for start in range(-4, 1):
                window = []
                for i in range(5):
                    nr, nc = r + (start + i) * dr, c + (start + i) * dc
                    if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE: window.append((nr, nc))
                    else: break
                if len(window) < 5: continue
                stones = [p for p in window if self.board[p[0]][p[1]] == 1]
                empty = [p for p in window if self.board[p[0]][p[1]] == 0]
                if len(stones) == 4 and len(empty) == 1:
                    er, ec = empty[0]
                    self.board[er][ec] = 1
                    if self._is_exact_five(er, ec): unique_fours.add(frozenset(stones))
                    self.board[er][ec] = 0
        self.board[r][c] = 0
        return len(unique_fours)

    def _count_threes(self, r, c):
        self.board[r][c] = 1
        threes_count = 0
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            if self._is_open_three(r, c, dr, dc): threes_count += 1
        self.board[r][c] = 0
        return threes_count

    def _is_open_three(self, r, c, dr, dc):
        for start in range(-5, 1):
            window = []
            for i in range(6):
                nr, nc = r + (start + i) * dr, c + (start + i) * dc
                if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE: window.append((nr, nc))
                else: break
            if len(window) < 6: continue
            stones = [p for p in window if self.board[p[0]][p[1]] == 1]
            empty = [p for p in window if self.board[p[0]][p[1]] == 0]
            if len(stones) == 3 and len(empty) == 3:
                for er, ec in empty:
                    self.board[er][ec] = 1
                    if self._is_open_four(er, ec, dr, dc):
                        self.board[er][ec] = 0; return True
                    self.board[er][ec] = 0
        return False

    def _is_open_four(self, r, c, dr, dc):
        if self._count_continuous(r, c, dr, dc, 1) != 4: return False
        win_points = 0
        for start in range(-4, 2):
            nr, nc = r + start * dr, c + start * dc
            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and self.board[nr][nc] == 0:
                self.board[nr][nc] = 1
                if self._is_exact_five(nr, nc): win_points += 1
                self.board[nr][nc] = 0
        return win_points >= 2

    def save_game(self, filename="savegame.json"):
        data = {"history": self.history, "timers": self.timers, "current_player": self.current_player}
        with open(filename, "w") as f: json.dump(data, f)
        return True

    def load_game(self, filename="savegame.json"):
        if not os.path.exists(filename): return False
        with open(filename, "r") as f: data = json.load(f)
        self.reset(); self.timers = {int(k): v for k, v in data["timers"].items()}
        for r, c, p in data["history"]:
            self.board[r][c] = p; self.history.append((r, c, p)); self.last_move = (r, c)
        self.current_player = data["current_player"]; return True

    def save_stats(self, winner, mode):
        stats_file = "stats.json"
        stats = {"PVP": {"1": 0, "2": 0}, "PVC": {"1": 0, "2": 0}}
        if os.path.exists(stats_file):
            with open(stats_file, "r") as f: stats = json.load(f)
        if str(winner) in stats[mode]: stats[mode][str(winner)] += 1
        with open(stats_file, "w") as f: json.dump(stats, f)

    def is_board_full(self):
        for row in self.board:
            if 0 in row: return False
        return True

    def is_tension_situation(self):
        """Returns True if any player has an immediate winning threat (e.g., 4 in a row)."""
        if self.winner != 0: return False

        # We look for a move that could win in the next turn for either player
        for p in [1, 2]:
            for r in range(BOARD_SIZE):
                for c in range(BOARD_SIZE):
                    if self.board[r][c] == 0:
                        # Temporary place stone to check win
                        self.board[r][c] = p
                        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
                        for dr, dc in directions:
                            if self._count_continuous(r, c, dr, dc, p) == 5:
                                self.board[r][c] = 0
                                return True
                        self.board[r][c] = 0
        return False

    def reset(self):
        prev_rule = getattr(self, "win_rule", GameLogic.WIN_RULE_EXACT)
        self.__init__()
        self.win_rule = prev_rule
