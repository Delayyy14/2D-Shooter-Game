import sys
import random
import math
import pygame

# Game constants
WIDTH = 800
HEIGHT = 600
FPS = 60

PLAYER_SPEED = 6
BULLET_SPEED = 10
ENEMY_SPEED_MIN = 2
ENEMY_SPEED_MAX = 5
# slower spawn to have fewer regular blocks
ENEMY_SPAWN_TIME = 1200  # milliseconds
MAX_LIVES = 3

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK = (20, 20, 20)
RED = (231, 76, 60)
GREEN = (46, 204, 113)
YELLOW = (241, 196, 15)
CYAN = (26, 188, 156)
BLUE = (52, 152, 219)
GRAY = (120, 120, 120)
PURPLE = (155, 89, 182)
ORANGE = (243, 156, 18)


class Player(pygame.sprite.Sprite):
	def __init__(self):
		super().__init__()
		self.image = pygame.Surface((50, 40), pygame.SRCALPHA)
		# Draw a simple ship
		pygame.draw.polygon(
			self.image,
			CYAN,
			[(0, 40), (25, 0), (50, 40)]
		)
		pygame.draw.rect(self.image, BLUE, (18, 20, 14, 18))
		self.rect = self.image.get_rect()
		self.rect.centerx = WIDTH // 2
		self.rect.bottom = HEIGHT - 20
		self.speed_x = 0
		self.speed_y = 0
		self.lives = MAX_LIVES
		self.hidden = False
		self.hide_timer = 0

	def update(self):
		keys = pygame.key.get_pressed()
		self.speed_x = 0
		self.speed_y = 0
		if keys[pygame.K_LEFT] or keys[pygame.K_a]:
			self.speed_x = -PLAYER_SPEED
		if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
			self.speed_x = PLAYER_SPEED
		if keys[pygame.K_UP] or keys[pygame.K_w]:
			self.speed_y = -PLAYER_SPEED
		if keys[pygame.K_DOWN] or keys[pygame.K_s]:
			self.speed_y = PLAYER_SPEED

		self.rect.x += self.speed_x
		self.rect.y += self.speed_y

		# Keep inside screen
		if self.rect.left < 0:
			self.rect.left = 0
		if self.rect.right > WIDTH:
			self.rect.right = WIDTH
		if self.rect.top < 0:
			self.rect.top = 0
		if self.rect.bottom > HEIGHT:
			self.rect.bottom = HEIGHT

	def shoot(self, all_sprites_group, bullets_group):
		bullet = Bullet(self.rect.centerx, self.rect.top)
		all_sprites_group.add(bullet)
		bullets_group.add(bullet)


class Bullet(pygame.sprite.Sprite):
	def __init__(self, x, y):
		super().__init__()
		self.image = pygame.Surface((6, 14), pygame.SRCALPHA)
		pygame.draw.rect(self.image, YELLOW, (0, 0, 6, 14), border_radius=3)
		self.rect = self.image.get_rect()
		self.rect.centerx = x
		self.rect.bottom = y
		self.speed_y = -BULLET_SPEED

	def update(self):
		self.rect.y += self.speed_y
		# Kill if off screen
		if self.rect.bottom < 0:
			self.kill()


