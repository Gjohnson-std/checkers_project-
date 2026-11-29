
from functools import lru_cache

import pygame
pygame.init()
pygame.mixer.init()

from config import WIDTH, HEIGHT 
# --------------------------------------------------
# Window configuration
# --------------------------------------------------

gameDisplay = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Troubleshooters: Checkers Game")


from config import (
    WIDTH,
    HEIGHT,
    BOARD_SIZE,
    board_y,
    TAN_COLOR,
    BLACK_COLOR,
    WHITE_COLOR,
    SQUARE_SIZE,
    board_x,
    board_y,
    font,
    title_font,
    ui_font,
    field_font,
    status_font,
    BUILD_VER,
    bg,
    back_button,
    settings_button
)


import navigate
import sessions as session_state

from board import (
    BOARD,
    BoardState,
    create_board,
    create_all_pieces,
    MoveLogPanel,
    GameOverPanel
)


from home import (
    handle_home,
    title_bg,
    title_img,
    login_img,
    settings_img,
    exit_img,
    title_rect,
    login_rect,
    settings_rect,
    exit_rect,
)

from login import (
    handle_login,
    username_field,
    password_field,
    submit_button,
)

from select_session import (
    handle_session_click,
    session_load_screen,
)

from sessions import handle_session
from sessions import (
    handle_session,
    session_buttons,
)
from restart import RestartVote
from restart_network import RestartNetwork

from hud import HUD

from computer_player import handle_difficulty, draw_difficulty, take_computer_turn
from victory_screen import VictoryScreen
from settings import settings, handle_settings


pygame.mixer.music.load("Assets/monume-retro-arcade-game-music-2-629774.mp3")
pygame.mixer.music.play(-1)
# --------------------------------------------------
# Drawing helpers -- all of these functions use varible game.Display.bilt and they have to stay in init. It'll crash if i remove them
# --------------------------------------------------

@lru_cache(maxsize=128)
def _render_text(text, text_font, color):
    return text_font.render(text, True, color)


