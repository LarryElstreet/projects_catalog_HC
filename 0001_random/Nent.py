import pygame
import numpy as np
import random
import time
import json
 
# Generar un laberinto
def generate_maze(size):
    maze = np.ones((size, size), dtype=int)  # 1 = pared, 0 = camino
    start = (1, 1)
 
    def carve_passages(cx, cy):
        directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        random.shuffle(directions)
        for dx, dy in directions:
            nx, ny = cx + dx, cy + dy
            if 1 <= nx < size - 1 and 1 <= ny < size - 1 and maze[nx][ny] == 1:
                maze[cx + dx // 2][cy + dy // 2] = 0
                maze[nx][ny] = 0
                carve_passages(nx, ny)
 
    maze[start[0]][start[1]] = 0
    carve_passages(start[0], start[1])
 
    # Asegurar que la salida esté en un extremo cerrado
    def is_dead_end(x, y):
        if maze[x][y] != 0:
            return False
        open_neighbors = 0
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size and maze[nx][ny] == 0:
                open_neighbors += 1
        return open_neighbors == 1
 
    while True:
        end_x, end_y = random.randint(1, size - 2), random.randint(1, size - 2)
        if is_dead_end(end_x, end_y) and (end_x, end_y) != start:
            end = (end_x, end_y)
            break
 
    return maze, start, end
 
# Dibujar un muñequito de palitos
def draw_stickman(screen, x, y, cell_size):
    head_radius = cell_size // 4
    pygame.draw.circle(screen, (0, 0, 0), (x + cell_size // 2, y + cell_size // 4), head_radius, 2)
    body_start = (x + cell_size // 2, y + cell_size // 4 + head_radius)
    body_end = (x + cell_size // 2, y + 3 * cell_size // 4)
    pygame.draw.line(screen, (0, 0, 0), body_start, body_end, 2)
    arm_left = (x + cell_size // 4, y + cell_size // 2)
    arm_right = (x + 3 * cell_size // 4, y + cell_size // 2)
    pygame.draw.line(screen, (0, 0, 0), body_start, arm_left, 2)
    pygame.draw.line(screen, (0, 0, 0), body_start, arm_right, 2)
    leg_left = (x + cell_size // 3, y + cell_size)
    leg_right = (x + 2 * cell_size // 3, y + cell_size)
    pygame.draw.line(screen, (0, 0, 0), body_end, leg_left, 2)
    pygame.draw.line(screen, (0, 0, 0), body_end, leg_right, 2)
 
# Mostrar texto en pantalla
def draw_text(screen, text, font, color, x, y, center=False):
    rendered_text = font.render(text, True, color)
    if center:
        x -= rendered_text.get_width() // 2
        y -= rendered_text.get_height() // 2
    screen.blit(rendered_text, (x, y))
 
# Mostrar menú principal
def show_main_menu(screen, font):
    screen.fill((30, 30, 30))
    draw_text(screen, "LABERINTO", font, pygame.Color('white'), 400, 80, center=True)
 
    buttons = {
        "new_game": pygame.Rect(300, 200, 200, 50),
        "exit": pygame.Rect(300, 300, 200, 50)
    }
 
    for key, rect in buttons.items():
        pygame.draw.rect(screen, pygame.Color('dodgerblue'), rect)
 
    draw_text(screen, "Iniciar Partida", font, pygame.Color('white'), 400, 225, center=True)
    draw_text(screen, "Salir", font, pygame.Color('white'), 400, 325, center=True)
 
    pygame.display.flip()
 
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if buttons["new_game"].collidepoint(event.pos):
                    return "new_game"
                if buttons["exit"].collidepoint(event.pos):
                    pygame.quit()
                    exit()
 
# Menú entre niveles
def show_level_menu(screen, font, player_name, total_score, level):
    screen.fill((50, 50, 50))
    draw_text(screen, f"Jugador: {player_name}", font, pygame.Color('white'), 400, 200, center=True)
    draw_text(screen, f"Puntaje Total: {total_score}", font, pygame.Color('white'), 400, 250, center=True)
    draw_text(screen, f"Nivel: {level}", font, pygame.Color('white'), 400, 300, center=True)
    draw_text(screen, "Presiona Enter para continuar", font, pygame.Color('white'), 400, 400, center=True)
    pygame.display.flip()
 
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                waiting = False
 
# Menú de pausa
def pause_menu(screen, font):
    screen.fill((50, 50, 50))
    draw_text(screen, "PAUSA", font, pygame.Color('white'), 400, 100, center=True)
 
    buttons = {
        "resume": pygame.Rect(300, 200, 200, 50),
        "main_menu": pygame.Rect(300, 300, 200, 50)
    }
 
    for key, rect in buttons.items():
        pygame.draw.rect(screen, pygame.Color('dodgerblue'), rect)
 
    draw_text(screen, "Continuar", font, pygame.Color('white'), 400, 225, center=True)
    draw_text(screen, "Menu Principal", font, pygame.Color('white'), 400, 325, center=True)
 
    pygame.display.flip()
 
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if buttons["resume"].collidepoint(event.pos):
                    return "resume"
                if buttons["main_menu"].collidepoint(event.pos):
                    return "main_menu"
 
# Juego principal
def play_maze():
    pygame.init()
    font = pygame.font.Font(None, 36)
    screen = pygame.display.set_mode((800, 600))
    clock = pygame.time.Clock()
 
    texture = pygame.image.load(r"C:\Users\HumbertoCamarillo\OneDrive - Inter-Con Security\Escritorio\0000_Rename\0001_random\pergamino.jpg")
    texture = pygame.transform.scale(texture, (800, 600))
 
    action = show_main_menu(screen, font)
    if action == "new_game":
        player_name = "Jugador 1"
        total_score = 0
 
    for level in range(1, 101):  # 100 niveles
        show_level_menu(screen, font, player_name, total_score, level)
 
        size = 21 + (level // 10) * 10
        maze, start, end = generate_maze(size)
 
        cell_size = min(800 // size, 30)
        width, height = size * cell_size, size * cell_size
        screen = pygame.display.set_mode((width, height))
 
        player_pos = list(start)
        start_time = time.time()
        running = True
 
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:  # Pausa con la tecla 'P'
                        pause_action = pause_menu(screen, font)
                        if pause_action == "main_menu":
                            return play_maze()
 
            keys = pygame.key.get_pressed()
            if keys[pygame.K_UP]:
                new_pos = (player_pos[0] - 1, player_pos[1])
                if maze[new_pos[0]][new_pos[1]] == 0:
                    player_pos[0] -= 1
            if keys[pygame.K_DOWN]:
                new_pos = (player_pos[0] + 1, player_pos[1])
                if maze[new_pos[0]][new_pos[1]] == 0:
                    player_pos[0] += 1
            if keys[pygame.K_LEFT]:
                new_pos = (player_pos[0], player_pos[1] - 1)
                if maze[new_pos[0]][new_pos[1]] == 0:
                    player_pos[1] -= 1
            if keys[pygame.K_RIGHT]:
                new_pos = (player_pos[0], player_pos[1] + 1)
                if maze[new_pos[0]][new_pos[1]] == 0:
                    player_pos[1] += 1
 
            if tuple(player_pos) == end:
                elapsed_time = time.time() - start_time
                level_score = int((level * 1000) / (elapsed_time + 1))
                total_score += level_score
                running = False
 
            screen.blit(texture, (0, 0))
 
            # Dibujar el laberinto
            for x in range(size):
                for y in range(size):
                    color = (255, 255, 255) if maze[x][y] == 0 else (139, 69, 19)
                    pygame.draw.rect(screen, color, (y * cell_size, x * cell_size, cell_size, cell_size))
 
            # Dibujar la salida
            pygame.draw.circle(screen, (0, 0, 255), (end[1] * cell_size + cell_size // 2, end[0] * cell_size + cell_size // 2), cell_size // 4)
 
            # Dibujar al jugador
            draw_stickman(screen, player_pos[1] * cell_size, player_pos[0] * cell_size, cell_size)
 
            pygame.display.flip()
            clock.tick(10)
 
    screen = pygame.display.set_mode((800, 600))
    screen.fill((30, 30, 30))
    draw_text(screen, "¡Juego terminado!", font, pygame.Color('white'), 400, 200, center=True)
    draw_text(screen, f"Puntaje Total: {total_score}", font, pygame.Color('white'), 400, 250, center=True)
    pygame.display.flip()
    time.sleep(5)
    pygame.quit()
 
if __name__ == "__main__":
    play_maze()