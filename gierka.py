import pygame
import sys
import random
import os

pygame.init()

# Stałe
WIDTH, HEIGHT = 800, 600
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 100)
BLUE = (80, 150, 255)
YELLOW = (255, 220, 0)
ORANGE = (255, 140, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gierka")
clock = pygame.time.Clock()
font_big = pygame.font.SysFont("Arial", 48, bold=True)
font = pygame.font.SysFont("Arial", 36)
small_font = pygame.font.SysFont("Arial", 24)

# ==================== ŁADOWANIE GRAFIK ====================
ship_img = None
asteroid_img = None
background_game = None
background_end = None

try:
    ship_img = pygame.image.load("ship.png").convert_alpha()
    ship_img = pygame.transform.scale(ship_img, (55, 55))
    print("✓ ship.png")
except: print("⚠ Brak ship.png")

try:
    asteroid_img = pygame.image.load("asteroid.png").convert_alpha()
    asteroid_img = pygame.transform.scale(asteroid_img, (65, 65))
    print("✓ asteroid.png")
except: print("⚠ Brak asteroid.png")

try:
    background_game = pygame.image.load("background.png").convert()
    background_game = pygame.transform.scale(background_game, (WIDTH, HEIGHT))
    print("✓ background.png")
except: print("⚠ Brak background.png")

try:
    background_end = pygame.image.load("background_end.png").convert()
    background_end = pygame.transform.scale(background_end, (WIDTH, HEIGHT))
    print("✓ background_end.png")
except: print("⚠ Brak background_end.png - użyję background.png")

HIGHSCORE_FILE = "highscore.txt"

def load_highscore():
    if os.path.exists(HIGHSCORE_FILE):
        try:
            with open(HIGHSCORE_FILE, "r") as f:
                return int(f.read().strip())
        except:
            return 0
    return 0

def save_highscore(score):
    highscore = load_highscore()
    if score > highscore:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))

# KLASY (skrócone dla czytelności)
class Player:
    def __init__(self):
        self.width = 55
        self.height = 55
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 110
        self.base_speed = 7
        self.speed = self.base_speed
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.shield = False
        self.shield_timer = 0
        self.ammo = 15

    def update(self, keys):
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]: self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: self.y += self.speed

        self.x = max(0, min(WIDTH - self.width, self.x))
        self.y = max(0, min(HEIGHT - self.height - 20, self.y))
        self.rect.topleft = (self.x, self.y)

        if self.shield:
            self.shield_timer -= 1
            if self.shield_timer <= 0: self.shield = False

    def draw(self):
        if ship_img:
            screen.blit(ship_img, (self.x, self.y))
        else:
            points = [(self.x + 27, self.y), (self.x, self.y + 48), (self.x + 17, self.y + 38),
                      (self.x + 37, self.y + 38), (self.x + 54, self.y + 48)]
            pygame.draw.polygon(screen, BLUE, points)
            pygame.draw.polygon(screen, GREEN, points, 3)
            pygame.draw.circle(screen, WHITE, (int(self.x + 27), int(self.y + 22)), 13)
        if self.shield:
            pygame.draw.circle(screen, YELLOW, (int(self.x + 27), int(self.y + 27)), 35, 4)

class Bullet:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 12
        self.rect = pygame.Rect(x-3, y-8, 6, 16)

    def update(self):
        self.y -= self.speed
        self.rect.y = self.y

    def draw(self):
        pygame.draw.rect(screen, YELLOW, (self.x-3, self.y, 6, 18))
        pygame.draw.rect(screen, WHITE, (self.x-1, self.y, 2, 18))

    def off_screen(self):
        return self.y < -10

