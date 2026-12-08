import pygame
import random
import sys
from persistence import load_settings, save_settings, load_scores, save_score

pygame.init()
WIDTH, HEIGHT = 800, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("TSIS3 Racer")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 30)
big_font = pygame.font.Font(None, 62)

settings = load_settings()
username = ""
page = "name"
scores = load_scores()
last_result = None


def draw_text(value, x, y, size=30, color=(245, 245, 245)):
    image = pygame.font.Font(None, size).render(str(value), True, color)
    screen.blit(image, image.get_rect(center=(x, y)))


def draw_button(label, rect):
    color = (230, 190, 40) if rect.collidepoint(pygame.mouse.get_pos()) else (90, 100, 115)
    pygame.draw.rect(screen, color, rect, border_radius=8)
    draw_text(label, rect.centerx, rect.centery, 28, (20, 20, 20))


def race():
    
    car_colors = {"blue": (40, 120, 240), "red": (230, 50, 50),
                  "green": (40, 190, 90), "yellow": (240, 210, 30)}
    player = pygame.Rect(370, 560, 55, 90)
    traffic = []
    hazards = []
    powers = []
    coins = 0
    distance = 0
    speed = {"Easy": 4, "Normal": 5, "Hard": 7}[settings["difficulty"]]
    finish = {"Easy": 1000, "Normal": 1500, "Hard": 2000}[settings["difficulty"]]
    shield = False
    repair = 0
    nitro_until = 0
    active_name = "None"
    spawn_time = 0
    hazard_time = 0
    power_time = 0
    coin_time = 0
    coin_item = None
    coin_value = 1
    road_line = 0
    crashed = False
    result_reason = "Game Over"

    while not crashed:
        dt = clock.tick(60)
        now = pygame.time.get_ticks()
        spawn_time += dt
        hazard_time += dt
        power_time += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player.x -= 7
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player.x += 7
        player.left = max(190, player.left)
        player.right = min(610, player.right)

        current_speed = speed + (4 if now < nitro_until else 0)

  
        if spawn_time > max(400, 1300 - int(distance / 3)):
            spawn_time = 0
            x = random.choice([220, 325, 430, 535])
            if abs(x - player.x) > 75:
                traffic.append(pygame.Rect(x, -110, 55, 90))

       
        if hazard_time > max(700, 2200 - int(distance)):
            hazard_time = 0
            kind = random.choice(["oil", "barrier", "bump", "nitro_strip"])
            x = random.choice([220, 325, 430, 535])
            hazards.append({"rect": pygame.Rect(x, -45, 45, 45), "kind": kind})

     
        coin_time += dt
        if coin_item is None and coin_time > 1800:
            coin_time = 0
            coin_x = random.choice([230, 335, 440, 545])
            # Не создаём монету прямо рядом с машиной игрока
            if abs(coin_x - player.x) > 70:
                coin_item = pygame.Rect(coin_x, -30, 28, 28)
                coin_value = random.choice([1, 2, 5])

        if coin_item:
            coin_item.y += current_speed
            if coin_item.top > HEIGHT:
                coin_item = None


        if power_time > 5000 and len(powers) == 0:
            power_time = 0
            kind = random.choice(["Nitro", "Shield", "Repair"])
            x = random.choice([220, 325, 430, 535])
            powers.append({"rect": pygame.Rect(x, -40, 38, 38),
                           "kind": kind, "time": now})

        for item in traffic:
            item.y += current_speed + 2
        for item in hazards:
            item["rect"].y += current_speed
        for item in powers:
            item["rect"].y += current_speed

        traffic = [item for item in traffic if item.y < HEIGHT + 100]
        hazards = [item for item in hazards if item["rect"].y < HEIGHT + 60]
        powers = [item for item in powers if item["rect"].y < HEIGHT and now - item["time"] < 8000]

       
        for item in traffic[:]:
            if player.colliderect(item):
                if shield:
                    shield = False
                    traffic.remove(item)
                elif repair > 0:
                    repair -= 1
                    traffic.remove(item)
                else:
                    crashed = True
                    result_reason = "Traffic crash"

        
        for item in hazards[:]:
            if player.colliderect(item["rect"]):
                kind = item["kind"]
                if kind == "nitro_strip":
                    nitro_until = now + 3500
                    active_name = "Nitro"
                    hazards.remove(item)
                elif kind == "oil":
                    player.x = max(190, min(555, player.x + random.choice([-55, 55])))
                    hazards.remove(item)
                elif kind == "bump":
                    speed = max(3, speed - 1)
                    hazards.remove(item)
                elif shield:
                    shield = False
                    hazards.remove(item)
                elif repair > 0:
                    repair -= 1
                    hazards.remove(item)
                else:
                    crashed = True
                    result_reason = "Obstacle crash"

        
        if coin_item and player.colliderect(coin_item):
            coins += coin_value
            coin_item = None

        
        for item in powers[:]:
            if player.colliderect(item["rect"]):
                active_name = item["kind"]
                if active_name == "Nitro":
                    nitro_until = now + 4000
                elif active_name == "Shield":
                    shield = True
                elif active_name == "Repair":
                    repair += 1
                powers.remove(item)

        distance += current_speed / 60
        if distance >= finish:
            crashed = True
            result_reason = "FINISH"

       
        screen.fill((35, 140, 55))
        pygame.draw.rect(screen, (55, 55, 55), (180, 0, 440, HEIGHT))
        pygame.draw.line(screen, (255, 255, 255), (180, 0), (180, HEIGHT), 5)
        pygame.draw.line(screen, (255, 255, 255), (620, 0), (620, HEIGHT), 5)
        road_line = (road_line + current_speed) % 80
        for y in range(-80, HEIGHT, 80):
            for x in [295, 400, 505]:
                pygame.draw.rect(screen, (230, 230, 230), (x, y + road_line, 6, 40))

        for item in hazards:
            color = {"oil": (15, 15, 15), "barrier": (240, 110, 20),
                     "bump": (230, 230, 230), "nitro_strip": (20, 180, 240)}[item["kind"]]
            pygame.draw.rect(screen, color, item["rect"], border_radius=5)

        for item in traffic:
            pygame.draw.rect(screen, (210, 45, 45), item, border_radius=8)
        if coin_item:
            pygame.draw.circle(screen, (255, 215, 0), coin_item.center, 14)
            pygame.draw.circle(screen, (90, 70, 0), coin_item.center, 14, 2)
            draw_text(str(coin_value), coin_item.centerx, coin_item.centery, 22, (20, 20, 20))

        for item in powers:
            color = {"Nitro": (20, 180, 240), "Shield": (100, 100, 255),
                     "Repair": (50, 220, 100)}[item["kind"]]
            pygame.draw.rect(screen, color, item["rect"], border_radius=7)
            draw_text(item["kind"][0], item["rect"].centerx, item["rect"].centery, 25)

        pygame.draw.rect(screen, car_colors[settings["car_color"]], player, border_radius=8)

        score = int(coins * 10 + distance)
        draw_text(f"Score: {score}", 80, 22, 27)
        draw_text(f"Coins: {coins}", 80, 52, 27)
        draw_text(f"Distance: {int(distance)} / {finish} m", 160, 82, 27)
        power_text = "Shield" if shield else active_name
        if repair:
            power_text += f" | Repair x{repair}"
        if now < nitro_until:
            power_text += f" {max(0, (nitro_until-now)//1000)}s"
        draw_text("Power: " + power_text, 130, 112, 25)
        pygame.display.flip()

    final_score = int(coins * 10 + distance)
    save_score(username, final_score, int(distance))
    return {"score": final_score, "distance": int(distance), "coins": coins,
            "reason": result_reason}


