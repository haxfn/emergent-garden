"""Draws the particles, with a glow and a trail
"""

import numpy
import pygame

from src import constants

STRIPS = 4      # the trails fade in one of so many parts of the screen in each frame
PLACES = 4      # dots are drawn this many times between two pixels, so they also move smoothly when they are slow


class View:
    def __init__(self, size: tuple, space, pixel_ratio: float, light: bool):
        """
        Args:
            size        (tuple):    The width and height of the screen, in pixels
            space       (array):    The width and height of the space of the particles
            pixel_ratio (float):    How many pixels of the screen there are for one of the page, on the web
            light       (bool):     The theme
        """
        self.theme = constants.THEME_LIGHT if light else constants.THEME_DARK
        self.light = light
        self.scale = numpy.array(size, float) / space
        self.layer = pygame.Surface(size)       # the glow and the trails, without the dots
        self.layer.fill(self.theme["back"])
        self.fader = pygame.Surface((size[0], size[1] // STRIPS + 1))
        self.fading = numpy.zeros(STRIPS)       # how much each part should have faded by now
        self.strip = 0
        self.turn = 0

        radius = max(constants.PARTICLE_DEFAULT_RADIUS * self.scale.mean(), 1.3 * pixel_ratio)
        self.dots = [self._dots(color, radius) for color in self.theme["particles"]]
        self.glows = [self._glow(color, 5 * radius) for color in self.theme["particles"]]

    @staticmethod
    def _dots(color: tuple, radius: float) -> list:
        """Drawn large and then made small, so the edge is smooth"""
        size, large = 2 * int(radius + 2), 16
        dots = []
        for place in numpy.ndindex(PLACES, PLACES):
            dot = pygame.Surface((size * large, size * large), pygame.SRCALPHA)
            dot.fill((*color, 0))
            center = [large * (size / 2 + i / PLACES) for i in place]
            pygame.draw.circle(dot, color, center, radius * large)
            dots.append(pygame.transform.smoothscale(dot, (size, size)))
        return dots

    def _glow(self, color: tuple, radius: float) -> pygame.Surface:
        """Goes from the color of the particle to the color of the back"""
        size = 2 * int(radius) + 1
        x, y = numpy.indices((size, size)) - size // 2
        strength = self.theme["glow"] * (1 - numpy.sqrt(x * x + y * y) / radius).clip(0) ** 1.5
        back = numpy.array(self.theme["back"])
        glow = pygame.Surface((size, size))
        pygame.surfarray.blit_array(glow, back + (numpy.array(color) - back) * strength[:, :, None])
        return glow

    def draw(self, screen: pygame.Surface, x, dt: float, trails: float):
        """
        Args:
            x       (array):    The positions, for x and y, for each color, and each particle
            dt      (float):    The time since it was last drawn, in seconds
            trails  (float):    How long it takes until a trail is gone, in seconds
        """
        self._fade(dt, trails)
        x = x * self.scale[:, None, None]

        # The brighter one wins where they overlap, or the darker one if it is light
        blend = pygame.BLEND_RGB_MIN if self.light else pygame.BLEND_RGB_MAX
        # With trails, it is enough to draw every second glow in each frame
        self.turn = 1 - self.turn
        some = slice(self.turn, None, 2) if trails > 0 else slice(None)
        for color, glow in enumerate(self.glows[:x.shape[1]]):
            corners = (x[:, color, some] - glow.get_width() // 2).round().astype(int).T.tolist()
            self.layer.fblits([(glow, corner) for corner in corners], blend)
        screen.blit(self.layer, (0, 0))

        places = numpy.floor(x * PLACES).astype(int)
        for color, dots in enumerate(self.dots[:x.shape[1]]):
            corners = (places[:, color] // PLACES - dots[0].get_width() // 2).T.tolist()
            between = (places[0, color] % PLACES * PLACES + places[1, color] % PLACES).tolist()
            screen.fblits([(dots[i], corner) for i, corner in zip(between, corners)])

    def _fade(self, dt: float, trails: float):
        """Everything on the layer gets closer to the back, which is black or white. A quarter of it in each frame"""
        if trails <= 0:
            self.layer.fill(self.theme["back"])
            return
        width, height = self.layer.get_size()
        self.fading += dt / trails * 255 * self.theme["glow"]
        self.strip = (self.strip + 1) % STRIPS
        step = int(self.fading[self.strip])     # a color can only change by whole numbers
        if step > 0:
            self.fading[self.strip] -= step
            self.fader.fill([min(step, 255)] * 3)
            # Blitting is much faster than filling with a flag, at least on the web
            blend = pygame.BLEND_RGB_ADD if self.light else pygame.BLEND_RGB_SUB
            top, bottom = self.strip * height // STRIPS, (self.strip + 1) * height // STRIPS
            self.layer.blit(self.fader, (0, top), (0, 0, width, bottom - top), special_flags=blend)

    def draw_hand(self, screen: pygame.Surface, x: float, y: float, pixel_ratio: float):
        """How far it reaches"""
        color = self.theme["particles"][-1]
        middle = [(a + 2 * b) // 3 for a, b in zip(color, self.theme["back"])]
        radius = constants.HAND_REACH * self.scale.mean()
        pygame.draw.circle(screen, middle, (x * self.scale[0], y * self.scale[1]), radius, max(1, round(pixel_ratio)))