class Asteroid:
    def __init__(self, speed_multiplier=1.0, side=False):
        self.radius = random.randint(20, 38)
        self.side = side
        self.speed = random.uniform(3.8, 7.5) * speed_multiplier
        self.angle = 0
        if self.side:
            self.y = random.randint(60, HEIGHT - 100)
            if random.random() < 0.5:
                self.x = -self.radius * 2
                self.vx = self.speed
                self.vy = random.uniform(-1.8, 1.8)
            else:
                self.x = WIDTH + self.radius * 2
                self.vx = -self.speed
                self.vy = random.uniform(-1.8, 1.8)
        else:
            self.x = random.randint(self.radius, WIDTH - self.radius)
            self.y = -self.radius * 2
            self.vx = random.uniform(-1.5, 1.5)
            self.vy = self.speed
        self.rect = pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius*2, self.radius*2)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.angle += 3
        self.rect.topleft = (self.x - self.radius, self.y - self.radius)

    def draw(self):
        if asteroid_img:
            rotated = pygame.transform.rotate(asteroid_img, self.angle)
            rect = rotated.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(rotated, rect.topleft)
        else:
            center = (int(self.x), int(self.y))
            pygame.draw.circle(screen, (90, 90, 95), center, self.radius)

    def off_screen(self):
        return (self.y > HEIGHT + self.radius*2 or self.x < -self.radius*2 or self.x > WIDTH + self.radius*2)

class PowerUp:
    def __init__(self):
        self.x = random.randint(30, WIDTH-30)
        self.y = -30
        self.type = random.choice(["shield", "life", "ammo"])
        self.speed = 3.5
        self.rect = pygame.Rect(self.x-15, self.y-15, 30, 30)

    def update(self):
        self.y += self.speed
        self.rect.y = self.y

    def draw(self):
        colors = {"shield": YELLOW, "life": RED, "ammo": (0, 200, 255)}
        texts = {"shield": "S", "life": "+", "ammo": "A"}
        color = colors[self.type]
        text = texts[self.type]
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), 16)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 16, 3)
        draw_text(text, small_font, BLACK, self.x, self.y, center=True)

    def off_screen(self):
        return self.y > HEIGHT + 30

class Explosion:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.particles = []
        self.life = 45
        for _ in range(35):
            angle = random.uniform(0, 360)
            speed = random.uniform(1.5, 5.5)
            vec = pygame.math.Vector2(1, 0).rotate(angle)
            self.particles.append({'x': self.x, 'y': self.y,
                'vx': speed * vec.x, 'vy': speed * vec.y,
                'life': random.randint(20, 45),
                'color': random.choice([(255,180,0),(255,80,0),(255,255,100),(200,200,200)])
            })

    def update(self):
        self.life -= 1
        for p in self.particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1
            p['vx'] *= 0.97
            p['vy'] *= 0.97
            if p['life'] <= 0:
                self.particles.remove(p)

    def draw(self):
        for p in self.particles:
            size = max(1, int(5 * (p['life'] / 45)))
            alpha = int(200 * (p['life'] / 45))
            s = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*p['color'], alpha), (size, size), size)
            screen.blit(s, (p['x'] - size, p['y'] - size))

