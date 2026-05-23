# Constants for the Omok game
BOARD_SIZE = 15
CELL_SIZE = 40
MARGIN = 40
WINDOW_SIZE = (BOARD_SIZE - 1) * CELL_SIZE + MARGIN * 2

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
HIGHLIGHT = (255, 0, 0)

# Themes
THEMES = {
    "Classic": {
        "board": (220, 179, 92),
        "line": (0, 0, 0),
        "stone_b": (0, 0, 0),
        "stone_w": (255, 255, 255)
    },
    "Modern": {
        "board": (40, 44, 52),
        "line": (171, 178, 191),
        "stone_b": (97, 175, 239), # Blue-ish
        "stone_w": (224, 108, 117)  # Red-ish
    },
    "Green": {
        "board": (34, 139, 34),
        "line": (255, 255, 255),
        "stone_b": (0, 0, 0),
        "stone_w": (255, 255, 255)
    }
}

# Default values
BOARD_COLOR = THEMES["Classic"]["board"]
LINE_COLOR = THEMES["Classic"]["line"]
