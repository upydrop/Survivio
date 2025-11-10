from os.path import join

import pygame

from States.state import State
from settings import *


class Menu(State):
    def __init__(self, game):
        State.__init__(self, game)
        self.best_score = self.game.data.get("best_score")
        self.font_big = pygame.font.SysFont("Arial", 60, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 32)
        self.menu_alpha = 0
        self.menu_speed = 10
        self.menu_surface = pygame.Surface((800, 600), pygame.SRCALPHA)
        self.home_button_rect = pygame.Rect(180, 170, 150, 50)
        self.is_opening = True
        self.esc_pressed = False


    def update(self, dt):
        keys = pygame.key.get_pressed()
        mouse_pressed = pygame.mouse.get_pressed()
        mouse_pos = pygame.mouse.get_pos()

        if keys[pygame.K_ESCAPE]:
            self.esc_pressed = True

        if self.esc_pressed:
            if not keys[pygame.K_ESCAPE]:
                self.is_opening = False
                self.game.state_stack.pop()
                self.esc_pressed = False

        if mouse_pressed[0] and self.home_button_rect.collidepoint(mouse_pos):
            self.game.state_stack.pop()
            self.game.state_stack.pop()

        if self.is_opening and self.menu_alpha < 255:
            self.menu_alpha = min(255, self.menu_alpha + self.menu_speed)
        elif not self.is_opening:
            self.menu_alpha = max(0, self.menu_alpha - self.menu_speed)


    def render(self, screen):
        box_width, box_height = 400, 300
        box_x = 50
        box_y = 30
        pygame.draw.rect(self.menu_surface, (40, 40, 40), (box_x, box_y, box_width, box_height), border_radius=20)

        title_text = self.font_big.render("Menu", True, (255, 255, 255))
        self.menu_surface.blit(title_text, (box_x + box_width//2-70, box_y + 20))

        pygame.draw.rect(self.menu_surface, (220, 50, 50), self.home_button_rect, border_radius=10)
        home_label = self.font_small.render("Домой", True, (255, 255, 255))
        self.menu_surface.blit(home_label, (self.home_button_rect.centerx - home_label.get_width() // 2,
                                            self.home_button_rect.centery - home_label.get_height() // 2))

        score_text = self.font_small.render(f"Best Score: {self.best_score}", True, (255, 255, 255))
        self.menu_surface.blit(score_text, (140, 270))

        self.menu_surface.set_alpha(self.menu_alpha)
        screen.blit(self.menu_surface, (0, 0))