class Enemy(pygame.sprite.Sprite):
	def __init__(self):
		super().__init__()
		w = random.randint(30, 50)
		h = random.randint(20, 40)
		self.image = pygame.Surface((w, h), pygame.SRCALPHA)
		pygame.draw.rect(self.image, RED, (0, 0, w, h), border_radius=6)
		self.rect = self.image.get_rect()
		self.rect.x = random.randint(0, WIDTH - self.rect.width)
		self.rect.y = random.randint(-150, -40)
		self.speed_y = random.randint(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
		self.speed_x = random.randint(-2, 2)

	def update(self):
		self.rect.y += self.speed_y
		self.rect.x += self.speed_x
		# wrap horizontally a bit
		if self.rect.left < 0 or self.rect.right > WIDTH:
			self.speed_x *= -1
		# respawn if off screen
		if self.rect.top > HEIGHT + 10:
			self.rect.x = random.randint(0, WIDTH - self.rect.width)
			self.rect.y = random.randint(-150, -40)
			self.speed_y = random.randint(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
			self.speed_x = random.randint(-2, 2)


class Star(pygame.sprite.Sprite):
	def __init__(self):
		super().__init__()
		r = random.randint(1, 2)
		self.image = pygame.Surface((r, r))
		self.image.fill(WHITE)
		self.rect = self.image.get_rect()
		self.rect.x = random.randint(0, WIDTH)
		self.rect.y = random.randint(0, HEIGHT)
		self.speed_y = random.randint(1, 3)

	def update(self):
		self.rect.y += self.speed_y
		if self.rect.top > HEIGHT:
			self.rect.y = -2
			self.rect.x = random.randint(0, WIDTH)
			self.speed_y = random.randint(1, 3)


class EnemyBullet(pygame.sprite.Sprite):
	def __init__(self, x, y, vx, vy, color=ORANGE):
		super().__init__()
		# bigger boss bullets
		self.image = pygame.Surface((10, 18), pygame.SRCALPHA)
		pygame.draw.rect(self.image, color, (0, 0, 10, 18), border_radius=4)
		self.rect = self.image.get_rect()
		self.rect.center = (x, y)
		self.vx = vx
		self.vy = vy

	def update(self):
		self.rect.x += self.vx
		self.rect.y += self.vy
		if self.rect.top > HEIGHT or self.rect.right < 0 or self.rect.left > WIDTH:
			self.kill()


class Boss(pygame.sprite.Sprite):
	def __init__(self):
		super().__init__()
		w, h = 160, 80
		self.image = pygame.Surface((w, h), pygame.SRCALPHA)
		pygame.draw.rect(self.image, PURPLE, (0, 0, w, h), border_radius=12)
		pygame.draw.rect(self.image, BLUE, (20, 24, w - 40, 40), border_radius=8)
		self.rect = self.image.get_rect()
		self.rect.centerx = WIDTH // 2
		self.rect.top = 30
		self.speed_x = 3
		self.health = 50  # hits to kill
		self.shoot_cooldown = 900
		self.last_shot = 0

	def update(self):
		self.rect.x += self.speed_x
		if self.rect.left < 10 or self.rect.right > WIDTH - 10:
			self.speed_x *= -1

	def try_shoot(self, now, all_sprites_group, enemy_bullets_group):
		if now - self.last_shot < self.shoot_cooldown:
			return
		self.last_shot = now
		# radial 5-way shot downward
		cx, cy = self.rect.centerx, self.rect.bottom
		patterns = [(-3, 6), (-1.5, 7), (0, 8), (1.5, 7), (3, 6)]
		for vx, vy in patterns:
			b = EnemyBullet(cx, cy, vx, vy)
			all_sprites_group.add(b)
			enemy_bullets_group.add(b)



def draw_text(surface, text, size, x, y, color=WHITE, center=True):
	font = pygame.font.SysFont("consolas", size, bold=True)
	text_surface = font.render(text, True, color)
	text_rect = text_surface.get_rect()
	if center:
		text_rect.center = (x, y)
	else:
		text_rect.topleft = (x, y)
	surface.blit(text_surface, text_rect)


def draw_hud(surface, score, lives, boss=None):
	# Score
	draw_text(surface, f"Score: {score}", 22, 10, 10, color=WHITE, center=False)
	# Lives
	for i in range(lives):
		pygame.draw.polygon(
			surface,
			GREEN,
			[(20 + i * 22, 50), (28 + i * 22, 36), (36 + i * 22, 50)]
		)
	# Boss health bar
	if boss is not None and boss.alive():
		bar_w = 300
		bar_h = 12
		bar_x = WIDTH - bar_w - 20
		bar_y = 16
		pygame.draw.rect(surface, GRAY, (bar_x, bar_y, bar_w, bar_h), border_radius=6)
		pct = max(0, boss.health) / 50.0
		pygame.draw.rect(surface, PURPLE, (bar_x, bar_y, int(bar_w * pct), bar_h), border_radius=6)
		draw_text(surface, "BOSS", 16, bar_x - 8, bar_y + bar_h // 2 + 1, color=PURPLE, center=False)



def main():
	pygame.init()
	pygame.display.set_caption("Pygame 2D Shooter")
	screen = pygame.display.set_mode((WIDTH, HEIGHT))
	clock = pygame.time.Clock()

	# Groups
	all_sprites = pygame.sprite.Group()
	bullets = pygame.sprite.Group()
	enemies = pygame.sprite.Group()
	stars = pygame.sprite.Group()
	enemy_bullets = pygame.sprite.Group()
	boss_group = pygame.sprite.Group()

	# Background stars
	for _ in range(120):
		star = Star()
		all_sprites.add(star)
		stars.add(star)

	player = Player()
	all_sprites.add(player)

	# fewer initial enemies
	for _ in range(4):
		enemy = Enemy()
		all_sprites.add(enemy)
		enemies.add(enemy)

	score = 0
	last_shot = 0
	shot_delay = 200  # ms
	game_over = False
	victory = False
	show_menu = True
	spawn_event = pygame.USEREVENT + 1
	pygame.time.set_timer(spawn_event, ENEMY_SPAWN_TIME)
	boss_spawned = False
	boss = None

	while True:
		clock.tick(FPS)
		now = pygame.time.get_ticks()
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				pygame.quit()
				sys.exit()
			if event.type == spawn_event and not game_over and not victory and not show_menu and not boss_spawned:
				# keep enemy population modest
				if len(enemies) < 6:
					enemy = Enemy()
					all_sprites.add(enemy)
					enemies.add(enemy)

		keys = pygame.key.get_pressed()
		if show_menu:
			if keys[pygame.K_SPACE] or keys[pygame.K_RETURN]:
				show_menu = False
				game_over = False
				victory = False
				score = 0
				player.lives = MAX_LIVES
				boss_spawned = False
				boss = None
				for s in list(boss_group):
					s.kill()
				# reset enemies and bullets
				for s in list(enemies):
					s.kill()
				for s in list(bullets):
					s.kill()
				for s in list(enemy_bullets):
					s.kill()
				for _ in range(4):
					enemy = Enemy()
					all_sprites.add(enemy)
					enemies.add(enemy)
		else:
			# Gameplay input: shooting
			if (keys[pygame.K_SPACE] or keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]) and not game_over and not victory:
				if now - last_shot > shot_delay:
					last_shot = now
					player.shoot(all_sprites, bullets)
			if (keys[pygame.K_ESCAPE] or keys[pygame.K_q]) and (game_over or victory):
				show_menu = True
			if (keys[pygame.K_RETURN] or keys[pygame.K_SPACE]) and victory:
				show_menu = True

		# Boss spawn condition
		if not show_menu and not game_over and not victory and not boss_spawned and score >= 500:
			boss = Boss()
			boss_group.add(boss)
			all_sprites.add(boss)
			boss_spawned = True

		if not show_menu and not game_over and not victory:
			all_sprites.update()

			# Boss shooting
			if boss_spawned and boss is not None and boss.alive():
				boss.try_shoot(now, all_sprites, enemy_bullets)

			# Bullet hits enemy
			hits = pygame.sprite.groupcollide(enemies, bullets, True, True)
			for _ in hits:
				score += 10
				# spawn a new enemy for each killed if boss not here and population small
				if not boss_spawned and len(enemies) < 6:
					enemy = Enemy()
					all_sprites.add(enemy)
					enemies.add(enemy)

			# Bullets hit boss
			if boss_spawned and boss is not None and boss.alive():
				boss_hits = pygame.sprite.spritecollide(boss, bullets, True)
				if boss_hits:
					boss.health -= len(boss_hits)
					if boss.health <= 0:
						boss.kill()
						score += 200
						victory = True

			# Enemy hits player
			hits_player = pygame.sprite.spritecollide(player, enemies, True)
			if hits_player:
				player.lives -= 1
				player.rect.centerx = WIDTH // 2
				player.rect.bottom = HEIGHT - 20
				if player.lives <= 0:
					game_over = True

			# Enemy bullets hit player
			enemy_bullet_hits = pygame.sprite.spritecollide(player, enemy_bullets, True)
			if enemy_bullet_hits:
				player.lives -= 1
				if player.lives <= 0:
					game_over = True

		# Draw
		screen.fill(DARK)
		all_sprites.draw(screen)

		if show_menu:
			draw_text(screen, "2D Shooter", 56, WIDTH // 2, HEIGHT // 2 - 80, CYAN)
			draw_text(screen, "Move: WASD / Arrows", 26, WIDTH // 2, HEIGHT // 2, WHITE)
			draw_text(screen, "Shoot: Space | Start: Enter/Space", 26, WIDTH // 2, HEIGHT // 2 + 40, WHITE)
			draw_text(screen, "Quit after game over: Q/Esc", 20, WIDTH // 2, HEIGHT // 2 + 80, GRAY)
		elif victory:
			draw_text(screen, "VICTORY!", 64, WIDTH // 2, HEIGHT // 2 - 40, GREEN)
			draw_text(screen, f"Score: {score}", 36, WIDTH // 2, HEIGHT // 2 + 10, WHITE)
			draw_text(screen, "Press Enter/Space to Menu", 24, WIDTH // 2, HEIGHT // 2 + 60, GRAY)
		elif game_over:
			draw_text(screen, "GAME OVER", 64, WIDTH // 2, HEIGHT // 2 - 40, RED)
			draw_text(screen, f"Score: {score}", 36, WIDTH // 2, HEIGHT // 2 + 10, WHITE)
			draw_text(screen, "Press Q/Esc to Menu", 24, WIDTH // 2, HEIGHT // 2 + 60, GRAY)
		else:
			draw_hud(screen, score, player.lives, boss)

		pygame.display.flip()


if __name__ == "__main__":
	main()
