import random
import copy
from src.constants import BOARD_SIZE

class AIEngine:
    def __init__(self, player_id, difficulty="Normal"):
        self.player_id = player_id # 2 (White)
        self.opponent_id = 3 - player_id
        self.difficulty = difficulty
        
        # Depth based on difficulty
        self.depth_map = {"Easy": 1, "Normal": 2, "Hard": 3}
        self.use_deep_learning = False # Toggle this when model is ready

    def set_difficulty(self, difficulty):
        self.difficulty = difficulty

    def set_deep_learning(self, enable):
        self.use_deep_learning = enable

    def get_move(self, game_logic):
        if self.use_deep_learning:
            return self.get_deep_learning_move(game_logic)
        
        # 1. Immediate win/block check (Priority 1)
        win_move = self.find_winning_move(game_logic, self.player_id)
        if win_move: return win_move
        block_move = self.find_winning_move(game_logic, self.opponent_id)
        if block_move: return block_move
        
        # ... existing minimax logic ...
        depth = self.depth_map.get(self.difficulty, 2)
        best_val, best_move = self.minimax(game_logic, depth, -float('inf'), float('inf'), True)
        
        if best_move:
            return best_move
        
        # Fallback to normal scoring if minimax fails or returns nothing
        moves = self.get_scored_moves(game_logic)
        return moves[0][1] if moves else None

    def get_deep_learning_move(self, game_logic):
        """
        Placeholder for Deep Learning model inference.
        Requires: import torch or import tensorflow
        Model should take game_logic.board as input and output (r, c).
        """
        print("Deep Learning model not loaded. Falling back to Minimax.")
        return self.get_move(game_logic)


    def minimax(self, game_logic, depth, alpha, beta, is_maximizing):
        # Base case: winner found or depth reached
        if game_logic.winner != 0 or depth == 0:
            return self.evaluate_board(game_logic), None
        
        # Get candidate moves (limit search space for performance)
        candidates = self.get_scored_moves(game_logic, limit=10)
        if not candidates: return 0, None
        
        best_move = None
        if is_maximizing:
            max_eval = -float('inf')
            for score, move in candidates:
                r, c = move
                game_logic.board[r][c] = self.player_id
                eval_val, _ = self.minimax(game_logic, depth - 1, alpha, beta, False)
                game_logic.board[r][c] = 0
                
                if eval_val > max_eval:
                    max_eval = eval_val
                    best_move = move
                alpha = max(alpha, eval_val)
                if beta <= alpha: break
            return max_eval, best_move
        else:
            min_eval = float('inf')
            for score, move in candidates:
                r, c = move
                game_logic.board[r][c] = self.opponent_id
                eval_val, _ = self.minimax(game_logic, depth - 1, alpha, beta, True)
                game_logic.board[r][c] = 0
                
                if eval_val < min_eval:
                    min_eval = eval_val
                    best_move = move
                beta = min(beta, eval_val)
                if beta <= alpha: break
            return min_eval, best_move

    def evaluate_board(self, game_logic):
        # Total board evaluation
        score = 0
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if game_logic.board[r][c] == self.player_id:
                    score += self.evaluate_point(game_logic, r, c, 1.0)
                elif game_logic.board[r][c] == self.opponent_id:
                    score -= self.evaluate_point(game_logic, r, c, 1.2)
        return score

    def get_scored_moves(self, game_logic, limit=None, attack_weight=1.2):
        scored_moves = []
        # Optimization: only check points near existing stones
        search_range = 1
        points_to_check = set()
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if game_logic.board[r][c] != 0:
                    for dr in range(-search_range, search_range + 1):
                        for dc in range(-search_range, search_range + 1):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE and game_logic.board[nr][nc] == 0:
                                points_to_check.add((nr, nc))
        
        if not points_to_check: # Empty board
            return [(0, (BOARD_SIZE//2, BOARD_SIZE//2))]

        for r, c in points_to_check:
            score = self.evaluate_point(game_logic, r, c, attack_weight)
            scored_moves.append((score, (r, c)))
        
        scored_moves.sort(key=lambda x: x[0], reverse=True)
        return scored_moves[:limit] if limit else scored_moves

    def find_winning_move(self, game_logic, player):
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if game_logic.board[r][c] == 0:
                    game_logic.board[r][c] = player
                    if game_logic.check_win(r, c):
                        game_logic.board[r][c] = 0
                        return (r, c)
                    game_logic.board[r][c] = 0
        return None

    def evaluate_point(self, game_logic, r, c, attack_weight=1.2):
        score = 0
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            # Note: evaluate_point assumes player at r,c is empty but we check line as if it were player
            score += self.check_line(game_logic, r, c, dr, dc, self.player_id) * attack_weight
            score += self.check_line(game_logic, r, c, dr, dc, self.opponent_id)
        return score

    def check_line(self, game_logic, r, c, dr, dc, player):
        count = 1
        open_ends = 0
        
        # Positive
        nr, nc = r + dr, c + dc
        while 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
            if game_logic.board[nr][nc] == player:
                count += 1
                nr += dr
                nc += dc
            elif game_logic.board[nr][nc] == 0:
                open_ends += 1
                break
            else:
                break
                
        # Negative
        nr, nc = r - dr, c - dc
        while 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
            if game_logic.board[nr][nc] == player:
                count += 1
                nr -= dr
                nc -= dc
            elif game_logic.board[nr][nc] == 0:
                open_ends += 1
                break
            else:
                break
        
        if count >= 5: return 100000
        if count == 4:
            if open_ends == 2: return 10000
            if open_ends == 1: return 1000
        if count == 3:
            if open_ends == 2: return 5000
            if open_ends == 1: return 100
        if count == 2:
            if open_ends == 2: return 50
            if open_ends == 1: return 10
        return count
