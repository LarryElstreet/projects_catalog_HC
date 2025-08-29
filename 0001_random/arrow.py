import pygame
import math
import random

# Inicialización de pygame
pygame.init()

# Configuración de la pantalla
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bow & Arrow Game")

# Colores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BROWN = (139, 69, 19)

# FPS y reloj
FPS = 60
clock = pygame.time.Clock()

# Clase para el arquero hecho de "sticks"
class Archer:
    def __init__(self):
        self.x = 100
        self.y = HEIGHT // 2
        self.angle = 0
        self.drawing_bow = False
        self.power = 0

    def draw(self):
        # Cuerpo
        pygame.draw.line(screen, BROWN, (self.x, self.y), (self.x, self.y + 50), 5)  # torso
        pygame.draw.line(screen, BROWN, (self.x, self.y + 50), (self.x - 20, self.y + 100), 5)  # pierna izquierda
        pygame.draw.line(screen, BROWN, (self.x, self.y + 50), (self.x + 20, self.y + 100), 5)  # pierna derecha
        pygame.draw.line(screen, BROWN, (self.x, self.y), (self.x - 30, self.y - 30), 5)  # brazo izquierdo
        pygame.draw.line(screen, BROWN, (self.x, self.y), (self.x + 30, self.y - 30), 5)  # brazo derecho
        pygame.draw.circle(screen, GREEN, (self.x, self.y - 40), 15)  # cabeza

        # Arco
        pygame.draw.arc(screen, BLACK, (self.x - 40, self.y - 50, 80, 100), math.pi / 2, 3 * math.pi / 2, 2)

        # Flecha tensada si está dibujando
        if self.drawing_bow:
            arrow_end_x = self.x - self.power * math.cos(self.angle)
            arrow_end_y = self.y - self.power * math.sin(self.angle)
            pygame.draw.line(screen, BLACK, (self.x, self.y), (arrow_end_x, arrow_end_y), 3)

    def aim(self, mouse_pos):
        dx, dy = mouse_pos[0] - self.x, self.y - mouse_pos[1]
        self.angle = math.atan2(dy, dx)

# Clase para la flecha
class Arrow:
    def __init__(self, x, y, angle, power):
        self.x = x
        self.y = y
        self.angle = angle
        self.speed = power / 10
        self.active = True

    def move(self):
        self.x += self.speed * math.cos(self.angle)
        self.y -= self.speed * math.sin(self.angle)
        if self.x > WIDTH or self.y < 0 or self.y > HEIGHT:
            self.active = False

    def draw(self):
        pygame.draw.line(screen, BLACK, (self.x, self.y),
                         (self.x - 20 * math.cos(self.angle), self.y + 20 * math.sin(self.angle)), 5)

# Clase para los objetivos
class Target:
    def __init__(self):
        self.x = random.randint(WIDTH // 2, WIDTH - 50)
        self.y = random.randint(50, HEIGHT - 50)
        self.radius = 30
        self.hit = False

    def draw(self):
        if not self.hit:
            pygame.draw.circle(screen, RED, (self.x, self.y), self.radius)

    def check_collision(self, arrow):
        if not self.hit and math.hypot(self.x - arrow.x, self.y - arrow.y) < self.radius:
            self.hit = True
            return True
        return False

# Instancias
archer = Archer()
arrows = []
targets = [Target() for _ in range(5)]
score = 0

# Bucle principal del juego
running = True
while running:
    screen.fill(WHITE)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            archer.drawing_bow = True
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if archer.drawing_bow:
                arrows.append(Arrow(archer.x, archer.y, archer.angle, archer.power))
                archer.drawing_bow = False
                archer.power = 0

    # Incrementar poder mientras se tensa el arco
    if archer.drawing_bow:
        archer.power = min(archer.power + 1, 100)

    # Dibujar y actualizar el arquero
    mouse_pos = pygame.mouse.get_pos()
    archer.aim(mouse_pos)
    archer.draw()

    # Dibujar y actualizar las flechas
    for arrow in arrows[:]:
        arrow.move()
        if not arrow.active:
            arrows.remove(arrow)
        arrow.draw()

    # Dibujar y verificar colisiones con los objetivos
    for target in targets:
        target.draw()
        for arrow in arrows:
            if target.check_collision(arrow):
                score += 1

    # Mostrar puntaje
    font = pygame.font.SysFont(None, 36)
    score_text = font.render(f"Score: {score}", True, BLACK)
    screen.blit(score_text, (10, 10))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
