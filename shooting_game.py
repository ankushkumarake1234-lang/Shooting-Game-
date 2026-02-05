"""
🔫 SHOOTING GAME 🔫
====================
Ek complete 2D Shooting Game - Pygame mein banaya gaya

Features:
- Player movement (WASD controls)
- Shooting system (SPACE to shoot)
- Enemy spawning system
- Health bar with color changes
- Level progression
- Score tracking with high score
- Sound effects aur voice audio
- Beautiful graphics
- Start, Game, aur Game Over screens

Author: Expert Python Game Developer
"""

import pygame
import random
import json
import os
from pygame import mixer

# Pygame initialize karo
pygame.init()
mixer.init()

# ==================== GAME CONSTANTS ====================
# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Colors (RGB format)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 100, 255)
ORANGE = (255, 165, 0)

# Game settings
FPS = 60
PLAYER_SPEED = 5
BULLET_SPEED = 7
INITIAL_ENEMY_SPEED = 2

# File paths
HIGH_SCORE_FILE = "highscore.json"

# ==================== SCREEN SETUP ====================
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("🔫 Shooting Game - Space Battle")
clock = pygame.time.Clock()

# ==================== LOAD/CREATE IMAGES ====================
def create_colored_surface(width, height, color):
    """Agar image nahi hai, toh colored rectangle banao"""
    surf = pygame.Surface((width, height))
    surf.fill(color)
    return surf

# Player image load karo ya banao
try:
    player_img = pygame.image.load("images/player.png")
    player_img = pygame.transform.scale(player_img, (50, 50))
except:
    player_img = create_colored_surface(50, 50, BLUE)

# Enemy image load karo ya banao
try:
    enemy_img = pygame.image.load("images/enemy.png")
    enemy_img = pygame.transform.scale(enemy_img, (50, 50))
except:
    enemy_img = create_colored_surface(50, 50, RED)

# Bullet image load karo ya banao
try:
    bullet_img = pygame.image.load("images/bullet.png")
    bullet_img = pygame.transform.scale(bullet_img, (10, 20))
except:
    bullet_img = create_colored_surface(10, 20, YELLOW)

# Background image load karo ya gradient banao
try:
    background = pygame.image.load("images/background.jpg")
    background = pygame.transform.scale(background, (SCREEN_WIDTH, SCREEN_HEIGHT))
except:
    # Agar background image nahi hai, toh gradient background banao
    background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    for y in range(SCREEN_HEIGHT):
        color_value = int(y / SCREEN_HEIGHT * 50)
        pygame.draw.line(background, (0, 0, color_value), (0, y), (SCREEN_WIDTH, y))

# ==================== FONTS ====================
font_large = pygame.font.Font(None, 74)
font_medium = pygame.font.Font(None, 48)
font_small = pygame.font.Font(None, 36)
font_tiny = pygame.font.Font(None, 24)

# ==================== SOUND EFFECTS ====================
class SoundManager:
    """Sound effects aur voice audio manage karne ke liye"""
    
    def __init__(self):
        self.sounds = {}
        self.load_sounds()
    
    def load_sounds(self):
        """Saare sound files load karo"""
        sound_files = {
            'shoot': 'sounds/shoot.wav',
            'hit': 'sounds/hit.wav',
            'damage': 'sounds/damage.wav',
            'levelup': 'sounds/levelup.wav',
            'gameover': 'sounds/gameover.wav'
        }
        
        for name, path in sound_files.items():
            try:
                self.sounds[name] = mixer.Sound(path)
            except:
                # Agar sound file nahi hai, toh beep sound create karo
                self.sounds[name] = None
    
    def play(self, sound_name):
        """Sound play karo"""
        if sound_name in self.sounds and self.sounds[sound_name]:
            self.sounds[sound_name].play()

# Sound manager initialize karo
sound_manager = SoundManager()

