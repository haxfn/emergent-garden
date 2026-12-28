"""
AUTHOR: Vishal Paudel
"""

import asyncio
import json
import sys
import time

import numpy
import pygame

from src import constants
from src.particle import Particles
from src.view import View

ON_THE_WEB = sys.platform == "emscripten"


class Game:
    """This class represents the game instances
    """

    def __init__(self, width: int = constants.SCREEN_DIM[0], height: int = constants.SCREEN_DIM[1], pixel_ratio: float = 1):
        """Generates a new Game object

        Args:
            width, height   (int):      The size of the window, in pixels
            pixel_ratio     (float):    How many of these pixels there are for one of the page, on the web
        """
        pygame.init()
        pygame.display.set_caption("Emergent Garden")
        self.game_running = True
        self.random = numpy.random.default_rng()

        # Settings
        self.preset = constants.DEFAULT_RULES
        self.speed = constants.SPEED
        self.trails = constants.TRAILS
        self.light = False
        self.paused = False

        start = constants.RULES[self.preset]
        self.particles = Particles(start["colors"], constants.PARTICLE_DEFAULT_SPAWN_NUM, start["rules"], self._space(width, height))
        self.particles.heat = start["heat"]
        self.view = None
        self.hand = None                # where it pulls, or pushes, and how strong
        self.due = 0.0                  # steps that should have been taken by now
        self.set_size(width, height, pixel_ratio)

    # ------------------------------------------------------------------------
    # Settings, these are also what the menu of the web version calls.
    # The particles stay where they are, and follow the new ones from then on
    # ------------------------------------------------------------------------

    @staticmethod
    def _space(width: int, height: int) -> tuple:
        """The space has the shape of the window, and always the same area"""
        scale = (constants.SPACE_AREA / (width * height)) ** 0.5
        return width * scale, height * scale

    def set_size(self, width: int, height: int, pixel_ratio: float = 1):
        # on the web, the page says when there is a new size
        self.screen = pygame.display.set_mode((width, height), 0 if ON_THE_WEB else pygame.RESIZABLE)
        self.pixel_ratio = pixel_ratio
        self.particles.resize(self._space(width, height))
        self._new_view(self.view and self.view.layer)

    def set_light(self, light: bool):
        self.light = light
        self._new_view()

    def _new_view(self, trails: pygame.Surface = None):
        """The trails can come from the last one, if it had the same theme"""
        self.view = View(self.screen.get_size(), self.particles.size, self.pixel_ratio, self.light)
        if trails:
            pygame.transform.scale(trails, self.screen.get_size(), self.view.layer)
        self.fresh = True               # something on the screen has not been shown yet

    def presets(self) -> str:
        """All sets of rules, for the menu"""
        return json.dumps(constants.RULES)

    def set_preset(self, name: str):
        rules = constants.RULES[name]
        self.preset = name
        self.particles.rules[:] = rules["rules"]
        self.particles.heat = rules["heat"]
        self.set_count(rules["colors"], self.particles.num)

    def set_rule(self, color: int, other: int, force: float):
        """How strongly a color is pushed away by another. Pulled, if it is negative"""
        self.preset = None
        self.particles.rules[color, other] = force

    def random_rules(self):
        self.preset = None
        self.particles.rules[:] = self.random.uniform(-0.7, 0.7, self.particles.rules.shape).round(2)

    def set_count(self, colors: int, num: int):
        """The number of colors, and of particles of each"""
        colors = _limit(colors, 1, len(constants.COLORS))
        num = _limit(num, 10, constants.PARTICLE_MAX_SPAWN_NUM)
        if (colors, num) != (self.particles.colors, self.particles.num):
            self.particles.set_count(colors, num)
            self.fresh = True

    def set_physics(self, reach: float, lose_energy: float, heat: float):
        self.particles.reach = reach
        self.particles.lose_energy = lose_energy
        self.particles.heat = heat

    def set_speed(self, speed: float):
        """In rounds a second"""
        self.speed = _limit(speed, 0.5, constants.MAX_SPEED)

    def set_trails(self, trails: float):
        """In seconds"""
        self.trails = trails
        self.fresh = True

    def set_paused(self, paused: bool):
        self.paused = paused

    def restart(self):
        """The same rules, from the start again"""
        self.particles.respawn()
        self._new_view()

    # ------------------------------------------------------------------------
    # The mouse, or a finger
    # ------------------------------------------------------------------------

    def press(self, x: float, y: float, force: float = constants.HAND_FORCE):
        """Pulls everything near it, or pushes if the force is negative. In pixels of the screen"""
        x, y = numpy.array((x, y)) / self.view.scale
        self.hand = (float(x), float(y), force)
        self.fresh = True

    def drag(self, x: float, y: float):
        if self.hand:
            self.press(x, y, self.hand[2])

    def release(self):
        self.hand = None
        self.fresh = True

    # ------------------------------------------------------------------------
    # Run
    # ------------------------------------------------------------------------

    def update(self, dt: float):
        """Takes the steps for the time that has passed, in seconds"""
        if self.paused:
            return
        self.fresh = True
        self.due += dt * self.speed * self.particles.steps
        steps = int(self.due)
        if self.hand and steps:
            x, y, force = self.hand
            self.particles.pull(x, y, force * steps / self.particles.steps)

        # It gets slower if there is too much to do, but it still moves smoothly
        end = time.perf_counter() + constants.MAX_STEP_TIME
        for _ in range(steps):
            self.particles.step()
            if time.perf_counter() > end:
                self.due = 0.0
                return
        self.due -= steps

    def draw(self, dt: float) -> bool:
        """Draws the screen if there is anything new, and returns if there was"""
        if not self.fresh:
            return False
        self.view.draw(self.screen, self.particles.shown(), 0 if self.paused else dt, self.trails)
        if self.hand:
            self.view.draw_hand(self.screen, *self.hand[:2], self.pixel_ratio)
        pygame.display.flip()
        self.fresh = False
        return True

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.game_running = False
            elif ON_THE_WEB:
                continue                # the page around the canvas has the mouse and the keys
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button in (1, 3):
                self.press(*event.pos, constants.HAND_FORCE * (1 if event.button == 1 else -1))
            elif event.type == pygame.MOUSEMOTION:
                self.drag(*event.pos)
            elif event.type == pygame.MOUSEBUTTONUP and event.button in (1, 3):
                self.release()
            elif event.type == pygame.VIDEORESIZE:
                self.set_size(event.w, event.h)
            elif event.type == pygame.KEYDOWN:
                self.handle_key(event.key)

    def handle_key(self, key: int):
        """On the web, the page has the same keys"""
        particles = self.particles
        actions = {
            pygame.K_SPACE: lambda: self.set_paused(not self.paused),
            pygame.K_1: lambda: self.set_preset("wanderers"),
            pygame.K_2: lambda: self.set_preset("cells"),
            pygame.K_3: lambda: self.set_preset("crystals"),
            pygame.K_n: self.random_rules,
            pygame.K_r: self.restart,
            pygame.K_UP: lambda: self.set_speed(self.speed + 1),
            pygame.K_DOWN: lambda: self.set_speed(self.speed - 1),
            pygame.K_RIGHT: lambda: self.set_count(particles.colors, particles.num + 10),
            pygame.K_LEFT: lambda: self.set_count(particles.colors, particles.num - 10),
            pygame.K_t: lambda: self.set_trails(0 if self.trails else constants.TRAILS),
            pygame.K_l: lambda: self.set_light(not self.light),
        }
        if key in actions:
            actions[key]()

    async def run(self, next_frame=None):
        """Runs the game

        Args:
            next_frame: Has to be awaited between two frames. On the web, the browser decides how long that is
        """
        clock = pygame.time.Clock()
        pygame.key.set_repeat(300, 40)
        last = time.perf_counter()
        while self.game_running:
            self.handle_events()
            now = time.perf_counter()
            dt = min(now - last, 0.1)   # it does not jump ahead after a break
            last = now
            self.update(dt)
            self.draw(dt)

            if next_frame is not None:
                await next_frame()
            else:
                clock.tick(constants.FRAME_RATE)
                await asyncio.sleep(0)
        self.quit()

    def quit(self):
        """Quits the game
        """
        pygame.quit()


def _limit(value, low, high):
    return max(low, min(value, high))