running = True
while running:
    screen.fill((25, 35, 50))
    mouse = pygame.mouse.get_pos()

    if page == "name":
        draw_text("Enter your name", 400, 220, 55)
        draw_text(username + "|", 400, 300, 40)
        draw_text("Press ENTER", 400, 370, 28)

    elif page == "menu":
        draw_text("RACER", 400, 100, 70)
        draw_text("Player: " + username, 400, 160, 30)
        menu_buttons = {
            "Play": pygame.Rect(290, 220, 220, 50),
            "Leaderboard": pygame.Rect(290, 285, 220, 50),
            "Settings": pygame.Rect(290, 350, 220, 50),
            "Quit": pygame.Rect(290, 415, 220, 50)
        }
        for name, rect in menu_buttons.items():
            draw_button(name, rect)

    elif page == "leaderboard":
        draw_text("TOP 10", 400, 70, 60)
        for i, item in enumerate(load_scores()[:10]):
            draw_text(f"{i+1}. {item['name']}  {item['score']} pts  {item['distance']} m",
                      400, 140 + i * 38, 27)
        back = pygame.Rect(320, 610, 160, 45)
        draw_button("Back", back)

    elif page == "settings":
        draw_text("SETTINGS", 400, 80, 60)
        draw_text("Click Sound / Color / Difficulty to change", 400, 150, 25)
        draw_text("Sound: " + str(settings["sound"]), 400, 220)
        draw_text("Car color: " + settings["car_color"], 400, 290)
        draw_text("Difficulty: " + settings["difficulty"], 400, 360)
        back = pygame.Rect(320, 540, 160, 45)
        draw_button("Back", back)

    elif page == "gameover":
        draw_text(last_result["reason"], 400, 180, 58)
        draw_text("Score: " + str(last_result["score"]), 400, 260)
        draw_text("Distance: " + str(last_result["distance"]), 400, 310)
        draw_text("Coins: " + str(last_result["coins"]), 400, 360)
        retry = pygame.Rect(250, 450, 150, 50)
        menu = pygame.Rect(420, 450, 150, 50)
        draw_button("Retry", retry)
        draw_button("Main Menu", menu)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if page == "name":
                if event.key == pygame.K_RETURN and username.strip():
                    page = "menu"
                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif event.unicode.isprintable() and len(username) < 16:
                    username += event.unicode
            elif event.key == pygame.K_ESCAPE:
                if page in ["settings", "leaderboard", "gameover"]:
                    page = "menu"
                elif page == "menu":
                    running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if page == "menu":
                if menu_buttons["Play"].collidepoint(event.pos):
                    last_result = race()
                    if last_result:
                        page = "gameover"
                elif menu_buttons["Leaderboard"].collidepoint(event.pos):
                    page = "leaderboard"
                elif menu_buttons["Settings"].collidepoint(event.pos):
                    page = "settings"
                elif menu_buttons["Quit"].collidepoint(event.pos):
                    running = False
            elif page == "leaderboard" and back.collidepoint(event.pos):
                page = "menu"
            elif page == "settings":
                if pygame.Rect(250, 190, 300, 55).collidepoint(event.pos):
                    settings["sound"] = not settings["sound"]
                elif pygame.Rect(250, 260, 300, 55).collidepoint(event.pos):
                    colors = ["blue", "red", "green", "yellow"]
                    settings["car_color"] = colors[(colors.index(settings["car_color"]) + 1) % 4]
                elif pygame.Rect(250, 330, 300, 55).collidepoint(event.pos):
                    levels = ["Easy", "Normal", "Hard"]
                    settings["difficulty"] = levels[(levels.index(settings["difficulty"]) + 1) % 3]
                elif back.collidepoint(event.pos):
                    with open("settings.json", "w", encoding="utf-8") as file:
                        import json
                        json.dump(settings, file, indent=4)
                    page = "menu"
            elif page == "gameover":
                if retry.collidepoint(event.pos):
                    last_result = race()
                    if last_result:
                        page = "gameover"
                    else:
                        page = "menu"
                elif menu.collidepoint(event.pos):
                    page = "menu"

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
