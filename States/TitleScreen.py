from os.path import join

import pygame

from States.GameState import GameState
from States.state import State
from settings import *
from States.ShopState import ShopState


class Title(State):
    def __init__(self, game):
        State.__init__(self, game)
        self.screen = pygame.display.get_surface()

        self.title_font = pygame.font.Font(None, 120)
        self.button_font = pygame.font.Font(None, 60)

        self.title = "Survivio"
        self.buttons = ["Играть", "Магазин"]
        self.button_rects = []

        self.start_time = pygame.time.get_ticks()
        self.alpha = 0
        self.scale = 0.5
        self.show_buttons = False
        self.hover_index = None

        self.button_sound = pygame.mixer.Sound(join('Audio', 'button_click.wav'))
        self.game_start_sound = pygame.mixer.Sound(join('Audio', 'game-start.mp3'))

    def update(self, dt):
        elapsed = (pygame.time.get_ticks() - self.start_time) / 1000

        if self.alpha < 255:
            self.alpha = min(255, int(elapsed * 200))
            self.scale = min(1.0, 0.5 + elapsed * 0.5)

        mouse_pos = pygame.mouse.get_pos()
        self.hover_index = None
        for i, rect in enumerate(self.button_rects):
            if rect.collidepoint(mouse_pos):
                self.hover_index = i
                break

        keys = pygame.key.get_pressed()
        if keys[pygame.K_9]:
            new_state = GameState(self.game)
            new_state.enter_state()

        mouse_buttons = pygame.mouse.get_pressed()
        if mouse_buttons[0] and self.hover_index is not None:
            if self.hover_index == 0:
                self.game_start_sound.play()
                self.game.state_stack.append(GameState(self.game))
            elif self.hover_index == 1:
                self.button_sound.play()
                self.game.state_stack.append(ShopState(self.game))


    def render(self, display):
        display.fill((20, 20, 30))

        title_surface = self.title_font.render(self.title, True, (255, 215, 0))
        title_surface = pygame.transform.rotozoom(title_surface, 0, self.scale)
        title_surface.set_alpha(self.alpha)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 3))
        display.blit(title_surface, title_rect)

        self.button_rects.clear()
        for i, text in enumerate(self.buttons):
            color = (255, 255, 255)
            if i == self.hover_index:
                color = (255, 100, 100)

            btn_surface = self.button_font.render(text, True, color)
            btn_surface = pygame.transform.rotozoom(btn_surface, 0, self.scale)
            btn_surface.set_alpha(self.alpha)
            btn_rect = btn_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + i * 80))
            display.blit(btn_surface, btn_rect)
            self.button_rects.append(btn_rect)

        self.draw_best_score(display)


    def draw_best_score(self, surface):
        score = self.game.data["best_score"]

        text = f"Best Score: {score}"

        txt_surf = self.button_font.render(text, True, (245, 245, 245))
        shadow_surf = self.button_font.render(text, True, (140, 140, 0))

        txt_surf = pygame.transform.rotozoom(txt_surf, 30, self.scale)
        shadow_surf = pygame.transform.rotozoom(shadow_surf, 30, self.scale)

        txt_rect = txt_surf.get_rect()

        pos_x = WINDOW_WIDTH - 200
        pos_y = WINDOW_HEIGHT - 60

        txt_rect.bottomright = (pos_x, pos_y)

        shadow_offset = (2, 2)
        shadow_rect = txt_rect.copy()
        shadow_rect.x += shadow_offset[0]
        shadow_rect.y += shadow_offset[1]
        surface.blit(shadow_surf, shadow_rect)

        surface.blit(txt_surf, txt_rect)
