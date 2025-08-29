import pygame
import random
import sys

pygame.init()

# Constantes
CELL_SIZE = 30
COLS, ROWS = 10, 20
WIDTH, HEIGHT = CELL_SIZE * COLS, CELL_SIZE * ROWS
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TETRIS PRO")

WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
BLACK = (0, 0, 0)
CYAN = (0, 255, 255)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)
GREEN = (0, 255, 0)
PURPLE = (160, 32, 240)
RED = (255, 0, 0)

FONT = pygame.font.SysFont("consolas", 24)

COLORS = [CYAN, BLUE, ORANGE, YELLOW, GREEN, PURPLE, RED]

# Formas
SHAPES = [
    [[1, 1, 1, 1]],
    [[1, 0, 0],
     [1, 1, 1]],
    [[0, 0, 1],
     [1, 1, 1]],
    [[1, 1],
     [1, 1]],
    [[0, 1, 1],
     [1, 1, 0]],
    [[1, 1, 0],
     [0, 1, 1]],
    [[0, 1, 0],
     [1, 1, 1]]
]

# Rotar pieza
def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]

# Pieza Tetris
class Piece:
    def __init__(self):
        self.shape = random.choice(SHAPES)
        self.color = random.choice(COLORS)
        self.x = COLS // 2 - len(self.shape[0]) // 2
        self.y = 0

    def image(self):
        return self.shape

    def rotate(self):
        self.shape = rotate(self.shape)

# Juego
class Tetris:
    def __init__(self):
        self.board = [[BLACK for _ in range(COLS)] for _ in range(ROWS)]
        self.piece = Piece()
        self.game_over = False
        self.score = 0

    def valid_position(self, shape, adj_x=0, adj_y=0):
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    new_x = self.piece.x + x + adj_x
                    new_y = self.piece.y + y + adj_y
                    if new_x < 0 or new_x >= COLS or new_y >= ROWS:
                        return False
                    if new_y >= 0 and self.board[new_y][new_x] != BLACK:
                        return False
        return True

    def lock_piece(self):
        for y, row in enumerate(self.piece.image()):
            for x, cell in enumerate(row):
                if cell:
                    self.board[self.piece.y + y][self.piece.x + x] = self.piece.color
        self.clear_lines()
        self.piece = Piece()
        if not self.valid_position(self.piece.image()):
            self.game_over = True

    def clear_lines(self):
        new_board = [row for row in self.board if any(cell == BLACK for cell in row)]
        lines_cleared = ROWS - len(new_board)
        for _ in range(lines_cleared):
            new_board.insert(0, [BLACK for _ in range(COLS)])
        self.board = new_board
        self.score += lines_cleared * 100

    def draw_board(self):
        for y in range(ROWS):
            for x in range(COLS):
                pygame.draw.rect(SCREEN, GRAY, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)
                color = self.board[y][x]
                if color != BLACK:
                    pygame.draw.rect(SCREEN, color, (x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE))

    def draw_piece(self):
        for y, row in enumerate(self.piece.image()):
            for x, cell in enumerate(row):
                if cell:
                    px = (self.piece.x + x) * CELL_SIZE
                    py = (self.piece.y + y) * CELL_SIZE
                    pygame.draw.rect(SCREEN, self.piece.color, (px, py, CELL_SIZE, CELL_SIZE))

    def step(self):
        if self.valid_position(self.piece.image(), adj_y=1):
            self.piece.y += 1
        else:
            self.lock_piece()

# Pantalla de instrucciones
def show_instructions():
    SCREEN.fill(BLACK)
    lines = [
        "CONTROLS:",
        "Arrow Left  - Move Left",
        "Arrow Right - Move Right",
        "Arrow Down  - Move Down",
        "Arrow Up    - Rotate",
        "Space       - Drop Instantly",
        "",
        "Press ENTER to Start"
    ]
    for i, line in enumerate(lines):
        text = FONT.render(line, True, WHITE)
        SCREEN.blit(text, (WIDTH // 2 - text.get_width() // 2, 80 + i * 40))
    pygame.display.flip()
    wait_for_enter()

# Pantalla de menú
def show_menu():
    SCREEN.fill(BLACK)
    title = FONT.render("TETRIS PRO", True, WHITE)
    play = FONT.render("Press ENTER to Play", True, WHITE)
    SCREEN.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 60))
    SCREEN.blit(play, (WIDTH // 2 - play.get_width() // 2, HEIGHT // 2))
    pygame.display.flip()
    wait_for_enter()

# Esperar ENTER
def wait_for_enter():
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                return

# Bucle principal
def main():
    show_menu()
    show_instructions()
    game = Tetris()
    clock = pygame.time.Clock()
    fall_time = 0
    fall_speed = 0.5

    while True:
        SCREEN.fill(BLACK)
        if game.game_over:
            msg = FONT.render("GAME OVER - Press ENTER to Restart", True, WHITE)
            SCREEN.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2))
            pygame.display.flip()
            wait_for_enter()
            main()

        fall_time += clock.get_rawtime()
        clock.tick()

        if fall_time / 1000 > fall_speed:
            fall_time = 0
            game.step()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT and game.valid_position(game.piece.image(), adj_x=-1):
                    game.piece.x -= 1
                elif event.key == pygame.K_RIGHT and game.valid_position(game.piece.image(), adj_x=1):
                    game.piece.x += 1
                elif event.key == pygame.K_DOWN and game.valid_position(game.piece.image(), adj_y=1):
                    game.piece.y += 1
                elif event.key == pygame.K_UP:
                    rotated = rotate(game.piece.image())
                    if game.valid_position(rotated):
                        game.piece.shape = rotated
                elif event.key == pygame.K_SPACE:
                    while game.valid_position(game.piece.image(), adj_y=1):
                        game.piece.y += 1
                    game.step()

        game.draw_board()
        game.draw_piece()

        score_text = FONT.render(f"Score: {game.score}", True, WHITE)
        SCREEN.blit(score_text, (10, 10))

        pygame.display.flip()

if __name__ == "__main__":
    main()
