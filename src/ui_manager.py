import pygame
from src.constants import *

class UIManager:
    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.font = pygame.font.SysFont("malgungothic", 20)
        self.title_font = pygame.font.SysFont("malgungothic", 40, bold=True)
        self.btn_font = pygame.font.SysFont("malgungothic", 18)
        self.current_theme = "Classic"
        # Dynamic scaling factors
        self.cell_size = CELL_SIZE
        self.margin = MARGIN

    def update_size(self):
        """Update scaling based on current window size."""
        self.width, self.height = self.screen.get_size()
        # Board area should be square, leaving space for bottom buttons
        board_area_size = min(self.width, self.height - 80)
        self.cell_size = (board_area_size - MARGIN * 2) // (BOARD_SIZE - 1)
        # Center the board
        self.margin_x = (self.width - (self.cell_size * (BOARD_SIZE - 1))) // 2
        self.margin_y = (board_area_size - (self.cell_size * (BOARD_SIZE - 1))) // 2 + 20

    def set_theme(self, theme_name):
        if theme_name in THEMES:
            self.current_theme = theme_name

    def get_colors(self):
        return THEMES[self.current_theme]

    def draw_board(self):
        colors = self.get_colors()
        self.screen.fill(colors["board"])
        
        board_end_x = self.margin_x + (BOARD_SIZE - 1) * self.cell_size
        board_end_y = self.margin_y + (BOARD_SIZE - 1) * self.cell_size
        
        # Draw grid lines
        for i in range(BOARD_SIZE):
            # Horizontal lines
            pygame.draw.line(self.screen, colors["line"], 
                             (self.margin_x, self.margin_y + i * self.cell_size), 
                             (board_end_x, self.margin_y + i * self.cell_size), 1)
            # Vertical lines
            pygame.draw.line(self.screen, colors["line"], 
                             (self.margin_x + i * self.cell_size, self.margin_y), 
                             (self.margin_x + i * self.cell_size, board_end_y), 1)
            
        # Draw star points (scaled)
        star_points = [3, 7, 11]
        for r in star_points:
            for c in star_points:
                pygame.draw.circle(self.screen, colors["line"], 
                                   (self.margin_x + c * self.cell_size, self.margin_y + r * self.cell_size), 4)

    def draw_stones(self, board):
        colors = self.get_colors()
        radius = max(5, self.cell_size // 2 - 2)
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                pos = (self.margin_x + c * self.cell_size, self.margin_y + r * self.cell_size)
                if board[r][c] == 1:
                    pygame.draw.circle(self.screen, colors["stone_b"], pos, radius)
                elif board[r][c] == 2:
                    pygame.draw.circle(self.screen, colors["stone_w"], pos, radius)
                    pygame.draw.circle(self.screen, colors["line"], pos, radius, 1)

    def draw_last_move(self, last_move):
        if last_move:
            r, c = last_move
            pygame.draw.circle(self.screen, HIGHLIGHT, 
                               (self.margin_x + c * self.cell_size, self.margin_y + r * self.cell_size), 5)

    def draw_win_line(self, win_line):
        if win_line:
            radius = max(5, self.cell_size // 2 - 2)
            for r, c in win_line:
                pygame.draw.circle(self.screen, (0, 255, 0), 
                                   (self.margin_x + c * self.cell_size, self.margin_y + r * self.cell_size), radius, 3)

    def draw_button(self, rect, text, color=WHITE, text_color=BLACK):
        pygame.draw.rect(self.screen, color, rect)
        pygame.draw.rect(self.screen, BLACK, rect, 1)
        txt_surface = self.btn_font.render(text, True, text_color)
        self.screen.blit(txt_surface, (rect[0] + rect[2]//2 - txt_surface.get_width()//2, 
                                       rect[1] + rect[3]//2 - txt_surface.get_height()//2))

    def draw_game_info(self, turn_msg, winner_msg, timers, difficulty=None):
        # Top info bar
        pygame.draw.rect(self.screen, (240, 240, 240), (0, 0, self.width, 40))
        
        msg = winner_msg if winner_msg else turn_msg
        color = HIGHLIGHT if winner_msg else BLACK
        text = self.font.render(msg, True, color)
        self.screen.blit(text, (20, 10))
        
        # Display Timers
        t1, t2 = int(timers[1]), int(timers[2])
        timer_text = self.font.render(f"B: {t1//60:02}:{t1%60:02} | W: {t2//60:02}:{t2%60:02}", True, BLACK)
        self.screen.blit(timer_text, (self.width // 2 - timer_text.get_width() // 2, 10))
        
        if difficulty:
            diff_text = self.font.render(f"난이도: {difficulty}", True, (50, 50, 50))
            self.screen.blit(diff_text, (self.width - 20 - diff_text.get_width(), 10))

    def draw_main_menu(self):
        colors = self.get_colors()
        self.screen.fill(colors["board"])
        title = self.title_font.render("오목 (Gomoku)", True, colors["line"])
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 6))
        
        btn_width = 220
        btn_height = 45
        btn_x = self.width // 2 - btn_width // 2
        menu_y = self.height // 2 - 110
        
        rects = {
            "start": pygame.Rect(btn_x, menu_y, btn_width, btn_height),
            "online": pygame.Rect(btn_x, menu_y + 55, btn_width, btn_height),
            "load": pygame.Rect(btn_x, menu_y + 110, btn_width, btn_height),
            "settings": pygame.Rect(btn_x, menu_y + 165, btn_width, btn_height),
            "exit": pygame.Rect(btn_x, menu_y + 220, btn_width, btn_height)
        }
        
        self.draw_button(rects["start"], "새 게임")
        self.draw_button(rects["online"], "온라인 대결")
        self.draw_button(rects["load"], "이어 하기")
        self.draw_button(rects["settings"], "설정")
        self.draw_button(rects["exit"], "종료")
        return rects

    def draw_mode_select(self):
        colors = self.get_colors()
        self.screen.fill(colors["board"])
        title = self.font.render("모드 선택", True, colors["line"])
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 5))
        
        btn_width = 220
        btn_height = 50
        btn_x = self.width // 2 - btn_width // 2
        
        pvp_rect = pygame.Rect(btn_x, self.height // 3, btn_width, btn_height)
        pvc_rect = pygame.Rect(btn_x, self.height // 2, btn_width, btn_height)
        back_rect = pygame.Rect(btn_x, self.height - 100, btn_width, btn_height)
        
        self.draw_button(pvp_rect, "1 vs 1 (유저 대결)")
        self.draw_button(pvc_rect, "1 vs PC (AI 대결)")
        self.draw_button(back_rect, "뒤로가기")
        return {"PVP": pvp_rect, "PVC": pvc_rect, "back": back_rect}

    def draw_settings(self, bgm_vol, sfx_vol, win_rule="EXACT_5"):
        colors = self.get_colors()
        self.screen.fill(colors["board"])
        title = self.font.render("설정", True, colors["line"])
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 40))

        theme_title = self.btn_font.render("테마 선택", True, colors["line"])
        self.screen.blit(theme_title, (self.width // 2 - theme_title.get_width() // 2, 80))

        btn_width = 120
        btn_height = 35
        btn_x = self.width // 2 - btn_width // 2

        rects = {}
        for i, theme_name in enumerate(THEMES.keys()):
            rect = pygame.Rect(btn_x, 110 + i * 45, btn_width, btn_height)
            rects[f"theme_{theme_name}"] = rect
            color = (200, 200, 255) if theme_name == self.current_theme else WHITE
            self.draw_button(rect, theme_name, color)

        # --- Win Rule selection ---
        rule_y = 110 + len(THEMES) * 45 + 20
        rule_title = self.btn_font.render("승리 규칙", True, colors["line"])
        self.screen.blit(rule_title, (self.width // 2 - rule_title.get_width() // 2, rule_y))

        rule_btn_w = 160
        rule_y2 = rule_y + 26
        exact_rect = pygame.Rect(self.width // 2 - rule_btn_w - 6, rule_y2, rule_btn_w, btn_height)
        open_rect = pygame.Rect(self.width // 2 + 6, rule_y2, rule_btn_w, btn_height)
        exact_color = (200, 255, 200) if win_rule == "EXACT_5" else WHITE
        open_color = (200, 255, 200) if win_rule == "OPEN_5" else WHITE
        self.draw_button(exact_rect, "정확히 5목만", exact_color)
        self.draw_button(open_rect, "5목 이상 허용", open_color)
        rects["rule_exact"] = exact_rect
        rects["rule_open"] = open_rect

        vol_y = rule_y2 + btn_height + 30
        bgm_text = self.btn_font.render(f"BGM 볼륨: {int(bgm_vol*100)}%", True, colors["line"])
        self.screen.blit(bgm_text, (self.width // 4, vol_y))
        rects["bgm_down"] = pygame.Rect(self.width * 3 // 4 - 60, vol_y, 25, 25)
        rects["bgm_up"] = pygame.Rect(self.width * 3 // 4 - 25, vol_y, 25, 25)
        self.draw_button(rects["bgm_down"], "-")
        self.draw_button(rects["bgm_up"], "+")

        vol_y += 40
        sfx_text = self.btn_font.render(f"SFX 볼륨: {int(sfx_vol*100)}%", True, colors["line"])
        self.screen.blit(sfx_text, (self.width // 4, vol_y))
        rects["sfx_down"] = pygame.Rect(self.width * 3 // 4 - 60, vol_y, 25, 25)
        rects["sfx_up"] = pygame.Rect(self.width * 3 // 4 - 25, vol_y, 25, 25)
        self.draw_button(rects["sfx_down"], "-")
        self.draw_button(rects["sfx_up"], "+")

        back_rect = pygame.Rect(self.width // 2 - 50, self.height - 80, 100, 40)
        self.draw_button(back_rect, "뒤로가기")
        rects["back"] = back_rect
        return rects

    def draw_online_menu(self):
        colors = self.get_colors()
        self.screen.fill(colors["board"])
        title = self.font.render("온라인 대결", True, colors["line"])
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 80))
        
        btn_width = 200
        btn_height = 50
        btn_x = self.width // 2 - btn_width // 2
        server_rect = pygame.Rect(btn_x, 150, btn_width, btn_height)
        client_rect = pygame.Rect(btn_x, 220, btn_width, btn_height)
        back_rect = pygame.Rect(btn_x, self.height - 100, btn_width, btn_height)
        
        self.draw_button(server_rect, "방 만들기 (Server)")
        self.draw_button(client_rect, "참가하기 (Client)")
        self.draw_button(back_rect, "뒤로가기")
        return {"server": server_rect, "client": client_rect, "back": back_rect}

    def draw_waiting(self, ip_addr=None):
        colors = self.get_colors()
        self.screen.fill(colors["board"])
        text = self.font.render("상대방 접속 대기 중...", True, colors["line"])
        self.screen.blit(text, (self.width // 2 - text.get_width() // 2, self.height // 3))
        
        if ip_addr:
            ip_text = self.font.render(f"나의 IP: {ip_addr}", True, (50, 50, 255))
            self.screen.blit(ip_text, (self.width // 2 - ip_text.get_width() // 2, self.height // 2))
        
        back_rect = pygame.Rect(self.width // 2 - 50, self.height - 100, 100, 40)
        self.draw_button(back_rect, "취소")
        return back_rect

    def draw_ip_input(self, input_text):
        colors = self.get_colors()
        self.screen.fill(colors["board"])
        title = self.font.render("접속할 IP 주소 입력", True, colors["line"])
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 4))
        
        input_rect = pygame.Rect(self.width // 4, self.height // 2 - 25, self.width // 2, 50)
        pygame.draw.rect(self.screen, WHITE, input_rect)
        pygame.draw.rect(self.screen, BLACK, input_rect, 2)
        txt_surface = self.font.render(input_text + "|", True, BLACK)
        self.screen.blit(txt_surface, (input_rect.x + 10, input_rect.y + 10))
        
        btn_y = self.height // 2 + 60
        connect_btn = pygame.Rect(self.width // 2 - 110, btn_y, 100, 40)
        back_rect = pygame.Rect(self.width // 2 + 10, btn_y, 100, 40)
        
        self.draw_button(connect_btn, "접속하기", (200, 255, 200))
        self.draw_button(back_rect, "취소")
        return {"connect": connect_btn, "back": back_rect}

    def draw_diff_select(self):
        colors = self.get_colors()
        self.screen.fill(colors["board"])
        title = self.font.render("AI 난이도 선택", True, colors["line"])
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 8))
        
        btn_width = 200
        btn_height = 40
        btn_x = self.width // 2 - btn_width // 2
        y_start = self.height // 4
        
        easy_rect = pygame.Rect(btn_x, y_start, btn_width, btn_height)
        normal_rect = pygame.Rect(btn_x, y_start + 60, btn_width, btn_height)
        hard_rect = pygame.Rect(btn_x, y_start + 120, btn_width, btn_height)
        back_rect = pygame.Rect(btn_x, self.height - 100, btn_width, btn_height)
        
        self.draw_button(easy_rect, "쉬움 (Easy)", (200, 255, 200))
        self.draw_button(normal_rect, "보통 (Normal)", (255, 255, 200))
        self.draw_button(hard_rect, "어려움 (Hard)", (255, 200, 200))
        self.draw_button(back_rect, "취소")
        return {"Easy": easy_rect, "Normal": normal_rect, "Hard": hard_rect, "back": back_rect}
