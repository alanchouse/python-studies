import pygame
import random

WIDTH = 600
HEIGHT = 600
CELL = 20
WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
RED = (180, 30, 30)
YELLOW = (255, 210, 0)
BLUE = (60, 140, 255)


def free_position(snake, obstacles, other_items):
  
    while True:
        position = (
            random.randrange(0, WIDTH, CELL),
            random.randrange(0, HEIGHT, CELL)
        )
        if position not in snake and position not in obstacles and position not in other_items:
            return position


def play_game(screen, clock, settings, personal_best):
    snake = [(300, 300), (280, 300), (260, 300)]
    direction = (CELL, 0)
    score = 0
    level = 1
    foods_eaten = 0
    speed = 8
    obstacles = []

    food = free_position(snake, obstacles, [])
    food_value = random.choice([1, 2, 3])
    food_time = pygame.time.get_ticks()

    poison = free_position(snake, obstacles, [food])
    power = None
    power_kind = ""
    power_born = 0
    active_power = ""
    power_end = 0
    shield = False
    game_over = False

    move_event = pygame.USEREVENT + 1
    pygame.time.set_timer(move_event, 1000 // speed)
    font = pygame.font.Font(None, 26)

    while not game_over:
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return None
              
                if event.key in (pygame.K_UP, pygame.K_w) and direction != (0, CELL):
                    direction = (0, -CELL)
                elif event.key in (pygame.K_DOWN, pygame.K_s) and direction != (0, -CELL):
                    direction = (0, CELL)
                elif event.key in (pygame.K_LEFT, pygame.K_a) and direction != (CELL, 0):
                    direction = (-CELL, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d) and direction != (-CELL, 0):
                    direction = (CELL, 0)

            if event.type == move_event:
                head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
                wall_hit = (head[0] < 0 or head[0] >= WIDTH or
                            head[1] < 0 or head[1] >= HEIGHT)
                body_hit = head in snake[:-1]
                obstacle_hit = head in obstacles

                if wall_hit or body_hit or obstacle_hit:
                    if shield:
                        shield = False
                        if wall_hit:
                            head = (max(0, min(WIDTH - CELL, head[0])),
                                    max(0, min(HEIGHT - CELL, head[1])))
                        elif obstacle_hit:
                            obstacles.remove(head)
                        else:
                            head = snake[-1]
                    else:
                        game_over = True
                        continue

                snake.insert(0, head)

                if head == food:
                    score += food_value
                    foods_eaten += 1
                    food = free_position(snake, obstacles, [poison] + ([power] if power else []))
                    food_value = random.choice([1, 2, 3])
                    food_time = now

                 
                    if foods_eaten % 4 == 0:
                        level += 1
                        speed += 2
                        pygame.time.set_timer(move_event, max(70, 1000 // speed))

                     
                        if level >= 3:
                            for i in range(3):
                                block = free_position(snake, obstacles, [food, poison] + ([power] if power else []))
                                obstacles.append(block)

                elif head == poison:
                    
                    for i in range(3):
                        if len(snake) > 1:
                            snake.pop()
                    if len(snake) <= 1:
                        game_over = True
                    poison = free_position(snake, obstacles, [food] + ([power] if power else []))

                elif power and head == power:
                    active_power = power_kind
                    if power_kind == "Speed":
                        speed += 3
                        power_end = now + 5000
                        pygame.time.set_timer(move_event, max(70, 1000 // speed))
                    elif power_kind == "Slow":
                        speed = max(3, speed - 3)
                        power_end = now + 5000
                        pygame.time.set_timer(move_event, max(70, 1000 // speed))
                    elif power_kind == "Shield":
                        shield = True
                    power = None

                else:
                    snake.pop()

    
        if now - food_time >= 5000:
            food = free_position(snake, obstacles, [poison] + ([power] if power else []))
            food_value = random.choice([1, 2, 3])
            food_time = now

        
        if power is None and random.randint(1, 250) == 1:
            power = free_position(snake, obstacles, [food, poison])
            power_kind = random.choice(["Speed", "Slow", "Shield"])
            power_born = now

        if power and now - power_born >= 8000:
            power = None

       
        if power_end and now >= power_end:
            speed = max(8, speed)
            pygame.time.set_timer(move_event, 1000 // speed)
            power_end = 0
            active_power = ""

      
        screen.fill(BLACK)
        if settings["grid"]:
            for x in range(0, WIDTH, CELL):
                pygame.draw.line(screen, (40, 40, 40), (x, 0), (x, HEIGHT))
            for y in range(0, HEIGHT, CELL):
                pygame.draw.line(screen, (40, 40, 40), (0, y), (WIDTH, y))

        pygame.draw.rect(screen, (40, 200, 80), (food[0], food[1], CELL, CELL))
        pygame.draw.rect(screen, RED, (poison[0], poison[1], CELL, CELL))
        if power:
            color = YELLOW if power_kind == "Speed" else BLUE
            pygame.draw.rect(screen, color, (power[0], power[1], CELL, CELL))
        for block in obstacles:
            pygame.draw.rect(screen, (120, 120, 120), (block[0], block[1], CELL, CELL))

        snake_color = tuple(settings["snake_color"])
        for part in snake:
            pygame.draw.rect(screen, snake_color, (part[0], part[1], CELL, CELL))

        screen.blit(font.render(f"Score: {score}", True, WHITE), (10, 8))
        screen.blit(font.render(f"Level: {level}", True, WHITE), (160, 8))
        screen.blit(font.render(f"Best: {personal_best}", True, WHITE), (280, 8))
        screen.blit(font.render(f"Food: {food_value}", True, WHITE), (440, 8))
        status = "Shield" if shield else (active_power or "None")
        screen.blit(font.render("Power: " + status, True, WHITE), (10, 35))
        pygame.display.flip()
        clock.tick(60)

    return {"score": score, "level": level}
