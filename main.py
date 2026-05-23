import pygame
import sys
import os

# Robust path handling for both source and frozen (PyInstaller) environments
if getattr(sys, 'frozen', False):
    # If running in a PyInstaller bundle
    basedir = sys._MEIPASS
else:
    # If running from source
    basedir = os.path.dirname(os.path.abspath(__file__))

# Add the base directory to sys.path to ensure 'src' package is found
if basedir not in sys.path:
    sys.path.insert(0, basedir)

# Now we can import from src
try:
    from src.constants import *
    from src.ui_manager import UIManager
    from src.game_logic import GameLogic
    from src.sound_manager import SoundManager
    from src.ai_engine import AIEngine
    from src.network_manager import NetworkManager
except ImportError as e:
    print(f"Error importing modules: {e}")
    print(f"sys.path: {sys.path}")
    print(f"basedir: {basedir}")
    sys.exit(1)

def main():
    pygame.init()
    # Enable Resizable window
    screen = pygame.display.set_mode((WINDOW_SIZE, WINDOW_SIZE + 60), pygame.RESIZABLE)
    pygame.display.set_caption("오목 (Gomoku) - Advanced")
    clock = pygame.time.Clock()

    ui = UIManager(screen)
    game = GameLogic()
    sound = SoundManager()
    ai = AIEngine(2)
    net = NetworkManager()
    
    state = "MAIN_MENU"
    mode = "PVP"
    difficulty = "Normal"
    stats_saved = False
    my_player_id = 1
    ip_input = ""
    my_local_ip = ""
    
    sound.play_bgm()

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        ui.update_size() # Recalculate UI scaling based on current window
        
        # Tension BGM Control
        if state == "PLAYING" and game.winner == 0:
            if game.is_tension_situation(): sound.play_bgm(tension=True)
            else: sound.play_bgm(tension=False)
        else:
            sound.play_bgm(tension=False)

        if state == "PLAYING" and game.winner == 0:
            game.update_timer(dt)

        if mode == "ONLINE" and net.connected:
            while net.received_data:
                data = net.received_data.pop(0)
                if data["type"] == "move":
                    r, c = data["pos"]
                    if game.place_stone(r, c): sound.play_stone_sfx()
                elif data["type"] == "undo": game.undo()
                elif data["type"] == "reset": game.reset(); state = "MAIN_MENU"; net.disconnect()

        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                net.disconnect(); running = False; break
            
            if event.type == pygame.VIDEORESIZE:
                screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
                ui.screen = screen
                ui.update_size()

            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = event.pos
                state_changed = False
                
                # Dynamic Button positions
                btn_y = ui.height - 50
                undo_btn = pygame.Rect(20, btn_y, 90, 40)
                save_btn = pygame.Rect(120, btn_y, 90, 40)
                reset_btn = pygame.Rect(ui.width - 110, btn_y, 90, 40)
                
                if state == "MAIN_MENU":
                    rects = ui.draw_main_menu()
                    if rects["start"].collidepoint(x, y): state = "MODE_SELECT"; state_changed = True
                    elif rects["online"].collidepoint(x, y): state = "ONLINE_MENU"; state_changed = True
                    elif rects["load"].collidepoint(x, y):
                        if game.load_game(): state = "PLAYING"; mode = "PVP"; stats_saved = False; state_changed = True
                    elif rects["settings"].collidepoint(x, y): state = "SETTINGS"; state_changed = True
                    elif rects["exit"].collidepoint(x, y): running = False; break
                
                elif state == "MODE_SELECT":
                    rects = ui.draw_mode_select()
                    if rects["PVP"].collidepoint(x, y):
                        mode = "PVP"; state = "PLAYING"; game.reset(); stats_saved = False; state_changed = True
                    elif rects["PVC"].collidepoint(x, y):
                        state = "DIFF_SELECT"; state_changed = True
                    elif rects["back"].collidepoint(x, y):
                        state = "MAIN_MENU"; state_changed = True
                
                elif state == "DIFF_SELECT":
                    rects = ui.draw_diff_select()
                    for diff_name, rect in rects.items():
                        if rect.collidepoint(x, y):
                            if diff_name == "back": state = "MODE_SELECT"
                            else:
                                difficulty = diff_name; mode = "PVC"; ai.set_difficulty(difficulty)
                                game.reset(); stats_saved = False; state = "PLAYING"
                            state_changed = True; break

                elif state == "ONLINE_MENU":
                    rects = ui.draw_online_menu()
                    if rects["server"].collidepoint(x, y):
                        if net.start_server(): state = "WAITING_CONN"; my_local_ip = net.get_local_ip(); my_player_id = 1; state_changed = True
                    elif rects["client"].collidepoint(x, y):
                        state = "IP_INPUT"; ip_input = ""; state_changed = True
                    elif rects["back"].collidepoint(x, y): state = "MAIN_MENU"; state_changed = True

                elif state == "IP_INPUT":
                    rects = ui.draw_ip_input(ip_input)
                    if rects["connect"].collidepoint(x, y):
                        if net.connect_to_server(ip_input):
                            state = "PLAYING"; mode = "ONLINE"; my_player_id = 2; game.reset(); state_changed = True
                    elif rects["back"].collidepoint(x, y): state = "ONLINE_MENU"; state_changed = True

                elif state == "WAITING_CONN":
                    back_rect = ui.draw_waiting(my_local_ip)
                    if back_rect.collidepoint(x, y): net.disconnect(); state = "ONLINE_MENU"; state_changed = True

                elif state == "SETTINGS":
                    rects = ui.draw_settings(sound.bgm_volume, sound.sfx_volume, game.win_rule)
                    for key, rect in rects.items():
                        if rect.collidepoint(x, y):
                            if key.startswith("theme_"): ui.set_theme(key.replace("theme_", ""))
                            elif key == "bgm_up": sound.set_bgm_volume(sound.bgm_volume + 0.1)
                            elif key == "bgm_down": sound.set_bgm_volume(sound.bgm_volume - 0.1)
                            elif key == "sfx_up": sound.set_sfx_volume(sound.sfx_volume + 0.1)
                            elif key == "sfx_down": sound.set_sfx_volume(sound.sfx_volume - 0.1)
                            elif key == "rule_exact": game.set_win_rule("EXACT_5")
                            elif key == "rule_open": game.set_win_rule("OPEN_5")
                            elif key == "back": state = "MAIN_MENU"
                            state_changed = True; break

                elif state == "PLAYING":
                    if undo_btn.collidepoint(x, y):
                        if mode == "ONLINE":
                            if game.undo(): net.send_data({"type": "undo"})
                        else:
                            game.undo()
                            if mode == "PVC": game.undo()
                        stats_saved = False; continue
                    if save_btn.collidepoint(x, y):
                        if mode != "ONLINE": game.save_game()
                        continue
                    if reset_btn.collidepoint(x, y):
                        if mode == "ONLINE": net.send_data({"type": "reset"})
                        net.disconnect(); state = "MAIN_MENU"; state_changed = True; continue

                    if game.winner == 0:
                        is_my_turn = (mode != "ONLINE") or (game.current_player == my_player_id)
                        if is_my_turn and (mode == "PVP" or mode == "ONLINE" or (mode == "PVC" and game.current_player == 1)):
                            # Scaled coordinate conversion
                            c = round((x - ui.margin_x) / ui.cell_size)
                            r = round((y - ui.margin_y) / ui.cell_size)
                            if 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE:
                                if game.place_stone(r, c):
                                    sound.play_stone_sfx()
                                    if mode == "ONLINE": net.send_data({"type": "move", "pos": (r, c)})
                
                if state_changed: break

            if event.type == pygame.KEYDOWN:
                if state == "IP_INPUT":
                    if event.key == pygame.K_BACKSPACE: ip_input = ip_input[:-1]
                    elif event.key == pygame.K_RETURN:
                        if net.connect_to_server(ip_input): state = "PLAYING"; mode = "ONLINE"; my_player_id = 2; game.reset()
                    else: ip_input += event.unicode
                elif event.key == pygame.K_ESCAPE: net.disconnect(); state = "MAIN_MENU"

        # Logic & Rendering
        if state == "MAIN_MENU": ui.draw_main_menu()
        elif state == "ONLINE_MENU": ui.draw_online_menu()
        elif state == "IP_INPUT": ui.draw_ip_input(ip_input)
        elif state == "WAITING_CONN":
            ui.draw_waiting(my_local_ip)
            if net.is_server and not net.connected:
                if net.accept_connection(): state = "PLAYING"; mode = "ONLINE"; game.reset()
        elif state == "SETTINGS": ui.draw_settings(sound.bgm_volume, sound.sfx_volume, game.win_rule)
        elif state == "MODE_SELECT": ui.draw_mode_select()
        elif state == "DIFF_SELECT": ui.draw_diff_select()
        elif state == "PLAYING":
            if mode == "PVC" and game.current_player == 2 and game.winner == 0:
                ui.draw_board(); ui.draw_stones(game.board); ui.draw_last_move(game.last_move)
                ui.draw_game_info("PC 생각 중...", None, game.timers, difficulty)
                pygame.display.flip()
                pygame.time.delay(200)
                move = ai.get_move(game)
                if move: game.place_stone(move[0], move[1]); sound.play_stone_sfx()

            ui.draw_board(); ui.draw_stones(game.board); ui.draw_last_move(game.last_move)
            if game.winner != 0:
                ui.draw_win_line(game.win_line)
                if not stats_saved and mode != "ONLINE": game.save_stats(game.winner, mode); stats_saved = True
            
            turn_msg = "흑의 차례" if game.current_player == 1 else "백의 차례"
            if mode == "PVC" and game.current_player == 2: turn_msg = "PC 생각 중..."
            if mode == "ONLINE": turn_msg += " (내 차례)" if game.current_player == my_player_id else " (상대방 차례)"
            
            winner_msg = None
            if game.winner != 0:
                if game.timers[1] <= 0: winner_msg = "흑 시간 초과! 백 승리!"
                elif game.timers[2] <= 0: winner_msg = "백 시간 초과! 흑 승리!"
                else: winner_msg = "흑 승리!" if game.winner == 1 else "백 승리!" if game.winner == 2 else "무승부!"
            
            ui.draw_game_info(turn_msg, winner_msg, game.timers, difficulty if mode == "PVC" else None)
            
            # Draw persistent bottom buttons with dynamic positioning
            btn_y = ui.height - 50
            ui.draw_button(pygame.Rect(20, btn_y, 90, 40), "무르기", (220, 220, 220))
            ui.draw_button(pygame.Rect(120, btn_y, 90, 40), "저장하기", (220, 220, 220))
            ui.draw_button(pygame.Rect(ui.width - 110, btn_y, 90, 40), "메인으로", (220, 220, 220))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
