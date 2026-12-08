import pygame
import sys
import json
import os
import db
from game import play_game

pygame.init()
WIDTH, HEIGHT = 600, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS4 Snake")
clock = pygame.time.Clock()
BASE_DIR = os.path.dirname(__file__)
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")

default_settings = {"snake_color": [40, 200, 80], "grid": True, "sound": True}
try:
    with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
        settings = json.load(file)
except:
    settings = default_settings.copy()


def save_settings():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


def draw_text(value, x, y, size=30):
    image = pygame.font.Font(None, size).render(str(value), True, (245, 245, 245))
    screen.blit(image, image.get_rect(center=(x, y)))


def personal_best(name):
    try:
        return db.get_personal_best(name)
    except:
        return 0


def show_leaderboard():
    screen.fill((20, 25, 35))
    draw_text("TOP 10", 300, 55, 55)
    try:
        rows = db.get_top_scores()
        y = 115
        for i, row in enumerate(rows):
            name, score, level, played_at = row
            draw_text(f"{i+1}. {name}  Score: {score}  Level: {level}", 300, y, 25)
            y += 38
    except:
        draw_text("Database connection failed - check config.py", 300, 260, 25)
    draw_text("Press ESC to go back", 300, 560, 25)



try:
    db.prepare_database()
    database_ok = True
except Exception as error:
    database_ok = False
    print("PostgreSQL connection error:", error)

username = ""
page = "name"
last_result = None
best = 0
running = True

while running:
    screen.fill((20, 25, 35))

    if page == "name":
        draw_text("Enter username:", 300, 220, 48)
        draw_text(username + "|", 300, 290, 38)
        draw_text("Press ENTER", 300, 360, 25)

    elif page == "menu":
        draw_text("SNAKE GAME", 300, 100, 58)
        draw_text("Player: " + username, 300, 155)
        draw_text("1 - Play", 300, 250)
        draw_text("2 - Leaderboard", 300, 310)
        draw_text("3 - Settings", 300, 370)
        draw_text("4 - Quit", 300, 430)

    elif page == "leaderboard":
        show_leaderboard()

    elif page == "settings":
        draw_text("SETTINGS", 300, 100, 55)
        draw_text("1 - Grid: " + str(settings["grid"]), 300, 220)
        draw_text("2 - Sound: " + str(settings["sound"]), 300, 280)
        draw_text("3 - Change snake color", 300, 340)
        draw_text("S - Save and Back", 300, 430)

    elif page == "gameover":
        draw_text("GAME OVER", 300, 170, 60)
        if last_result:
            draw_text("Score: " + str(last_result["score"]), 300, 260)
            draw_text("Level: " + str(last_result["level"]), 300, 310)
            draw_text("Personal best: " + str(best), 300, 360)
        draw_text("R - Retry", 300, 450)
        draw_text("M - Main Menu", 300, 500)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if page == "name":
                if event.key == pygame.K_RETURN and username.strip():
                    username = username.strip()[:50]
                    best = personal_best(username)
                    page = "menu"
                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif event.unicode.isprintable() and len(username) < 50:
                    username += event.unicode

            elif page == "menu":
                if event.key == pygame.K_1:
                    best = personal_best(username)
                    last_result = play_game(screen, clock, settings, best)
                    if last_result:
                        try:
                            db.save_result(username, last_result["score"], last_result["level"])
                            best = personal_best(username)
                        except Exception as error:
                            print("Could not save result:", error)
                        page = "gameover"
                elif event.key == pygame.K_2:
                    page = "leaderboard"
                elif event.key == pygame.K_3:
                    page = "settings"
                elif event.key == pygame.K_4:
                    running = False

            elif page == "leaderboard" and event.key == pygame.K_ESCAPE:
                page = "menu"

            elif page == "settings":
                if event.key == pygame.K_1:
                    settings["grid"] = not settings["grid"]
                elif event.key == pygame.K_2:
                    settings["sound"] = not settings["sound"]
                elif event.key == pygame.K_3:
                    if settings["snake_color"] == [40, 200, 80]:
                        settings["snake_color"] = [60, 140, 255]
                    else:
                        settings["snake_color"] = [40, 200, 80]
                elif event.key == pygame.K_s:
                    save_settings()
                    page = "menu"

            elif page == "gameover":
                if event.key == pygame.K_r:
                    last_result = play_game(screen, clock, settings, best)
                    if last_result:
                        try:
                            db.save_result(username, last_result["score"], last_result["level"])
                            best = personal_best(username)
                        except Exception as error:
                            print("Could not save result:", error)
                        page = "gameover"
                elif event.key == pygame.K_m:
                    page = "menu"

    pygame.display.flip()
    clock.tick(30)

pygame.quit()
sys.exit()
