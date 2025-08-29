import pygame
import sys
import random

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 400, 600

# Colors
WHITE = (255, 255, 255)
BLUE = (135, 206, 250)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
LBLUE = (14, 191, 222)
GREENPIPE = (20, 135, 3)

# Game settings
GRAVITY = 1.5 
FLAP_STRENGTH = -16
PIPE_SPEED = 4.5
GAP_SIZE = 150
BACKGROUND_SPEED = 1.5

# Initialize screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pajarillo volador")
clock = pygame.time.Clock()

# Load assets
bird_img = pygame.image.load(r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\SELF\Programs_div\bird.png").convert_alpha()
pipe_img = pygame.image.load(r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\SELF\Programs_div\cloud.jpg").convert_alpha()
background_img = pygame.image.load(r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Documentos\SELF\Programs_div\night_background.jpg").convert()
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

# Bird class
class Bird:
    def __init__(self):
        self.x = 50
        self.y = HEIGHT // 2
        self.velocity = 0
        self.rect = bird_img.get_rect(center=(self.x, self.y))

    def flap(self):
        self.velocity = FLAP_STRENGTH

    def update(self):
        self.velocity += GRAVITY
        self.y += self.velocity
        self.rect.y = self.y

    def draw(self):
        screen.blit(bird_img, self.rect.topleft)

# Pipe class
class Pipe:
    def __init__(self, x):
        self.x = x
        self.height = random.randint(100, HEIGHT - 200)
        self.top_rect = pygame.Rect(self.x, 0, 50, self.height)
        self.bottom_rect = pygame.Rect(self.x, self.height + GAP_SIZE, 50, HEIGHT - self.height - GAP_SIZE)

    def update(self):
        self.x -= PIPE_SPEED
        self.top_rect.x = self.x
        self.bottom_rect.x = self.x

    def draw(self):
        pygame.draw.rect(screen, GREENPIPE, self.top_rect)
        pygame.draw.rect(screen, GREENPIPE, self.bottom_rect)

# Background class
class Background:
    def __init__(self):
        self.image = background_img
        self.x = 0

    def update(self):
        self.x -= BACKGROUND_SPEED
        if self.x <= -WIDTH:
            self.x = 0

    def draw(self):
        screen.blit(self.image, (self.x, 0))
        screen.blit(self.image, (self.x + WIDTH, 0))

# Main game loop
def main():
    def draw_text(text, size, color, x, y):
        font = pygame.font.Font(None, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=(x, y))
        screen.blit(text_surface, text_rect)

    def main_menu():
        while True:
            screen.fill(LBLUE)
            draw_text("Pajarillo volador", 48, WHITE, WIDTH // 2, HEIGHT // 4)
            draw_text("Press SPACE or Click to Play", 24, WHITE, WIDTH // 2, HEIGHT // 2)
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    return
                if event.type == pygame.MOUSEBUTTONDOWN:
                    return

    def game_over_menu(score):
        while True:
            screen.fill(BLUE)
            draw_text("Game Over", 48, RED, WIDTH // 2, HEIGHT // 4)
            draw_text(f"Score: {score}", 36, WHITE, WIDTH // 2, HEIGHT // 2)
            draw_text("Click or Press SPACE to Restart", 24, WHITE, WIDTH // 2, HEIGHT * 3 // 4)
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    return
                if event.type == pygame.MOUSEBUTTONDOWN:
                    return

    bird = Bird()
    pipes = [Pipe(WIDTH + i * 200) for i in range(3)]
    background = Background()
    score = 0
    running = True

    main_menu()

    while running:
        background.update()
        background.draw()

        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                bird.flap()
            if event.type == pygame.MOUSEBUTTONDOWN:
                bird.flap()

        # Update bird
        bird.update()

        # Update pipes
        for pipe in pipes:
            pipe.update()
            if pipe.x + 50 < 0:
                pipes.remove(pipe)
                pipes.append(Pipe(WIDTH + 200))
                score += 1

        # Collision detection
        for pipe in pipes:
            if bird.rect.colliderect(pipe.top_rect) or bird.rect.colliderect(pipe.bottom_rect):
                running = False

        # Check if bird hits the ground or flies too high
        if bird.y > HEIGHT or bird.y < 0:
            running = False

        # Draw everything
        for pipe in pipes:
            pipe.draw()
        bird.draw()

        # Draw score
        draw_text(f"Score: {score}", 24, WHITE, WIDTH // 2, 30)

        pygame.display.flip()
        clock.tick(30)

    game_over_menu(score)
    main()

if __name__ == "__main__":
    main()
