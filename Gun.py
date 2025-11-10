import math
from os.path import join

import pygame
from math import atan2, degrees

from Enemy import Enemy
from settings import *

class Gun(pygame.sprite.Sprite):
    def __init__(self, player, groups):
        super().__init__(groups)
        self.player = player
        self.all_sprites = groups
        self.original_image = pygame.image.load(f"images/gun/{self.player.game_state.game.selected_skins[1]}/gun.png").convert_alpha()
        width, height = self.original_image.get_size()
        new_size = (int(width * 0.75), int(height * 0.75))
        self.original_image = pygame.transform.scale(self.original_image, new_size)
        self.image = self.original_image
        self.length = 50
        self.direction = pygame.Vector2(1, 0)
        self.rect = self.image.get_rect(center=self.player.rect.center + self.direction * self.length)
        self.degs = 0
        self.start_time = 0
        self.screen_center = (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2)

        self.shoot_sound = pygame.mixer.Sound(join('Audio', "Ingame_Sounds", 'gun_shot.wav'))

    def get_degs_pos(self):
        mouse_pos = pygame.mouse.get_pos()
        mousex = mouse_pos[0]
        mousey = mouse_pos[1]

        dx = mousex - self.screen_center[0]
        dy = mousey - self.screen_center[1]
        self.degs = degrees(atan2(-dy, dx))

        player_vec = pygame.Vector2(self.screen_center[0], self.screen_center[1])
        mouse_vec = pygame.Vector2(mousex, mousey)

        if (mouse_vec - player_vec).length_squared() != 0:
            self.direction = (mouse_vec - player_vec).normalize()
        else:
            self.direction = pygame.Vector2(1, 0)

    def shoot(self):
        if pygame.mouse.get_pressed()[0]:
            if pygame.time.get_ticks() - self.start_time >= 80:
                self.shoot_sound.play()
                Bullet(self, self.all_sprites, self.direction)
                self.start_time = pygame.time.get_ticks()

    def move(self):
        self.get_degs_pos()
        self.image = pygame.transform.rotate(self.original_image, self.degs)
        self.rect.center = self.player.rect.center + self.direction * self.length


    def update(self, _):
        self.shoot()
        self.move()


class Bullet(pygame.sprite.Sprite):
    def __init__(self, gun, groups, direction):
        super().__init__(groups)
        self.gun = gun
        self.image = pygame.image.load(f"images/gun/{self.gun.player.game_state.game.selected_skins[1]}/bullet.png").convert_alpha()
        width, height = self.image.get_size()
        new_size = (int(width * 0.33), int(height * 0.33))
        self.image = pygame.transform.scale(self.image, new_size)
        self.rect = self.image.get_rect(center=gun.rect.center)
        self.hitbox_rect = self.rect.inflate(-15, -15)
        self.speed = 1200
        self.direction = direction
        self.spawn_time = pygame.time.get_ticks()
        self.life_time = 1500

        self.enemy_death_sound = pygame.mixer.Sound(join('Audio', "Ingame_Sounds", 'Enemy_Death.wav'))

    def move(self, dt):
        self.hitbox_rect.x += self.direction.x * self.speed * dt
        self.hitbox_rect.y += self.direction.y * self.speed * dt
        self.rect.center = self.hitbox_rect.center
        self.collision()

    def collision(self):
        for sprite in self.gun.player.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if isinstance(sprite, Enemy):
                    self.gun.player.game_state.zombies_killed += 1
                    self.enemy_death_sound.play()
                    sprite.destroy()
                    self.kill()
                else:
                    self.kill()

    def death_timer(self):
        if pygame.time.get_ticks() - self.spawn_time >= self.life_time:
            self.kill()
            self.gun.all_sprites.remove(self)

    def update(self, dt):
        self.death_timer()
        self.move(dt)
