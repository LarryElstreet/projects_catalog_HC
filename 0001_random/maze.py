import pygame
import numpy as np
import random
import time
import json

# Generar un laberinto con la salida en un extremo cerrado
def generate_maze(size):
    maze = np.ones((size, size), dtype=int)  # 1 = pared, 0 = camino
    start = (1, 1)

    def carve_passages(cx, cy):
        directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        random.shuffle(directions)
        for dx, dy in directions:
            nx, ny = cx + dx, cy + dy
            if 1 <= nx < size - 1 and 1 <= ny < size - 1 and maze[nx][ny] == 1:
                maze[cx + dx // 2][cy + dy // 2] = 0  # Remove wall
                maze[nx][ny] = 0  # Mark passage
                carve_passages(nx, ny)

    maze[start[0]][start[1]] = 0
    carve_passages(start[0], start[1])

    # Determinar un extremo cerrado como salida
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

# Guardar y cargar puntajes
SCORES_FILE = "high_scores.json"
def load_scores():
    try:
        with open(SCORES_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []

def save_scores(scores):
    with open(SCORES_FILE, "w") as file:
        json.dump(scores, file)
# Mostrar texto en la pantalla
def draw_text(screen, text, font, color, x, y, center=False):
    rendered_text = font.render(text, True, color)
    if center:
        x -= rendered_text.get_width() // 2
        y -= rendered_text.get_height() // 2
    screen.blit(rendered_text, (x, y))

# Detectar clic en botones
def is_button_clicked(event, button_rect):
    if event.type == pygame.MOUSEBUTTONDOWN:
        if button_rect.collidepoint(event.pos):
            return True
    return False

# Mostrar menú principal
def show_main_menu(screen, font):
    screen.fill((30, 30, 30))
    draw_text(screen, "LABERINTO", font, pygame.Color('white'), 400, 80, center=True)

    # Botones
    buttons = {
        "new_game": pygame.Rect(300, 200, 200, 50),
        "continue": pygame.Rect(300, 300, 200, 50),
        "exit": pygame.Rect(300, 400, 200, 50)
    }

    for key, rect in buttons.items():
        pygame.draw.rect(screen, pygame.Color('dodgerblue'), rect)

    draw_text(screen, "Iniciar Partida", font, pygame.Color('white'), 400, 225, center=True)
    draw_text(screen, "Continuar Partida", font, pygame.Color('white'), 400, 325, center=True)
    draw_text(screen, "Salir", font, pygame.Color('white'), 400, 425, center=True)

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if is_button_clicked(event, buttons["new_game"]):
                return "new_game"
            if is_button_clicked(event, buttons["continue"]):
                return "continue"
            if is_button_clicked(event, buttons["exit"]):
                pygame.quit()
                exit()

# Mostrar menú de partidas guardadas
def show_saved_games(screen, font, high_scores):
    screen.fill((30, 30, 30))
    draw_text(screen, "Partidas Guardadas", font, pygame.Color('white'), 400, 50, center=True)

    buttons = []
    for i, score in enumerate(high_scores):
        y_position = 120 + i * 50
        button_rect = pygame.Rect(200, y_position, 400, 40)
        pygame.draw.rect(screen, pygame.Color('dodgerblue'), button_rect)
        draw_text(screen, f"{i + 1}. {score['name']} - {score['score']} (Nivel: {score['level']})", font, pygame.Color('white'), 400, y_position + 20, center=True)
        buttons.append((button_rect, i))

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            for button, index in buttons:
                if is_button_clicked(event, button):
                    return index
# Menú antes de cada nivel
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

# Jugar el laberinto
def play_maze():
    pygame.init()

    high_scores = load_scores()
    font = pygame.font.Font(None, 36)
    screen = pygame.display.set_mode((800, 600))
    clock = pygame.time.Clock()

    action = show_main_menu(screen, font)

    if action == "continue":
        if high_scores:
            selected_index = show_saved_games(screen, font, high_scores)
            selected_game = high_scores[selected_index]
            player_name = selected_game['name']
            total_score = selected_game['score']
            start_level = selected_game.get('level', 1)
        else:
            screen.fill((30, 30, 30))
            draw_text(screen, "No hay partidas guardadas", font, pygame.Color('white'), 400, 300, center=True)
            pygame.display.flip()
            time.sleep(2)
            return play_maze()
    else:
        # Solicitar el nombre del jugador para nueva partida
        input_box = pygame.Rect(200, 250, 400, 50)
        color_inactive = pygame.Color('lightskyblue3')
        color_active = pygame.Color('dodgerblue2')
        color = color_inactive
        active = False
        text = ''

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if input_box.collidepoint(event.pos):
                        active = not active
                    else:
                        active = False
                    color = color_active if active else color_inactive
                if event.type == pygame.KEYDOWN:
                    if active:
                        if event.key == pygame.K_RETURN:
                            player_name = text[:15]
                            break
                        elif event.key == pygame.K_BACKSPACE:
                            text = text[:-1]
                        else:
                            text += event.unicode

            screen.fill((30, 30, 30))
            draw_text(screen, "Ingresa tu nombre y presiona Enter:", font, pygame.Color('white'), 400, 200, center=True)
            pygame.draw.rect(screen, color, input_box, 2)
            txt_surface = font.render(text, True, pygame.Color('white'))
            screen.blit(txt_surface, (input_box.x + 5, input_box.y + 5))
            input_box.w = max(400, txt_surface.get_width() + 10)
            if len(text) >= 15:
                draw_text(screen, "Límite de caracteres alcanzado", font, pygame.Color('red'), 400, 320, center=True)
            pygame.display.flip()
            clock.tick(30)

            if 'player_name' in locals():
                break

        total_score = 0
        start_level = 1

    for level in range(start_level, 101):  # 100 niveles
        show_level_menu(screen, font, player_name, total_score, level)

        size = 21 + (level // 10) * 10
        maze, start, end = generate_maze(size)

        cell_size = min(800 // size, 30)
        width, height = size * cell_size, size * cell_size
        screen = pygame.display.set_mode((width, height))

        BLACK = (0, 0, 0)
        WHITE = (255, 255, 255)
        RED = (255, 0, 0)
        GREEN = (0, 255, 0)
        BLUE = (0, 0, 255)

        player_pos = list(start)
        start_time = time.time()
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    save_scores(high_scores)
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
                score = max(0, int(1000 / (elapsed_time * level)))
                total_score += score
                high_scores.append({"name": player_name, "score": total_score, "level": level})
                high_scores = sorted(high_scores, key=lambda x: x["score"], reverse=True)[:10]
                save_scores(high_scores)
                running = False

            screen.fill(BLACK)
            for x in range(size):
                for y in range(size):
                    if (x, y) == start:
                        color = GREEN
                    elif (x, y) == end:
                        color = BLUE
                    else:
                        color = WHITE if maze[x][y] == 0 else BLACK
                    pygame.draw.rect(screen, color, (y * cell_size, x * cell_size, cell_size, cell_size))

            pygame.draw.rect(screen, RED, (player_pos[1] * cell_size, player_pos[0] * cell_size, cell_size, cell_size))

            draw_text(screen, f"Nivel: {level}", font, WHITE, 10, 10)
            draw_text(screen, f"Puntaje Total: {total_score}", font, WHITE, 10, 40)

            pygame.display.flip()
            clock.tick(10)

    screen = pygame.display.set_mode((800, 600))
    screen.fill((30, 30, 30))
    draw_text(screen, "¡Juego terminado!", font, pygame.Color('white'), 400, 200, center=True)
    draw_text(screen, "Gracias por jugar", font, pygame.Color('white'), 400, 250, center=True)
    pygame.display.flip()
    time.sleep(5)
    pygame.quit()

if __name__ == "__main__":
    play_maze()
