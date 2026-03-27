import pygame
import random
import sys
import os

pygame.init()
pygame.mixer.init()

# Screen
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Panda Bubble Shooter PRO")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLUE = (135, 206, 250)
BLACK = (0, 0, 0)
RED = (255, 0, 0)

# Load Assets
panda_img = pygame.image.load("panda.png")
panda_img = pygame.transform.scale(panda_img, (80, 80))

shoot_sound = pygame.mixer.Sound("shoot.wav")
burst_sound = pygame.mixer.Sound("burst.wav")

# Fonts
font = pygame.font.SysFont("arial", 30)
big_font = pygame.font.SysFont("arial", 60)

# Panda
panda_x = WIDTH // 2
panda_y = HEIGHT - 90
panda_speed = 7

# Game Variables
arrows = []
bubbles = []
particles = []

arrow_speed = 10
bubble_radius = 25
bubble_speed = 2

score = 0
lives = 3

# Timer
game_duration = 120
start_time = 0

# High Score
def load_highscore():
    if os.path.exists("highscore.txt"):
        with open("highscore.txt", "r") as f:
            return int(f.read())
    return 0

def save_highscore(new_score):
    with open("highscore.txt", "w") as f:
        f.write(str(new_score))

highscore = load_highscore()

# Bubble spawn event
bubble_spawn = pygame.USEREVENT + 1
pygame.time.set_timer(bubble_spawn, 800)

# Start Menu
def start_menu():
    while True:
        screen.fill(BLUE)

        title = big_font.render("PANDA BUBBLE SHOOTER", True, BLACK)
        start_text = font.render("Press ENTER to Start", True, BLACK)

        screen.blit(title, (WIDTH//2 - 250, HEIGHT//2 - 100))
        screen.blit(start_text, (WIDTH//2 - 140, HEIGHT//2))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return

# Burst Animation (particles)
def create_particles(x, y):
    for _ in range(15):
        particles.append([
            x, y,
            random.randint(-4,4),
            random.randint(-4,4),
            random.randint(3,6)
        ])

# Game Loop
def game():
    global score, lives, bubble_speed, highscore
    running = True
    score = 0
    lives = 3
    bubble_speed = 2

    global start_time
    start_time = pygame.time.get_ticks()

    while running:
        clock.tick(60)
        screen.fill(BLUE)

        elapsed = (pygame.time.get_ticks() - start_time) // 1000
        time_left = max(0, game_duration - elapsed)

        if time_left == 0 or lives <= 0:
            running = False

        # Increase difficulty every 20 seconds
        bubble_speed = 2 + (elapsed // 20)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == bubble_spawn:
                x = random.randint(bubble_radius, WIDTH - bubble_radius)
                bubbles.append([x, HEIGHT])

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    arrows.append([panda_x + 40, panda_y])
                    shoot_sound.play()

        # Movement
        keys = pygame.key.get_pressed()
        global panda_x

        if keys[pygame.K_LEFT] and panda_x > 0:
            panda_x -= panda_speed
        if keys[pygame.K_RIGHT] and panda_x < WIDTH - 80:
            panda_x += panda_speed

        # Move arrows
        for arrow in arrows:
            arrow[1] -= arrow_speed
        arrows[:] = [a for a in arrows if a[1] > 0]

        # Move bubbles
        for bubble in bubbles:
            bubble[1] -= bubble_speed
            if bubble[1] < 0:
                bubbles.remove(bubble)
                lives -= 1

        # Collision
        for arrow in arrows[:]:
            for bubble in bubbles[:]:
                dx = arrow[0] - bubble[0]
                dy = arrow[1] - bubble[1]
                if (dx**2 + dy**2)**0.5 < bubble_radius:
                    arrows.remove(arrow)
                    bubbles.remove(bubble)
                    create_particles(bubble[0], bubble[1])
                    burst_sound.play()
                    score += 10
                    break

        # Update particles
        for p in particles[:]:
            p[0] += p[2]
            p[1] += p[3]
            p[4] -= 1
            if p[4] <= 0:
                particles.remove(p)

        # Draw
        screen.blit(panda_img, (panda_x, panda_y))

        for arrow in arrows:
            pygame.draw.rect(screen, RED, (arrow[0], arrow[1], 5, 15))

        for bubble in bubbles:
            pygame.draw.circle(screen, WHITE, bubble, bubble_radius)

        for p in particles:
            pygame.draw.circle(screen, RED, (int(p[0]), int(p[1])), 3)

        # UI
        screen.blit(font.render(f"Score: {score}", True, BLACK), (10,10))
        screen.blit(font.render(f"Lives: {lives}", True, BLACK), (10,40))
        screen.blit(font.render(f"Time: {time_left}", True, BLACK), (WIDTH-150,10))
        screen.blit(font.render(f"High Score: {highscore}", True, BLACK), (WIDTH-200,40))

        pygame.display.update()

    # Save highscore
    if score > highscore:
        highscore = score
        save_highscore(score)

    game_over()

def game_over():
    while True:
        screen.fill(BLUE)
        over = big_font.render("GAME OVER", True, BLACK)
        score_text = font.render(f"Final Score: {score}", True, BLACK)
        restart = font.render("Press R to Restart or Q to Quit", True, BLACK)

        screen.blit(over, (WIDTH//2 - 150, HEIGHT//2 - 120))
        screen.blit(score_text, (WIDTH//2 - 120, HEIGHT//2 - 50))
        screen.blit(restart, (WIDTH//2 - 200, HEIGHT//2))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game()
                if event.key == pygame.K_q:
                    pygame.quit()
                    sys.exit()

# Start the game
start_menu()
game()
