from sprites import *
import settings
from States.TitleScreen import Title

class Game:
    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 1, 512)
        pygame.init()
        self.display_surface = pygame.display.set_mode((settings.WINDOW_WIDTH, settings.WINDOW_HEIGHT))
        pygame.display.set_caption("Survivio")
        self.clock = pygame.time.Clock()
        self.running = True
        self.state_stack = []
        self.load_states()
        self.data = self.get_data()
        self.selected_skins = [0, 1]

    def get_data(self):
        data = {}
        with open("records.txt", "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if ":" in line:
                    split = line.split(":", 1)
                    data[split[0]] = split[1]
        return data

    def change_records(self, to_change):
        for key, value in to_change.items():
            if key == "coins":
                self.data[key] = int(self.data.get(key)) + value
            else:
                self.data[key] = str(value)

        with open("records.txt", "w", encoding="utf-8") as file:
            for key, value in self.data.items():
                file.write(f"{key}:{value}\n")

    def draw_text(self, surface, text, color, x, y, font):
        text_surface = font.render(text, False, color)
        text_rect = text_surface.get_rect()
        text_rect.center = (x, y)
        surface.blit(text_surface, text_rect)

    def load_states(self):
        self.state_stack.append(Title(self))

    def run(self):
        while self.running:

            dt = self.clock.tick(60) / 1000

            #event loop
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

            #draw
            self.state_stack[-1].update(dt)
            self.state_stack[-1].render(self.display_surface)
            pygame.display.update()

        pygame.quit()


if __name__ == '__main__':
    game = Game()
    pygame.font.init()
    game.run()
