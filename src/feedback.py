import pygame

"""Visual feedback bar for BCI"""
class VisualBar:
    def __init__(self, smoothing=0.5):
        pygame.init()
        self.screen = pygame.display.set_mode((500, 200))
        pygame.display.set_caption("BCI Feedback")
        self.value = 0.5
        self.alpha = smoothing
        self._draw()

    def process_events(self):
        return not any(event.type == pygame.QUIT for event in pygame.event.get())

    def update(self, prediction):
        pl, pr = float(prediction[0]), float(prediction[1])
        s = pl + pr
        #because the classifier is binary, we can use the probability of the right class as the feedback value
        #if pr is 1 it goes completely to the right, if pl is 1 it goes completely to the left, if both are 0.5 it stays in the middle
        #our values are always close to 0.5 so it does not change abruptly, but we can also use smoothing to avoid abrupt changes
        target = pr if s > 0 else 0.5
        #EMA smoothing of the feedback value to avoid abrupt changes
        self.value = self.alpha * target + (1 - self.alpha) * self.value
        self._draw()

    def _draw(self):
        self.screen.fill((0, 0, 0))
        pygame.draw.rect(
            self.screen, (0, 255, 0),
            (0, 0, int(500 * self.value), 200)
        )
        pygame.display.flip()

    def close(self):
        pygame.quit()