# ==================== PLAYER CLASS ====================
class Player:
    """Player ka spaceship - user isko control karta hai"""
    
    def __init__(self):
        self.image = player_img
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 20
        self.speed = PLAYER_SPEED
        self.max_health = 100
        self.health = self.max_health
        self.alive = True
    
    def move(self, keys):
        """Player ko move karo based on keyboard input"""
        if keys[pygame.K_a] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_d] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_w] and self.rect.top > 0:
            self.rect.y -= self.speed
        if keys[pygame.K_s] and self.rect.bottom < SCREEN_HEIGHT:
            self.rect.y += self.speed
    
    def shoot(self):
        """Bullet create aur return karo"""
        sound_manager.play('shoot')
        return Bullet(self.rect.centerx, self.rect.top)
    
    def take_damage(self, damage):
        """Player ko damage do"""
        self.health -= damage
        sound_manager.play('damage')
        if self.health <= 0:
            self.health = 0
            self.alive = False
    
    def draw(self, surface):
        """Player ko screen par draw karo"""
        if self.alive:
            surface.blit(self.image, self.rect)

# ==================== BULLET CLASS ====================
class Bullet:
    """Player ke bullets"""
    
    def __init__(self, x, y):
        self.image = bullet_img
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = BULLET_SPEED
    
    def update(self):
        """Bullet ko upar move karo"""
        self.rect.y -= self.speed
    
    def is_off_screen(self):
        """Check karo ki bullet screen se bahar gaya ki nahi"""
        return self.rect.bottom < 0
    
    def draw(self, surface):
        """Bullet ko screen par draw karo"""
        surface.blit(self.image, self.rect)

# ==================== ENEMY CLASS ====================
class Enemy:
    """Enemy spaceship - player ko destroy karne ke liye"""
    
    def __init__(self, level):
        self.image = enemy_img
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randint(-100, -40)
        self.speed = INITIAL_ENEMY_SPEED + (level - 1) * 0.5
        self.damage = 10
    
    def update(self):
        """Enemy ko neeche move karo"""
        self.rect.y += self.speed
    
    def is_off_screen(self):
        """Check karo ki enemy screen se neeche chala gaya"""
        return self.rect.top > SCREEN_HEIGHT
    
    def draw(self, surface):
        """Enemy ko screen par draw karo"""
        surface.blit(self.image, self.rect)

# ==================== GAME FUNCTIONS ====================

def draw_health_bar(surface, x, y, health, max_health):
    """
    Health bar draw karo with color changes
    Health kam hone par color red hota jaata hai
    """
    BAR_WIDTH = 200
    BAR_HEIGHT = 20
    
    # Health percentage calculate karo
    health_percentage = health / max_health
    
    # Health ke basis par color decide karo
    if health_percentage > 0.6:
        bar_color = GREEN
    elif health_percentage > 0.3:
        bar_color = YELLOW
    else:
        bar_color = RED
    
    # Background bar (empty health)
    pygame.draw.rect(surface, WHITE, (x, y, BAR_WIDTH, BAR_HEIGHT))
    pygame.draw.rect(surface, BLACK, (x + 2, y + 2, BAR_WIDTH - 4, BAR_HEIGHT - 4))
    
    # Health bar (filled)
    fill_width = int((BAR_WIDTH - 4) * health_percentage)
    pygame.draw.rect(surface, bar_color, (x + 2, y + 2, fill_width, BAR_HEIGHT - 4))
    
    # Health text
    health_text = font_tiny.render(f"HP: {int(health)}/{max_health}", True, WHITE)
    surface.blit(health_text, (x + BAR_WIDTH + 10, y - 2))

def check_collision(rect1, rect2):
    """Do rectangles collide kar rahe hain ki nahi check karo"""
    return rect1.colliderect(rect2)

def load_high_score():
    """High score file se load karo"""
    try:
        if os.path.exists(HIGH_SCORE_FILE):
            with open(HIGH_SCORE_FILE, 'r') as f:
                data = json.load(f)
                return data.get('high_score', 0)
    except:
        pass
    return 0

def save_high_score(score):
    """High score file mein save karo"""
    try:
        with open(HIGH_SCORE_FILE, 'w') as f:
            json.dump({'high_score': score}, f)
    except:
        pass

def draw_text_centered(surface, text, font, color, y):
    """Text ko screen ke center mein draw karo"""
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, y))
    surface.blit(text_surface, text_rect)

