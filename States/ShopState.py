import os

import pygame
from pygame import Vector2

from States.state import State
from settings import *

class ShopState(State):
    def __init__(self, game):
        State.__init__(self, game)
        self.font_big = pygame.font.SysFont("Arial", 60, bold=True)
        self.font_small = pygame.font.SysFont("Segoe UI Emoji", 20, bold=True)
        self.data = self.game.get_data()
        self.load_images()
        self.title_text = self.font_big.render("Shop", True, (255, 255, 255))
        self.coin_text = self.font_small.render(f"🪙: {self.data["coins"]}", True, (255, 255, 255))
        self.cross_text = self.font_small.render("❌", True, (255, 255, 255))
        self.cross_rect = self.cross_text.get_rect(topleft=(150, 70))
        self.purchase_sound = pygame.mixer.Sound("Audio/shop/purchase.mp3")
        self.select_sound = pygame.mixer.Sound("Audio/shop/select.wav")
        self.error_sound = pygame.mixer.Sound("Audio/shop/error.wav")


    def load_images(self):
        IMAGE_FOLDER = "images/shop"
        all_images = sorted(os.listdir(IMAGE_FOLDER))
        self.skins = {}
        x = 1
        y = 1
        for img in all_images:
            imageg = pygame.image.load(os.path.join(IMAGE_FOLDER, img)).convert_alpha()
            self.skins[imageg] = imageg.get_rect(center=(70+x*200, WINDOW_HEIGHT//2))
            if x > 4:
                y += 1
                x = 0
            else:
                x += 1

    def define_price(self, skin_num):
        if skin_num == 2:
            return 1000
        return 500

    def update(self, dt):
        mouse_pressed = pygame.mouse.get_pressed()
        if mouse_pressed[0]:
            mouse_pos = pygame.mouse.get_pos()
            for i, rect in enumerate(self.skins.values()):
                rectt = pygame.Rect(rect[0]-30, rect[1]-30, rect[2]+30, rect[3]+30)
                if rectt.collidepoint(mouse_pos):
                    if self.data[str(i)] == "0":
                        price = self.define_price(i)
                        if int(self.data['coins']) >= price:
                            self.purchase_sound.play()
                            coins = 0-price
                            self.game.change_records({"coins":coins, str(i):1})
                            if i % 2 == 0:
                                self.game.selected_skins[0] = i
                            else:
                                self.game.selected_skins[1] = i
                            self.data = self.game.get_data()
                            self.coin_text = self.font_small.render(f"🪙: {self.data["coins"]}", True, (255, 255, 255))
                        else:
                            self.error_sound.play()
                    elif i not in self.game.selected_skins:
                        if i % 2 == 0:
                            self.game.selected_skins[0] = i
                            self.select_sound.play()
                        else:
                            self.game.selected_skins[1] = i
                            self.select_sound.play()
                    break
            if self.cross_rect.collidepoint(mouse_pos):
                self.exit_state()

    def render(self, display):
        display.fill((0, 0, 0))

        pygame.draw.rect(
            display,
            (255, 255, 255),
            pygame.Rect(100, 112, WINDOW_WIDTH-200, WINDOW_HEIGHT-200),
            width=5,
            border_radius=20
        )

        display.blit(self.title_text, (WINDOW_WIDTH // 2 - 70, 35))
        display.blit(self.coin_text, (WINDOW_WIDTH - 250, 65))
        display.blit(self.cross_text, (150, 70))

        frame_size = (150, 150)
        frame_color = (255, 255, 255)
        frame_width = 3
        skin_num = 0

        for skin, rect in self.skins.items():
            frame_rect = pygame.Rect(0, 0, *frame_size)
            frame_rect.center = rect.center

            if skin_num in self.game.selected_skins:
                label_text = self.font_small.render("Selected", True, (255, 255, 255))
                text_rect = label_text.get_rect(center=frame_rect.bottomleft+Vector2(frame_size[0]//2, 15))
            elif self.data[str(skin_num)] == "1":
                label_text = self.font_small.render("Available", True, (255, 255, 255))
                text_rect = label_text.get_rect(center=frame_rect.bottomleft + Vector2(frame_size[0] // 2, 15))
            else:
                price = self.define_price(skin_num)
                label_text = self.font_small.render(f"🪙{price}", True, (255, 255, 255))
                text_rect = label_text.get_rect(center=frame_rect.bottomleft + Vector2(frame_size[0] // 2, 15))

            pygame.draw.rect(display, frame_color, frame_rect, frame_width)
            display.blit(label_text, text_rect)

            skin_rect = skin.get_rect(center=frame_rect.center)
            display.blit(skin, skin_rect)

            skin_num += 1