def draw_text(text, font, color, x, y, center=True):
    img = font.render(text, True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(img, rect)

# Główna pętla
def main():
    player = Player()
    asteroids = []
    powerups = []
    bullets = []
    explosions = []
    score = 0
    lives = 3
    highscore = load_highscore()
    game_state = "MENU"
    difficulty_timer = 0
    asteroid_timer = 0
    powerup_timer = 0
    speed_multiplier = 1.0
    shoot_timer = 0

    running = True
    while running:
        clock.tick(FPS)
        keys = pygame.key.get_pressed()
        shoot_timer += 1

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if (game_state == "MENU" or game_state == "GAME_OVER") and event.key == pygame.K_SPACE:
                    if game_state == "GAME_OVER":
                        game_state = "MENU"
                    else:
                        game_state = "PLAYING"
                        player = Player()
                        asteroids.clear()
                        powerups.clear()
                        bullets.clear()
                        explosions.clear()
                        score = 0
                        lives = 3
                        difficulty_timer = 0
                        speed_multiplier = 1.0

        # === TŁO ===
        if game_state == "GAME_OVER":
            if background_end:
                screen.blit(background_end, (0, 0))
            elif background_game:
                screen.blit(background_game, (0, 0))
            else:
                screen.fill((10, 0, 30))
        else:
            if background_game:
                screen.blit(background_game, (0, 0))
            else:
                screen.fill((5, 0, 20))

        if game_state == "MENU":
            draw_text("GIERKA", font_big, YELLOW, WIDTH//2, HEIGHT//2 - 100)
            draw_text("Naciśnij SPACJĘ aby rozpocząć", small_font, WHITE, WIDTH//2, HEIGHT//2 + 30)
            draw_text(f"Najlepszy wynik: {highscore}", small_font, WHITE, WIDTH//2, HEIGHT//2 + 80)
            draw_text("Sterowanie: WASD + SPACJA = strzał", small_font, WHITE, WIDTH//2, HEIGHT//2 + 120)

        elif game_state == "PLAYING":
            player.update(keys)
            player.draw()

            if keys[pygame.K_SPACE] and shoot_timer > 8 and player.ammo > 0:
                bullets.append(Bullet(player.x + 27, player.y + 5))
                player.ammo -= 1
                shoot_timer = 0

            # Asteroidy
            asteroid_timer += 1
            if asteroid_timer >= max(12, 35 - (difficulty_timer // 180)):
                side_spawn = (score > 1000 and random.random() < 0.4)
                asteroids.append(Asteroid(speed_multiplier, side=side_spawn))
                asteroid_timer = 0

            # Powerupy
            powerup_timer += 1
            if powerup_timer > 250 and random.random() < 0.022:
                powerups.append(PowerUp())
                powerup_timer = 0

            # Aktualizacja obiektów...
            for bullet in bullets[:]:
                bullet.update()
                bullet.draw()
                if bullet.off_screen(): bullets.remove(bullet)

            for asteroid in asteroids[:]:
                asteroid.update()
                asteroid.draw()

                for bullet in bullets[:]:
                    if bullet.rect.colliderect(asteroid.rect):
                        explosions.append(Explosion(asteroid.x, asteroid.y))
                        bullets.remove(bullet)
                        asteroids.remove(asteroid)
                        score += 10
                        break

                if player.rect.colliderect(asteroid.rect):
                    if not player.shield:
                        explosions.append(Explosion(asteroid.x, asteroid.y))
                        lives -= 1
                        asteroids.remove(asteroid)
                        if lives <= 0:
                            explosions.append(Explosion(player.x + 27, player.y + 27))
                            game_state = "GAME_OVER"
                            save_highscore(score)
                            highscore = load_highscore()
                            continue
                    else:
                        explosions.append(Explosion(asteroid.x, asteroid.y))
                        asteroids.remove(asteroid)

                if asteroid.off_screen():
                    asteroids.remove(asteroid)

            for pu in powerups[:]:
                pu.update()
                pu.draw()
                if player.rect.colliderect(pu.rect):
                    if pu.type == "shield":
                        player.shield = True
                        player.shield_timer = 320
                    elif pu.type == "life":
                        lives = min(lives + 1, 5)
                    else:
                        player.ammo += 20
                    powerups.remove(pu)
                elif pu.off_screen():
                    powerups.remove(pu)

            for explosion in explosions[:]:
                explosion.update()
                explosion.draw()
                if explosion.life <= 0:
                    explosions.remove(explosion)

            score += 1 if pygame.time.get_ticks() % 4 == 0 else 0

            difficulty_timer += 1
            if difficulty_timer % (7 * FPS) == 0:
                speed_multiplier += 0.3
                player.speed = player.base_speed + (speed_multiplier - 1) * 2.2

            draw_text(f"Wynik: {score}", small_font, WHITE, 20, 15, center=False)
            draw_text(f"Życia: {lives}", small_font, RED, WIDTH - 160, 15, center=False)
            draw_text(f"Amunicja: {player.ammo}", small_font, YELLOW, WIDTH//2 - 60, 15, center=False)

        elif game_state == "GAME_OVER":
            draw_text("KONIEC TYCH GIEREK", font_big, RED, WIDTH//2, HEIGHT//2 - 100)
            draw_text(f"Twój wynik: {score}", font, WHITE, WIDTH//2, HEIGHT//2 - 20)
            draw_text(f"Najlepszy wynik: {highscore}", font, YELLOW, WIDTH//2, HEIGHT//2 + 30)
            draw_text("Naciśnij SPACJĘ aby wrócić do menu", small_font, WHITE, WIDTH//2, HEIGHT//2 + 90)

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()