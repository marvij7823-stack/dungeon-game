import pygame
import sys
import math
import os

# Ініціалізація Pygame
pygame.init()

# Налаштування вікна
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Top-Down Dungeon")
clock = pygame.time.Clock()

# Кольори
BG_COLOR = (40, 40, 40)
WALL_COLOR = (80, 80, 80)
ENEMY_COLOR = (200, 50, 50)
EXIT_COLOR = (50, 200, 50)
ATTACK_COLOR = (255, 255, 255)
TEXT_COLOR = (255, 255, 255)

# --- АВТОМАТИЧНЕ СТВОРЕННЯ ASSETS ---
ASSETS_DIR = "assets/images"
PLAYER_IMG_PATH = os.path.join(ASSETS_DIR, "player.png")

if not os.path.exists(ASSETS_DIR):
    os.makedirs(ASSETS_DIR)

# Створюємо простий спрайт гравця, якщо його немає
if not os.path.exists(PLAYER_IMG_PATH):
    temp_surface = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.rect(temp_surface, (50, 150, 250), (0, 0, 40, 40), border_radius=8)
    pygame.draw.circle(temp_surface, (255, 255, 255), (20, 20), 10) # "Око" або центр
    pygame.image.save(temp_surface, PLAYER_IMG_PATH)
# ------------------------------------

# Завантаження спрайту
player_img = pygame.image.load(PLAYER_IMG_PATH)

class Player:
    def __init__(self):
        self.image = player_img
        self.rect = self.image.get_rect(center=(100, HEIGHT // 2))
        self.speed = 5
        self.health = 3
        self.attack_radius = 80
        self.is_attacking = False
        self.attack_timer = 0
        self.invincible = False
        self.invincible_timer = 0

    def move(self, keys, walls):
        dx, dy = 0, 0
        if keys[pygame.K_a]: dx = -self.speed
        if keys[pygame.K_d]: dx = self.speed
        if keys[pygame.K_w]: dy = -self.speed
        if keys[pygame.K_s]: dy = self.speed

        # Рух по X та перевірка стін
        self.rect.x += dx
        for wall in walls:
            if self.rect.colliderect(wall):
                if dx > 0: self.rect.right = wall.left
                if dx < 0: self.rect.left = wall.right

        # Рух по Y та перевірка стін
        self.rect.y += dy
        for wall in walls:
            if self.rect.colliderect(wall):
                if dy > 0: self.rect.bottom = wall.top
                if dy < 0: self.rect.top = wall.bottom

        # Межі екрану
        self.rect.clamp_ip(screen.get_rect())

    def draw(self, surface):
        # Блимання при невразливості (отриманні урону)
        if self.invincible and (pygame.time.get_ticks() // 100) % 2 == 0:
            pass
        else:
            surface.blit(self.image, self.rect)
        
        # Малюємо ефект атаки
        if self.is_attacking:
            pygame.draw.circle(surface, ATTACK_COLOR, self.rect.center, self.attack_radius, 2)

    def attack(self, enemies):
        self.is_attacking = True
        self.attack_timer = pygame.time.get_ticks()
        for enemy in enemies[:]:
            dist = math.hypot(self.rect.centerx - enemy.rect.centerx, self.rect.centery - enemy.rect.centery)
            if dist <= self.attack_radius:
                enemies.remove(enemy)

class Enemy:
    def __init__(self, x, y, speed, patrol_dist):
        self.rect = pygame.Rect(x, y, 40, 40)
        self.start_x = x
        self.speed = speed
        self.patrol_dist = patrol_dist
        self.direction = 1

    def move(self):
        self.rect.x += self.speed * self.direction
        if abs(self.rect.x - self.start_x) > self.patrol_dist:
            self.direction *= -1

    def draw(self, surface):
        pygame.draw.rect(surface, ENEMY_COLOR, self.rect, border_radius=5)

def draw_text(text, font, color, surface, x, y):
    textobj = font.render(text, True, color)
    textrect = textobj.get_rect(center=(x, y))
    surface.blit(textobj, textrect)

def main():
    player = Player()
    
    # Стіни (зверху і знизу)
    walls = [
        pygame.Rect(0, 0, WIDTH, 100),         # Верхня стіна
        pygame.Rect(0, HEIGHT - 100, WIDTH, 100) # Нижня стіна
    ]
    
    # Зона виходу
    exit_rect = pygame.Rect(WIDTH - 80, HEIGHT // 2 - 40, 80, 80)
    
    # Вороги (X, Y, швидкість, дистанція патрулювання)
    enemies = [
        Enemy(300, 200, 3, 100),
        Enemy(450, 350, 4, 150),
        Enemy(600, 250, 2, 80)
    ]

    font = pygame.font.SysFont(None, 48)
    game_state = "playing" # "playing", "win", "lose"

    while True:
        current_time = pygame.time.get_ticks()
        screen.fill(BG_COLOR)

        # Обробка подій
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and game_state == "playing":
                    player.attack(enemies)
                if event.key == pygame.K_r and game_state != "playing":
                    main() # Перезапуск гри

        if game_state == "playing":
            # Керування
            keys = pygame.key.get_pressed()
            player.move(keys, walls)

            # Таймер атаки
            if player.is_attacking and current_time - player.attack_timer > 150:
                player.is_attacking = False

            # Таймер невразливості
            if player.invincible and current_time - player.invincible_timer > 1000:
                player.invincible = False

            # Оновлення ворогів та перевірка колізій
            for enemy in enemies:
                enemy.move()
                
                if player.rect.colliderect(enemy.rect) and not player.invincible:
                    # ТАКТИКА: Перевіряємо, з якого боку гравець.
                    # Якщо відстань по X більша за відстань по Y -> гравець збоку.
                    dx = abs(player.rect.centerx - enemy.rect.centerx)
                    dy = abs(player.rect.centery - enemy.rect.centery)
                    
                    if dx > dy: # Атака зліва/справа пройшла успішно
                        player.health -= 1
                        player.invincible = True
                        player.invincible_timer = current_time
                        if player.health <= 0:
                            game_state = "lose"

            # Перевірка перемоги
            if player.rect.colliderect(exit_rect):
                game_state = "win"

        # --- МАЛЮВАННЯ ---
        # Малюємо стіни
        for wall in walls:
            pygame.draw.rect(screen, WALL_COLOR, wall)
        
        # Малюємо вихід
        pygame.draw.rect(screen, EXIT_COLOR, exit_rect)
        draw_text("EXIT", pygame.font.SysFont(None, 24), (0,0,0), screen, exit_rect.centerx, exit_rect.centery)

        # Малюємо ворогів
        for enemy in enemies:
            enemy.draw(screen)

        # Малюємо гравця
        player.draw(screen)

        # Інтерфейс здоров'я
        draw_text(f"HP: {player.health}", pygame.font.SysFont(None, 36), TEXT_COLOR, screen, 60, 40)

        # Екрани перемоги / поразки
        if game_state == "win":
            draw_text("YOU WIN!", font, EXIT_COLOR, screen, WIDTH//2, HEIGHT//2 - 20)
            draw_text("Press 'R' to Restart", pygame.font.SysFont(None, 36), TEXT_COLOR, screen, WIDTH//2, HEIGHT//2 + 20)
        elif game_state == "lose":
            draw_text("GAME OVER", font, ENEMY_COLOR, screen, WIDTH//2, HEIGHT//2 - 20)
            draw_text("Press 'R' to Restart", pygame.font.SysFont(None, 36), TEXT_COLOR, screen, WIDTH//2, HEIGHT//2 + 20)

        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()