import pygame


from player import Player
from Gun import Gun, Bullet
from settings import *

class AllSprites(pygame.sprite.Group):
    def __init__(self):
        super().__init__()
        self.screen = pygame.display.get_surface()
        self.offset = pygame.Vector2(0, 0)

    def draw(self, target_pos):
        self.screen.fill((0, 0, 0))
        self.offset.x = -(target_pos[0] - WINDOW_WIDTH / 2)
        self.offset.y = -(target_pos[1] - WINDOW_HEIGHT / 2)

        ground_sprites = [sprite for sprite in self if isinstance(sprite, Sprite)]
        object_sprites = [sprite for sprite in self if not isinstance(sprite, Sprite)]

        for layer in [ground_sprites, object_sprites]:
            for sprite in sorted(layer, key=lambda sprite: sprite.rect.centery):
                self.screen.blit(sprite.image, sprite.rect.topleft + self.offset)


    def update(self, dt):
        for sprite in self:
            sprite.update(dt)


class Sprite(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups):
        super().__init__(groups)
        self.image = surf
        self.rect = self.image.get_rect(topleft = pos)

class CollisionSprite(pygame.sprite.Sprite):
    def __init__(self, pos, size, groups):
        super().__init__(groups)
        self.image = size
        self.rect = self.image.get_rect(topleft = pos)