from os.path import join
from random import randint
import pygame
from pytmx import load_pygame
import asyncio

import settings
from States.state import State
from States.MenuState import Menu
from settings import *
from sprites import AllSprites, CollisionSprite, Sprite
from player import Player
from Gun import Gun
from Enemy import Enemy


class GameState(State):
    def __init__(self, game):
        super().__init__(game)
        self.screen = pygame.display.get_surface()
        self.all_sprites = AllSprites()
        self.collision_sprites = pygame.sprite.Group()
        self.player = ''
        self.gun = ''
        self.spawn_position = []
        self.hearts = []
        self.finish = ()
        self.standing_since = None
        self.setup()
        self.enemies = []
        self.enemy_spawn_time = pygame.time.get_ticks()
        self.start = pygame.time.get_ticks()
        self.spawn_cd = 100
        self.lives = 3
        self.esc_pressed = False
        self.zombies_killed = 0

        self.font_small = pygame.font.SysFont("Segoe UI Emoji", 20, bold=True)

    def setup(self):
        map = load_pygame(join('data1', 'maps', 'map1.tmx'))

        heart_image = pygame.image.load("images/heart_full.png").convert_alpha()
        for i in range(3):
            heart = [heart_image, heart_image.get_rect(center=(-20+WINDOW_WIDTH-(i+1)*30, 40))]
            self.hearts.append(heart)

        for x, y, image in map.get_layer_by_name('Ground').tiles():
            Sprite((x * TILE_SIZE, y * TILE_SIZE), image, self.all_sprites)

        for x, y, image in map.get_layer_by_name('Finish').tiles():
            Sprite((x * TILE_SIZE, y * TILE_SIZE), image, self.all_sprites)
            self.finish = pygame.Rect((x - 1.5)* TILE_SIZE, (y-1.5) * TILE_SIZE, TILE_SIZE*3, TILE_SIZE*3)

        for x, y, image in map.get_layer_by_name('Ground1').tiles():
            Sprite((x * TILE_SIZE, y * TILE_SIZE), image, self.all_sprites)

        for obj in map.get_layer_by_name('Objects'):
            CollisionSprite((obj.x, obj.y), obj.image, (self.all_sprites, self.collision_sprites))

        for obj in map.get_layer_by_name('Collisions'):
            CollisionSprite((obj.x, obj.y), pygame.Surface((obj.width, obj.height)), self.collision_sprites)

        for obj in map.get_layer_by_name('Entities'):
            if obj.name == "Player":
                self.player = Player((obj.x, obj.y), self.all_sprites, self.collision_sprites, self)
                self.gun = Gun(self.player, self.all_sprites)
            else:
                self.spawn_position.append((obj.x, obj.y))

    def update(self, dt):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            self.esc_pressed = True
        if self.esc_pressed:
            if not keys[pygame.K_ESCAPE]:
                self.game.state_stack.append(Menu(self.game))
                self.esc_pressed = False
        try:
            if pygame.time.get_ticks() - self.enemy_spawn_time >= self.spawn_cd:
                spawn = self.spawn_position[randint(0, len(self.spawn_position) - 1)]
                if 20 <= abs(spawn[0] - self.player.rect.x) <= 400 and  20 <= abs(spawn[1] - self.player.rect.y) <= 400:
                    Enemy(spawn, self.all_sprites,
                          self.collision_sprites, self.player)
                self.enemy_spawn_time = pygame.time.get_ticks()
            if self.player.rect.colliderect(self.finish):
                if self.standing_since is None:
                    self.standing_since = pygame.time.get_ticks()
                else:
                    elapsed = (pygame.time.get_ticks() - self.standing_since) / 1000
                    if elapsed >= 5:
                        time_alive = (pygame.time.get_ticks() - self.start)//1000
                        score = time_alive * 2 + self.zombies_killed * 5 if (time_alive * 2 + self.zombies_killed * 5) > int(self.game.data.get(
                            "best_score")) else int(self.game.data.get("best_score"))
                        coins = self.zombies_killed * 2 + time_alive // 10
                        self.game_won(time_alive * 2 + self.zombies_killed * 5)
                        self.game.change_records({"best_score":score, "coins":coins})
            else:
                self.standing_since = None
        except Exception:
            if any(keys) and pygame.time.get_ticks() - self.death_time >= 2000:
                self.game.state_stack[0].start_time = pygame.time.get_ticks()
                self.game.state_stack.pop()
        self.all_sprites.update(dt)

    def player_hit(self):
        self.lives -= 1
        self.hearts[self.lives][0] = pygame.image.load(join('images', 'heart_broken.png')).convert_alpha()
        if self.lives == 0:
            self.game_over()

    def game_won(self, score):
        self.death_time = pygame.time.get_ticks()
        self.all_sprites.empty()
        self.collision_sprites.empty()
        self.enemies.clear()
        self.enemy_spawn_time = None
        font = pygame.font.SysFont('Comic Sans MS', 40)
        pygame.draw.rect(self.screen, (0, 0, 0),
                         (WINDOW_WIDTH / 4, WINDOW_HEIGHT / 4, WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2))
        self.game.draw_text(self.screen, "You Won!", (255, 255, 255), WINDOW_WIDTH / 2,
                            WINDOW_HEIGHT / 2 - 25, font)
        self.game.draw_text(self.screen, f"Score: {score}", (255, 255, 255), WINDOW_WIDTH / 2,
                            WINDOW_HEIGHT / 2 + 25, font)

    def game_over(self):
        self.death_time = pygame.time.get_ticks()
        self.all_sprites.empty()
        self.collision_sprites.empty()
        self.enemies.clear()
        self.enemy_spawn_time = None
        font = pygame.font.SysFont('Comic Sans MS', 40)
        pygame.draw.rect(self.screen,(0, 0, 0),(WINDOW_WIDTH/4,WINDOW_HEIGHT/4,WINDOW_WIDTH/2,WINDOW_HEIGHT/2))
        self.game.draw_text(self.screen, "Game Over!", (255, 255, 255), WINDOW_WIDTH / 2,
                            WINDOW_HEIGHT / 2 - 25, font)
        self.game.draw_text(self.screen, "Try again!", (255, 255, 255), WINDOW_WIDTH / 2,
                            WINDOW_HEIGHT / 2 + 25, font)



    def render(self, surface):
        if self.enemy_spawn_time:
            surface.fill((255, 255, 255))
            self.all_sprites.draw(self.player.rect.center)
            for heart in self.hearts:
                surface.blit(heart[0], heart[1])
            self.draw_score_and_coins(surface)


    def draw_score_and_coins(self, surface):
        time_alive = (pygame.time.get_ticks() - self.start) // 1000
        score = time_alive * 2 + self.zombies_killed * 5
        coins = self.zombies_killed * 2 + time_alive // 10

        score_text = f"Score: {score}"
        coins_text = f"🪙: {coins}"

        score_surf = self.font_small.render(score_text, True, (255, 255, 255))
        coins_surf = self.font_small.render(coins_text, True, (255, 255, 255))

        shadow_score = self.font_small.render(score_text, True, (0, 0, 0))
        shadow_coins = self.font_small.render(coins_text, True, (0, 0, 0))

        score_rect = score_surf.get_rect(topleft=(20,20))
        coins_rect = coins_surf.get_rect(topleft=(17,45))

        shadow_offset = (2, 2)
        surface.blit(shadow_score, (score_rect.x + shadow_offset[0], score_rect.y + shadow_offset[1]))
        surface.blit(shadow_coins, (coins_rect.x + shadow_offset[0], coins_rect.y + shadow_offset[1]))

        surface.blit(score_surf, score_rect)
        surface.blit(coins_surf, coins_rect)
