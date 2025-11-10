from os import walk
from os.path import join

import pygame
from pathlib import Path
from pygame import Vector2

import settings
from Enemy import Enemy


class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprites, game_state):
        super().__init__(groups)
        self.collision_sprites = collision_sprites
        self.game_state = game_state
        self.load_frames()
        self.state, self.frame_index = "right", 0
        self.image = pygame.image.load(f"images/player/{self.game_state.game.selected_skins[0]}/down/0.png").convert_alpha()
        width, height = self.image.get_size()
        new_size = (int(width * 0.75), int(height * 0.75))
        self.image = pygame.transform.scale(self.image, new_size)
        self.rect = self.image.get_rect(center=pos)
        self.hitbox_rect = self.rect.inflate((-40, -40))
        self.speed = 250
        self.direction = pygame.Vector2()
        self.grunt = pygame.mixer.Sound('Audio/Ingame_Sounds/grunt.wav')

    def load_frames(self):
        skin = self.game_state.game.selected_skins[0]
        self.frames = {"left":[], "right":[], "up":[], "down":[]}
        for folder_path, sub_folders, file_names in walk(join('images', 'player', str(skin))):
            if file_names:
                for file_name in sorted(file_names, key=lambda name: int(name.split('.')[0])):
                    full_path = join(folder_path, file_name)
                    surf = pygame.image.load(full_path).convert_alpha()
                    self.frames[Path(full_path).parts[3]].append(surf)

    def input(self):
        keys = pygame.key.get_pressed()
        self.direction.x = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        self.direction.y = int(keys[pygame.K_DOWN] or keys[pygame.K_s]) - int(keys[pygame.K_UP] or keys[pygame.K_w])
        self.direction = self.direction.normalize() if self.direction.length_squared() != 0 else self.direction

    def move(self, dt):
        self.hitbox_rect.x += self.direction.x * self.speed * dt
        self.collision("h")
        self.hitbox_rect.y += self.direction.y * self.speed * dt
        self.collision("v")
        self.rect.center = self.hitbox_rect.center

    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if isinstance(sprite, Enemy):
                    sprite.kill()
                    self.grunt.play()
                    self.game_state.player_hit()
                elif direction == 'h':
                    if self.direction.x > 0: self.hitbox_rect.right = sprite.rect.left
                    if self.direction.x < 0: self.hitbox_rect.left = sprite.rect.right
                else:
                    if self.direction.y > 0: self.hitbox_rect.bottom = sprite.rect.top
                    if self.direction.y < 0: self.hitbox_rect.top = sprite.rect.bottom

    def animate(self, dt):
        if self.direction.x != 0:
            self.state = 'right' if self.direction.x > 0 else 'left'
        if self.direction.y != 0:
            self.state = 'down' if self.direction.y > 0 else 'up'

        self.frame_index += 5 * dt if self.direction else 0
        image = self.frames[self.state][int(self.frame_index) % len(self.frames[self.state])]
        width, height = image.get_size()
        new_size = (int(width * 0.75), int(height * 0.75))
        self.image = pygame.transform.scale(image, new_size)

    def update(self, dt):
        self.input()
        self.move(dt)
        self.animate(dt)
