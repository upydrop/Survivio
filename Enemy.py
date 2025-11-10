from os import walk
from os.path import join
from random import randint

import pygame
from pathlib import Path
from pygame import Vector2

from settings import *


class Enemy(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprites, player):
        super().__init__(groups)
        collision_sprites.add(self)
        self.collision_sprites = collision_sprites
        self.load_frames()
        self.player = player
        self.frame_index = 0
        self.image = self.frames[self.frame_index]
        self.rect = self.image.get_rect(center=pos)
        self.hitbox_rect = self.rect.inflate(-10, -20)
        self.speed = randint(150, 250)
        self.direction = pygame.Vector2()
        self.death_time = 0
        self.death_duration = 400

    def load_frames(self):
        self.frames = []
        enemy = randint(0, 2)
        for folder_path, sub_folders, file_names in walk(join('images', "enemies", str(enemy))):
            if file_names:
                for file_name in sorted(file_names, key=lambda name: int(name.split('.')[0])):
                    full_path = join(folder_path, file_name)
                    surf = pygame.image.load(full_path).convert_alpha()
                    self.frames.append(surf)

    def move(self, dt):
        player_pos = pygame.Vector2(self.player.rect.center)
        enemy_pos = pygame.Vector2(self.rect.center)
        self.direction = (player_pos - enemy_pos).normalize()

        self.hitbox_rect.x += self.direction.x * self.speed * dt
        self.collision("h")
        self.hitbox_rect.y += self.direction.y * self.speed * dt
        self.collision("v")
        self.rect.center = self.hitbox_rect.center

    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if isinstance(sprite, Enemy):
                    pass
                elif direction == 'h':
                    if self.direction.x > 0: self.hitbox_rect.right = sprite.rect.left
                    if self.direction.x < 0: self.hitbox_rect.left = sprite.rect.right
                else:
                    if self.direction.y < 0: self.hitbox_rect.top = sprite.rect.bottom
                    if self.direction.y > 0: self.hitbox_rect.bottom = sprite.rect.top

    def destroy(self):
        self.death_time = pygame.time.get_ticks()
        surf = pygame.mask.from_surface(self.image).to_surface()
        surf.set_colorkey('black')
        self.collision_sprites.remove(self)
        self.image = surf

    def death_timer(self):
        if pygame.time.get_ticks() - self.death_time >= self.death_duration:
            self.kill()

    def animate(self, dt):
        self.frame_index += 5 * dt
        self.image = self.frames[int(self.frame_index) % len(self.frames)]

    def update(self, dt):
        if self.death_time == 0:
            self.move(dt)
            self.animate(dt)
        else:
            self.death_timer()