def draw_centered_text(text, text_font, color, y):
    rendered_text = _render_text(text, text_font, color)
    gameDisplay.blit(
        rendered_text,
        (WIDTH // 2 - rendered_text.get_width() // 2, y),
    )


def draw_button(rect, label):
    pygame.draw.rect(gameDisplay, TAN_COLOR, rect, border_radius=8)
    pygame.draw.rect(gameDisplay, BLACK_COLOR, rect, 3, border_radius=8)
    rendered_label = _render_text(label, ui_font, BLACK_COLOR)
    gameDisplay.blit(
        rendered_label,
        (
            rect.centerx - rendered_label.get_width() // 2,
            rect.centery - rendered_label.get_height() // 2,
        ),
    )



def draw_home():
    gameDisplay.blit(title_bg, (0, 0))
    gameDisplay.blit(title_img, title_rect)
    gameDisplay.blit(login_img, login_rect)
    gameDisplay.blit(settings_img, settings_rect)
    gameDisplay.blit(exit_img, exit_rect)



def draw_login():
    draw_centered_text("Login", title_font, BLACK_COLOR, HEIGHT // 2 - 230)
    draw_button(back_button, "Back")
    draw_button(settings_button, "Settings")

    for rect, label, value, field_name in (
        (username_field, "Username", navigate.username, "username"),
        (password_field, "Password", "*" * len(navigate.password), "password"),
    ):
        pygame.draw.rect(gameDisplay, WHITE_COLOR, rect, border_radius=6)

        border_color = (
            TAN_COLOR
            if navigate.active_field == field_name
            else BLACK_COLOR
        )

        pygame.draw.rect(gameDisplay, border_color, rect, 3, border_radius=6)

        shown_text = value or label
        text_color = BLACK_COLOR if value else (110, 110, 110)
        rendered_value = field_font.render(shown_text, True, text_color)

        gameDisplay.blit(
            rendered_value,
            (rect.x + 14, rect.centery - rendered_value.get_height() // 2),
        )

    draw_button(submit_button, "Save & Play")

    if navigate.status_message:
        draw_centered_text(
            navigate.status_message,
            status_font,
            BLACK_COLOR,
            submit_button.bottom + 18,
        )



def draw_session():
    session_state.draw_session(gameDisplay)


def draw_select_session():
    session_load_screen(gameDisplay, title_font, ui_font)


def handle_select_session(event):
    if event.type == pygame.MOUSEBUTTONDOWN:
        handle_session_click(event)

#Settings Menu

def draw_settings():
    """Drawing settings menu with sound and music control and a back button"""
    if not settings.visible:
        return
    pygame.draw.rect(gameDisplay, WHITE_COLOR, settings.settings_panel, border_radius=10)
    pygame.draw.rect(gameDisplay, BLACK_COLOR, settings.settings_panel, 3, border_radius=10)
    draw_centered_text("Settings", title_font, BLACK_COLOR, settings.settings_panel.y +20)

    draw_centered_text(f"Sound Volume: {int(settings.sound_volume * 10)}", ui_font, BLACK_COLOR, settings.settings_panel.y+100)
    draw_button(settings.sound_button, f"Sound: {'ON' if settings.sound else 'OFF'}")
    draw_button(settings.sound_up, "+")
    draw_button(settings.sound_down, "-")

    draw_centered_text(f"Music Volume: {int(settings.music_volume * 10)}", ui_font, BLACK_COLOR, settings.settings_panel.y+250)
    draw_button(settings.music_button, f"Sound: {'ON' if settings.music else 'OFF'}")
    draw_button(settings.music_up, "+")
    draw_button(settings.music_down, "-")
    
    draw_button(settings.exit_settings, "Exit Settings")

# --------------------------------------------------
# Game screen
# --------------------------------------------------

restart_network = RestartNetwork(session_state.network)
restart_vote = restart_network.restart_vote
restart_error_message = None

# Escape menu state
escape_menu_visible = False

restart_yes_button = pygame.Rect(WIDTH // 2 - 155, HEIGHT // 2 + 38, 140, 50)
restart_no_button = pygame.Rect(WIDTH // 2 + 15, HEIGHT // 2 + 38, 140, 50)
restart_error_ok_button = pygame.Rect(WIDTH // 2 - 70, HEIGHT // 2 + 35, 140, 45)

escape_resume_button = pygame.Rect(WIDTH // 2 - 155, HEIGHT // 2 - 45, 310, 100)
escape_resume_img = pygame.image.load("Assets/resume.png").convert_alpha()

escape_restart_button = pygame.Rect(WIDTH // 2 - 155, HEIGHT // 2 + 45, 310, 100)
restart_button_img = pygame.image.load("Assets/restart.png").convert_alpha()

escape_settings_button = pygame.Rect(WIDTH // 2 - 155, HEIGHT // 2 + 135, 310, 100)


escape_exit_button = pygame.Rect(WIDTH // 2 - 155, HEIGHT // 2 + 225, 310, 100)
exit_button_img = pygame.image.load("Assets/Exit.png").convert_alpha()




hud = HUD()

# Escape menu state


victory_screen = None

def reset_game():
    global all_pieces, board_state

    GAME_CREATION["board"]()
    all_pieces = GAME_CREATION["pieces"]()
    board_state = BoardState(all_pieces)
    navigate.selected_piece = None
    restart_vote.cancel()
def handle_restart_error(event):
    global restart_error_message
    if restart_error_message is None:
        return False
    if event.type == pygame.MOUSEBUTTONDOWN:
        if restart_error_ok_button.collidepoint(event.pos):
            restart_error_message = None
    return True

def handle_restart_choice(event):
    global restart_error_message
    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
        if restart_network.waiting_for_response:
            return
        if restart_network.incoming_request:
            restart_network.send_restart_response(False)
            restart_network.incoming_request = False
        restart_vote.cancel()
        return
    
    if event.type != pygame.MOUSEBUTTONDOWN:
        return

    if restart_yes_button.collidepoint(event.pos):
        settings.play_button_sound()
        if restart_vote.stage == "confirm":
            if navigate.game_mode == "computer":
                restart_error_message = ("Restart is unavailable when playing against the Computer.")
                restart_vote.cancel()
            elif restart_network.incoming_request:
                restart_network.send_restart_response(True)
                restart_vote.vote(True)
                restart_network.incoming_request = False
                reset_game()
            else:
                restart_vote.confirm(True)
                if not restart_network.send_restart_request():
                    restart_vote.cancel()
                    restart_error_message = (
                        " CAN'T RESTART: No opponent is currently connected. "
                    )

        elif restart_vote.stage == "vote":
            restart_network.send_restart_response(True)
            if restart_vote.vote(True):
                reset_game()

    if restart_no_button.collidepoint(event.pos):
        settings.play_button_sound()
        if restart_vote.stage == "confirm":
            if restart_network.incoming_request:
                restart_network.send_restart_response(False)
                restart_network.incoming_request = False
                restart_vote.cancel()
            else:
                restart_vote.confirm(False)
        elif restart_vote.stage == "vote":
            restart_network.send_restart_response(False)
            restart_vote.vote(False)


def handle_game(event):
    if restart_vote.stage is not None:
        handle_restart_choice(event)
        return

# Altered this and moved restart logic within the pause menu 

    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
        global escape_menu_visible
        escape_menu_visible = not escape_menu_visible
        return

    if navigate.game_mode == "computer" and board_state.current_player == "Black":
        return

    if board_state.get_winner() is not None:
            return
    
    if event.type != pygame.MOUSEBUTTONDOWN:
        return
    if restart_network.waiting_for_response:
        return
    # Only multiplayer games require a network connection.
    if navigate.game_mode != "computer":
        if not session_state.network.connected or session_state.local_side is None:
            session_state.set_network_status(
                "Connect to an opponent before moving."
            )
            return
    #toggle move log panel on and off

    if move_log_panel.button_rect.collidepoint(event.pos):
        move_log_panel.visable = not move_log_panel.visable
        return

    if board_state.game_over:
        game_over_panel.visable = True
        if game_over_panel.save_log_button.collidepoint(event.pos):
            board_state.moveLog.moveLog_to_CSV(None)
        elif game_over_panel.new_game_button.collidepoint(event.pos):
            reset_game()
        elif game_over_panel.exit_game_button.collidepoint(event.pos):
            pygame.quit()
        return
    

    x, y = event.pos
    board_col_x = x - board_x
    board_row_y = y - board_y
    if not (0 <= board_col_x < BOARD_SIZE and 0 <= board_row_y < BOARD_SIZE):
        return

    if navigate.selected_piece is None:
        for piece in all_pieces:
            if navigate.game_mode == 'computer':
                allowed_side = "Red"
            else: 
                allowed_side = session_state.local_side

            if (
                piece.rect.collidepoint((x, y))
                and piece.pieceID.startswith(f"{allowed_side} ")
                and board_state.is_current_player_piece(piece)
            ):
                navigate.selected_piece = piece
                return
        return

    col = int((x - board_x) // SQUARE_SIZE)
    row = int((y - board_y) // SQUARE_SIZE)
    selected = navigate.selected_piece
    if not (0 <= row < 8 and 0 <= col < 8):
        navigate.selected_piece = None
        return

    col = int(board_col_x // SQUARE_SIZE)
    row = int(board_row_y // SQUARE_SIZE)
    clicked_piece = board_state.cells[row][col]

    if board_state.must_continue_piece is not None:
        # A capture chain cannot be interrupted by selecting another piece.
        navigate.selected_piece = board_state.must_continue_piece
        if clicked_piece is None:
            piece = navigate.selected_piece
            old_row, old_col = piece.row, piece.col
            if board_state.move_piece(piece, row, col):
                navigate.selected_piece = board_state.must_continue_piece
                board_state.refresh()
                if not session_state.network.send({
                    "type": "move",
                    "from": [old_row, old_col],
                    "to": [row, col],
                }):
                    session_state.set_network_status(
                        "Move could not be sent; connection lost."
                    )
        return

    if clicked_piece is not None:
        # Only the active player can choose a piece; the model checks moves again.
        if board_state.is_current_player_piece(clicked_piece):
            navigate.selected_piece = (
                None if clicked_piece is navigate.selected_piece else clicked_piece
            )
        else:
            navigate.selected_piece = None
        return

    if navigate.selected_piece is not None:
        piece = navigate.selected_piece
        old_row, old_col = piece.row, piece.col

    if board_state.move_piece(piece, row, col):
        navigate.selected_piece = board_state.must_continue_piece
        board_state.refresh()

    # Only send moves to another player in multiplayer mode.
    if navigate.game_mode != "computer":
        if not session_state.network.send({
            "type": "move",
            "from": [old_row, old_col],
            "to": [row, col],
        }):
            session_state.set_network_status(
                "Move could not be sent; connection lost."
            )


def draw_game():
    gameDisplay.blit(BOARD, (board_x, board_y))
    all_pieces.draw(gameDisplay)
    # Draw HUD added 
    hud.draw(gameDisplay, board_state)
    status = _render_text(session_state.status_message, status_font, BLACK_COLOR)
    gameDisplay.blit(status, status.get_rect(center=(WIDTH // 2, board_y - 24)))
    if restart_vote.stage is not None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        gameDisplay.blit(overlay, (0, 0))
        dialog = pygame.Rect(WIDTH // 2 - 280, HEIGHT // 2 - 95, 560, 200)
        pygame.draw.rect(gameDisplay, TAN_COLOR, dialog, border_radius=10)
        pygame.draw.rect(gameDisplay, BLACK_COLOR, dialog, 3, border_radius=10)
        if restart_network.waiting_for_response:
            prompt = "Waiting for a response..."
            remaining = restart_network.get_remaining_time()
            draw_centered_text(prompt, status_font, BLACK_COLOR, dialog.y + 35)
            draw_centered_text(
                f"Time remaining: {remaining}",
                status_font,
                BLACK_COLOR,
                dialog.y + 80
            )
        elif restart_network.incoming_request:
            prompt = "Your opponent requested a restart. Do you wish to restart?"
            draw_centered_text(prompt, status_font, BLACK_COLOR, dialog.y + 35)
        else:
            prompt = "Do you wish to restart?"
            draw_centered_text(prompt, status_font, BLACK_COLOR, dialog.y + 35)

        if not restart_network.waiting_for_response:
            draw_button(restart_yes_button, "Yes")
            draw_button(restart_no_button, "No")
# Restart error popup
    if restart_error_message is not None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        gameDisplay.blit(overlay, (0, 0))
        error_dialog = pygame.Rect(WIDTH // 2 - 280, HEIGHT // 2 - 110, 560, 220)
        pygame.draw.rect(gameDisplay, TAN_COLOR, error_dialog, border_radius=10)
        pygame.draw.rect(gameDisplay, BLACK_COLOR, error_dialog, 3, border_radius=10)
        draw_centered_text("Restart Unavailable", title_font, BLACK_COLOR, error_dialog.y + 30)
        draw_centered_text(restart_error_message, status_font, BLACK_COLOR, error_dialog.y + 85)
        draw_button(restart_error_ok_button, "OK")

# This handles the network restart between the 2 computers pulling from restart_network.py

def handle_restart_network_message(data):
    message_type = data.get("type")

    if message_type == "restart_request":
        restart_network.incoming_request = True
        restart_vote.request()
        session_state.set_network_status("Opponent requested to restart.")
    elif message_type == "restart_response":
        accepted = data.get("accepted")
        if accepted is True:
            reset_game()
            restart_network.clear_wait()
            session_state.set_network_status("Opponent accepted to restart.")
        elif accepted is False:
            restart_vote.cancel()
            restart_network.clear_wait()
            session_state.set_network_status("Opponent declined to restart.")

# Altered this code to move messages throught the existing code unchanged 
# Restart messages get passed separately in the above code

def apply_remote_move(data):
    if not isinstance(data, dict):
        session_state.set_network_status("Received an invalid network message.")
        return
    if data.get("type") != "move":
        handle_restart_network_message(data)
        return

    origin = data.get("from")
    destination = data.get("to")
    if (
        not isinstance(origin, list)
        or not isinstance(destination, list)
        or len(origin) != 2
        or len(destination) != 2
        or any(type(value) is not int for value in origin + destination)
    ):
        session_state.set_network_status("Received an invalid move.")
        return

    from_row, from_col = origin
    to_row, to_col = destination
    if any(not 0 <= value < 8 for value in (from_row, from_col, to_row, to_col)):
        session_state.set_network_status("Received an out-of-board move.")
        return

    opponent_side = "Black" if session_state.local_side == "Red" else "Red"
    piece = next(
        (
            candidate
            for candidate in all_pieces
            if candidate.row == from_row
            and candidate.col == from_col
            and candidate.pieceID.startswith(f"{opponent_side} ")
        ),
        None,
    )
    if piece is None:
        session_state.set_network_status(
            "Received a move for a piece that is not available."
        )
        return

    board_state.current_player = opponent_side
    if board_state.move_piece(piece, to_row, to_col):
        board_state.refresh()
        session_state.set_network_status("Opponent moved.")
    else:
        session_state.set_network_status("Received an invalid opponent move.")


def process_network_events():
    for message in session_state.network.poll():
        message_type = message.get("type")
        if message_type == "connected":
            session_state.set_connecting(False)
            session_state.set_network_status(
                f"Opponent connected. You are {session_state.local_side}."
            )
            # Added this line to only start  HUD timer once opponent has connected
            hud.startTimer(board_state)

            if session_state.local_side == "Black":
                navigate.go_to("game")
        elif message_type == "message":
            apply_remote_move(message.get("data"))
        elif message_type == "disconnected":
            session_state.set_network_status("Opponent disconnected.")
            session_state.network.close()
        elif message_type == "error":
            session_state.set_connecting(False)
            session_state.set_network_status(
                f"Network error: {message.get('message', 'unknown error')}"
            )
    if restart_network.check_timeout():
        session_state.set_network_status(
            "Restart request timed out. No response received..."
        )
    button_text = "Hide Log" if move_log_panel.visable else "Show Log"
    draw_button(move_log_panel.button_rect, button_text)
    move_log_panel.draw(gameDisplay, board_state.moveLog, ui_font, font, WHITE_COLOR, BLACK_COLOR)
    game_over_panel.draw(gameDisplay, board_state, ui_font, font, WHITE_COLOR, BLACK_COLOR)
    game_over_panel.visable = board_state.game_over
    if game_over_panel.visable:
        draw_button(game_over_panel.save_log_button, "Save Game Log")
        draw_button(game_over_panel.new_game_button, "New Game")
        draw_button(game_over_panel.exit_game_button, "Exit Game")



# --------------------------------------------------
# Victory screen
# --------------------------------------------------
def show_victory(player_won=True):
    global victory_screen

    if victory_screen is not None:
        return

    gameDisplay.blit(bg, (0, 0))
    draw_game()

    victory_screen = VictoryScreen(
        gameDisplay,
        player_won=player_won
    )

    navigate.go_to("victory")


def handle_victory(event):
    global victory_screen

    if victory_screen is None:
        return

    result = victory_screen.handle_event(event)

    if result == "select_sessions":
        reset_game()
        navigate.selected_session = None
        navigate.game_mode = "multiplayer"
        navigate.new_game_requested = False
        victory_screen = None
        navigate.go_to("select_session")

    elif result == "main_menu":
        reset_game()
        navigate.game_mode = "multiplayer"
        navigate.new_game_requested = False
        victory_screen = None
        navigate.go_to("home")


def draw_victory():
    if victory_screen is not None:
        victory_screen.draw()

    # --------------------------------------------------
    # Display Win / Loss
    # --------------------------------------------------

    winner = board_state.get_winner()

    if winner is not None:
        if navigate.game_mode == "computer":
            message = (
                "You Win!" if winner == "Red"
                else "Computer Wins!"
            )
        else:
            message = f"{winner} Wins!"

        draw_centered_text(
            message,
            title_font,
            BLACK_COLOR,
            max(10, board_y - 90)
        )

    if navigate.game_mode == "computer":
        draw_centered_text("Vs Computer - " + navigate.computer_difficulty.title(),status_font, BLACK_COLOR, max(10, board_y - 45))

    if restart_vote.stage is not None:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        gameDisplay.blit(overlay, (0, 0))

        dialog = pygame.Rect(WIDTH // 2 - 280, HEIGHT // 2 - 95, 560, 200)
        pygame.draw.rect(gameDisplay, TAN_COLOR, dialog, border_radius=10)
        pygame.draw.rect(gameDisplay, BLACK_COLOR, dialog, 3, border_radius=10)

        prompt = (
            "Do you want to restart?"
            if restart_vote.stage == "confirm"
            else "Your opponent requested a restart. Do you agree?"
        )
        draw_centered_text(prompt, status_font, BLACK_COLOR, dialog.y + 35)
        draw_button(restart_yes_button, "Yes")
        draw_button(restart_no_button, "No")

def draw_escape_menu():
    if not escape_menu_visible:
        return
# Dark opaque overlay with the buttons game should remain visible from behind it 
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((40, 40, 40, 165))
    gameDisplay.blit(overlay, (0, 0))
# popup menu
    popup_menu = pygame.Rect(
        WIDTH // 2 - 210,
        HEIGHT // 2 - 165,
        420,
        510
    )
    pygame.draw.rect(gameDisplay, (55,55,55), popup_menu, border_radius=12)
    pygame.draw.rect(gameDisplay, (20,20,20), popup_menu, 3 ,border_radius=12)
    draw_centered_text(
        "PAUSED",
        title_font,
        WHITE_COLOR,
        popup_menu.y + 20
    )
# Displaying the button images 
    resume_img = pygame.transform.smoothscale(escape_resume_img, escape_resume_button.size)
    restart_img = pygame.transform.smoothscale(restart_button_img, escape_restart_button.size)
    settings_menu_img = pygame.transform.smoothscale(settings_img, escape_settings_button.size)
    exit_img = pygame.transform.smoothscale(exit_button_img, escape_exit_button.size)

    gameDisplay.blit(resume_img, escape_resume_button.topleft)
    gameDisplay.blit(restart_img, escape_restart_button.topleft)
    gameDisplay.blit(settings_menu_img, escape_settings_button.topleft)
    gameDisplay.blit(exit_img, escape_exit_button.topleft)

def draw_build_version():
    team_text = font.render(BUILD_VER, True, BLACK_COLOR)
    gameDisplay.blit(
        team_text,
        (WIDTH - team_text.get_width() - 10, HEIGHT - team_text.get_height() - 10),
    )

def reset_game():
    global all_pieces
    global board_state
    global move_log_panel
    global game_over_panel
    all_pieces = create_all_pieces()
    board_state = BoardState(all_pieces)
    move_log_panel.visable = True
    game_over_panel.visable = False
    navigate.selected_piece = None
    restart_vote.cancel()
    restart_network.incoming_request = False
    restart_network.clear_wait()

# Handler for overlay 
def escape_menu_overlay(event):
    global escape_menu_visible
    global running

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_ESCAPE:
            escape_menu_visible = False
            return
    if event.type != pygame.MOUSEBUTTONDOWN:
        return
    if escape_resume_button.collidepoint(event.pos):
        settings.play_button_sound()
        escape_menu_visible = False
    elif escape_restart_button.collidepoint(event.pos):
        settings.play_button_sound()
        escape_menu_visible = False
        restart_vote.request()
    elif escape_settings_button.collidepoint(event.pos):
        settings.play_button_sound()
        settings.visible = True
    elif escape_exit_button.collidepoint(event.pos):
        settings.play_button_sound()
        session_state.network.close()
        running = False



## --------------------------------------------------
#  Dictionaries
# --------------------------------------------------
GAME_CREATION = {
    "board": create_board,
    "pieces": create_all_pieces,
    "move_log": MoveLogPanel(),
    "game_over": GameOverPanel()
}
 #initialize the board and pieces
GAME_CREATION["board"]()
all_pieces = GAME_CREATION["pieces"]()
board_state = BoardState(all_pieces)
move_log_panel = GAME_CREATION["move_log"]
game_over_panel = GAME_CREATION["game_over"]

running = True

EVENT_HANDLERS = {
    "home": handle_home,
    "login": handle_login,
    "select_session": handle_select_session,
    "computer_difficulty": handle_difficulty,
    "sessions": handle_session,
    "session": handle_session,
    "game": handle_game,
    "victory": handle_victory,
    "settings": handle_settings
}

DRAW_FUNCS = {
    "home": draw_home,
    "login": draw_login,
    "select_session": draw_select_session,
    "computer_difficulty": lambda: draw_difficulty(gameDisplay, title_font, ui_font),
    "sessions": draw_session,
    "session": draw_session,
    "game": draw_game,
    "victory": draw_victory,
    "settings": draw_settings
}
# --------------------------------------------------
# Game loop
# --------------------------------------------------

clock = pygame.time.Clock()
computer_move_time = None
COMPUTER_MOVE_DELAY = 1500 # 1.5 seconds

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            session_state.network.close()
            continue
        if restart_error_message is not None:
            handle_restart_error(event)
            continue
        if settings.visible:
            handle_settings(event)
            continue
        if navigate.screen == "game" and escape_menu_visible:
            escape_menu_overlay(event)
            continue

        if (navigate.screen not in ("home", "game")
            and event.type == pygame.MOUSEBUTTONDOWN 
            and settings_button.collidepoint(event.pos)):
            settings.visible = not settings.visible
            continue

        handler = EVENT_HANDLERS.get(navigate.screen)
        if handler is not None:
            handler(event)
    process_network_events()

    if navigate.new_game_requested:
        reset_game()
        navigate.new_game_requested = False

    if (
        navigate.screen == "game"
        and navigate.game_mode == "computer"
        and not escape_menu_visible
        and restart_vote.stage is None
        and board_state.current_player == "Black"
        and board_state.get_winner() is None
    ):
        if computer_move_time is None:
            computer_move_time = pygame.time.get_ticks()
        if pygame.time.get_ticks() - computer_move_time >= COMPUTER_MOVE_DELAY:
            take_computer_turn(
                board_state,
                navigate.computer_difficulty
            )
            computer_move_time = None
    else:
        computer_move_time = None
    # Trigger only after a completed human win
    # against the computer.
    if (
        navigate.screen == "game"
        and navigate.game_mode == "computer"
    ):
        winner = board_state.get_winner()

        if winner == "Red":
            show_victory(player_won=True)
        elif winner == "Black":
            show_victory(player_won=False)
        
    if navigate.screen == "victory":
        draw_victory()
    else:
        gameDisplay.blit(bg, (0, 0))
        draw = DRAW_FUNCS.get(navigate.screen)

        if draw is not None:
            draw()
        if navigate.screen == "game" and escape_menu_visible:
            draw_escape_menu()

        draw_build_version()

    if navigate.screen not in ("home", "game") and not escape_menu_visible: 
        draw_button(settings_button, "Settings")
    if settings.visible:
        draw_settings()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
