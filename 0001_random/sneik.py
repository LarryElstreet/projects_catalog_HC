import pygame
import random
import sys

pygame.init()

WIDTH, HEIGHT = 800, 600
CELL_SIZE = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sneic")

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 180, 0)
RED = (255, 0, 0)
GOLD = (255, 215, 0)
BG_COLOR = (30, 30, 30)

font = pygame.font.SysFont("consolas", 28)
clock = pygame.time.Clock()

snake = [(5, 5)]
direction = (1, 0)
score = 0

def random_food():
    return (random.randint(0, WIDTH // CELL_SIZE - 1),
            random.randint(0, HEIGHT // CELL_SIZE - 1))

food = random_food()
super_food = None
super_timer = 0

def draw_snake(snake):
    for i, block in enumerate(snake):
        color = GREEN if i % 2 == 0 else DARK_GREEN
        pygame.draw.rect(screen, color, (block[0] * CELL_SIZE, block[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))

def draw_food(pos, super=False):
    color = GOLD if super else RED
    pygame.draw.rect(screen, color, (pos[0] * CELL_SIZE, pos[1] * CELL_SIZE, CELL_SIZE, CELL_SIZE))

def show_score(score):
    text = font.render(f"Score: {score}", True, WHITE)
    screen.blit(text, (10, 10))

def game_over():
    msg = font.render("GAME OVER - Press R to Restart or Q to Quit", True, WHITE)
    screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - msg.get_height() // 2))
    pygame.display.flip()

running = True
game_active = True

while running:
    if game_active:
        screen.fill(BG_COLOR)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                new_dir = direction
                if event.key == pygame.K_UP and direction != (0, 1):
                    new_dir = (0, -1)
                elif event.key == pygame.K_DOWN and direction != (0, -1):
                    new_dir = (0, 1)
                elif event.key == pygame.K_LEFT and direction != (1, 0):
                    new_dir = (-1, 0)
                elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                    new_dir = (1, 0)
                direction = new_dir

        head_x, head_y = snake[0]

        # 🔁 Movimiento con "wrap-around"
        new_x = (head_x + direction[0]) % (WIDTH // CELL_SIZE)
        new_y = (head_y + direction[1]) % (HEIGHT // CELL_SIZE)
        new_head = (new_x, new_y)

        # Colisión con sí mismo
        if new_head in snake:
            game_active = False
            continue

        snake.insert(0, new_head)

        if new_head == food:
            score += 1
            food = random_food()
            if random.random() < 0.2:
                super_food = random_food()
                super_timer = 100
        elif super_food and new_head == super_food:
            score += 5
            for _ in range(3):
                snake.append(snake[-1])
            super_food = None
        else:
            snake.pop()

        draw_snake(snake)
        draw_food(food)
        if super_food:
            draw_food(super_food, super=True)
            super_timer -= 1
            if super_timer <= 0:
                super_food = None

        show_score(score)
        pygame.display.flip()
        clock.tick(12 + score // 5)

    else:
        game_over()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    snake = [(5, 5)]
                    direction = (1, 0)
                    score = 0
                    food = random_food()
                    super_food = None
                    game_active = True
                elif event.key == pygame.K_q:
                    running = False

pygame.quit()
sys.exit()