def draw_start_screen(surface):
    """Start screen draw karo"""
    surface.blit(background, (0, 0))
    
    # Title with glow effect
    title_shadow = font_large.render("🔫 SHOOTING GAME 🔫", True, BLUE)
    title = font_large.render("🔫 SHOOTING GAME 🔫", True, WHITE)
    surface.blit(title_shadow, title_shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 153)))
    surface.blit(title, title.get_rect(center=(SCREEN_WIDTH // 2, 150)))
    
    draw_text_centered(surface, "Press ENTER to Start", font_medium, GREEN, 300)
    draw_text_centered(surface, "Controls:", font_small, YELLOW, 380)
    draw_text_centered(surface, "WASD - Move | SPACE - Shoot", font_small, WHITE, 420)
    draw_text_centered(surface, "ESC - Quit | R - Restart (in Game Over)", font_small, WHITE, 460)
    
    high_score = load_high_score()
    draw_text_centered(surface, f"High Score: {high_score}", font_medium, ORANGE, 530)

def draw_game_over_screen(surface, final_score, high_score):
    """Game over screen draw karo"""
    surface.blit(background, (0, 0))
    
    # Game Over text with animation effect
    game_over_shadow = font_large.render("GAME OVER", True, RED)
    game_over = font_large.render("GAME OVER", True, WHITE)
    surface.blit(game_over_shadow, game_over_shadow.get_rect(center=(SCREEN_WIDTH // 2 + 3, 153)))
    surface.blit(game_over, game_over.get_rect(center=(SCREEN_WIDTH // 2, 150)))
    
    draw_text_centered(surface, f"Final Score: {final_score}", font_medium, YELLOW, 280)
    draw_text_centered(surface, f"High Score: {high_score}", font_medium, ORANGE, 340)
    
    draw_text_centered(surface, "Press R to Restart", font_small, GREEN, 420)
    draw_text_centered(surface, "Press ESC to Quit", font_small, WHITE, 470)

# ==================== GAME CLASS ====================
class Game:
    """Main game logic aur state management"""
    
    def __init__(self):
        self.reset_game()
        self.high_score = load_high_score()
    
    def reset_game(self):
        """Game ko reset karo - naya game start karne ke liye"""
        self.player = Player()
        self.bullets = []
        self.enemies = []
        self.score = 0
        self.level = 1
        self.enemies_killed_in_level = 0
        self.enemies_per_level = 10
        self.spawn_timer = 0
        self.spawn_delay = 60  # 60 frames = 1 second at 60 FPS
        self.game_state = "START"  # START, PLAYING, GAME_OVER
        self.level_up_timer = 0
    
    def spawn_enemy(self):
        """Naya enemy spawn karo"""
        self.enemies.append(Enemy(self.level))
    
    def check_level_up(self):
        """Check karo ki level up karna hai ki nahi"""
        if self.enemies_killed_in_level >= self.enemies_per_level:
            self.level += 1
            self.enemies_killed_in_level = 0
            self.enemies_per_level += 5  # Har level mein 5 zyada enemies
            self.spawn_delay = max(30, self.spawn_delay - 5)  # Spawn faster (minimum 0.5 sec)
            self.level_up_timer = 180  # 3 seconds display
            sound_manager.play('levelup')
    
    def update(self):
        """Game state ko update karo har frame mein"""
        if self.game_state != "PLAYING":
            return
        
        # Keys get karo
        keys = pygame.key.get_pressed()
        
        # Player ko move karo
        self.player.move(keys)
        
        # Bullets ko update karo
        for bullet in self.bullets[:]:
            bullet.update()
            # Screen se bahar gaye bullets ko remove karo
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
        
        # Enemies ko update karo
        for enemy in self.enemies[:]:
            enemy.update()
            
            # Screen se neeche chale gaye enemies ko remove karo
            if enemy.is_off_screen():
                self.enemies.remove(enemy)
                continue
            
            # Player-Enemy collision check karo
            if check_collision(self.player.rect, enemy.rect):
                self.player.take_damage(enemy.damage)
                self.enemies.remove(enemy)
                
                # Player mar gaya?
                if not self.player.alive:
                    self.game_over()
                continue
            
            # Bullet-Enemy collision check karo
            for bullet in self.bullets[:]:
                if check_collision(bullet.rect, enemy.rect):
                    # Enemy destroy ho gaya!
                    self.enemies.remove(enemy)
                    self.bullets.remove(bullet)
                    self.score += 10
                    self.enemies_killed_in_level += 1
                    sound_manager.play('hit')
                    self.check_level_up()
                    break
        
        # Enemy spawn timer
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_delay:
            self.spawn_enemy()
            self.spawn_timer = 0
        
        # Level up timer
        if self.level_up_timer > 0:
            self.level_up_timer -= 1
    
    def draw(self):
        """Game ko screen par draw karo"""
        # Background draw karo
        screen.blit(background, (0, 0))
        
        if self.game_state == "START":
            draw_start_screen(screen)
        
        elif self.game_state == "PLAYING":
            # Player draw karo
            self.player.draw(screen)
            
            # Bullets draw karo
            for bullet in self.bullets:
                bullet.draw(screen)
            
            # Enemies draw karo
            for enemy in self.enemies:
                enemy.draw(screen)
            
            # HUD (Heads-Up Display) draw karo
            draw_health_bar(screen, 20, 20, self.player.health, self.player.max_health)
            
            # Score display
            score_text = font_small.render(f"Score: {self.score}", True, WHITE)
            screen.blit(score_text, (SCREEN_WIDTH - 200, 20))
            
            # Level display
            level_text = font_small.render(f"Level: {self.level}", True, WHITE)
            screen.blit(level_text, (SCREEN_WIDTH - 200, 60))
            
            # Level progress
            progress_text = font_tiny.render(
                f"Enemies: {self.enemies_killed_in_level}/{self.enemies_per_level}",
                True, WHITE
            )
            screen.blit(progress_text, (SCREEN_WIDTH - 200, 95))
            
            # Level up notification
            if self.level_up_timer > 0:
                level_up_text = font_large.render("LEVEL UP!", True, GREEN)
                text_rect = level_up_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                # Glow effect
                glow = font_large.render("LEVEL UP!", True, YELLOW)
                glow_rect = glow.get_rect(center=(SCREEN_WIDTH // 2 + 2, SCREEN_HEIGHT // 2 + 2))
                screen.blit(glow, glow_rect)
                screen.blit(level_up_text, text_rect)
        
        elif self.game_state == "GAME_OVER":
            draw_game_over_screen(screen, self.score, self.high_score)
    
    def handle_event(self, event):
        """Events handle karo (keyboard input)"""
        if event.type == pygame.KEYDOWN:
            if self.game_state == "START":
                if event.key == pygame.K_RETURN:
                    self.game_state = "PLAYING"
            
            elif self.game_state == "PLAYING":
                if event.key == pygame.K_SPACE:
                    # Bullet shoot karo
                    self.bullets.append(self.player.shoot())
            
            elif self.game_state == "GAME_OVER":
                if event.key == pygame.K_r:
                    # Game restart karo
                    self.reset_game()
                    self.game_state = "PLAYING"
    
    def game_over(self):
        """Game over ho gaya"""
        self.game_state = "GAME_OVER"
        sound_manager.play('gameover')
        
        # High score update karo
        if self.score > self.high_score:
            self.high_score = self.score
            save_high_score(self.high_score)

# ==================== MAIN GAME LOOP ====================
def main():
    """Main game loop - yahan se game start hota hai"""
    game = Game()
    running = True
    
    while running:
        # Events process karo
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                else:
                    game.handle_event(event)
        
        # Game state update karo
        game.update()
        
        # Screen draw karo
        game.draw()
        
        # Display update karo
        pygame.display.flip()
        
        # FPS maintain karo
        clock.tick(FPS)
    
    # Pygame quit karo
    pygame.quit()

# ==================== GAME START ====================
if __name__ == "__main__":
    print("🔫 Shooting Game Starting...")
    print("=" * 50)
    print("Controls:")
    print("  WASD - Move player")
    print("  SPACE - Shoot bullets")
    print("  ENTER - Start game")
    print("  R - Restart (in Game Over)")
    print("  ESC - Quit game")
    print("=" * 50)
    print("Have fun! 🎮")
    print()
    main()
