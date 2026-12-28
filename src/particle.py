"""The particles, and the rules that they follow
"""

import numpy

from src import constants

# To be fast, particles are not handled one by one. If both were the number of particles, they would be.
# With these, the creatures are the same
HANDFULS = 10       # A color is looked at in so many parts, one after the other
GROUPS = 5          # A color looks at itself in so many groups, one after the other


class Particles:
    """All of the particles. Positions and velocities are arrays, for x and y, for each color, and each particle

    The colors take turns. While the red ones look at all of the others, one after the other, everything else
    stands still. For each one that they look at, they are pushed or pulled a little, lose a little energy, and
    move a little. Then it is the turn of the yellow ones. When all colors had their turn, that was a round.

    The turns are one reason why the creatures move so much. If everything moved together, the wanderers would get only
    about a third as far.
    """

    def __init__(self, colors: int, num: int, rules, size: tuple, seed: int = None):
        """
        Args:
            colors  (int):      How many of the COLORS there are
            num     (int):      The number of particles of each color
            rules   (list):     How strongly each color (row) is pushed away by each color (column). Pulled, if negative
            size    (tuple):    The width and height of the space they are in
            seed    (int):      With the same one, they start from the same places
        """
        self.random = numpy.random.default_rng(seed)
        self.size = numpy.array(size, float)
        self.rules = numpy.array(rules, float)
        self.reach = constants.PARTICLE_FORCE_UPPER_RANGE
        self.lose_energy = constants.PARTICLE_LOSE_ENERGY
        self.heat = constants.WALL_HEAT

        self.x = self._spawn(colors, num)
        self.v = numpy.zeros_like(self.x)
        self._new_round()

    @property
    def colors(self) -> int:
        return self.x.shape[1]

    @property
    def num(self) -> int:
        return self.x.shape[2]

    def _spawn(self, colors: int, num: int):
        """They spawn in the middle, and stand still"""
        return self.size[:, None, None] * self.random.uniform(0.25, 0.75, (2, colors, num))

    def set_count(self, colors: int, num: int):
        """The ones that are there stay, as far as there is still a place for them"""
        x = self._spawn(colors, num)
        v = numpy.zeros_like(x)
        both = numpy.s_[:, :min(colors, self.colors), :min(num, self.num)]
        x[both], v[both] = self.x[both], self.v[both]
        self.x, self.v = x, v
        self._new_round()

    def respawn(self):
        """Everything from the start again, with other places"""
        self.x = self._spawn(self.colors, self.num)
        self.v = numpy.zeros_like(self.x)
        self._new_round()

    def resize(self, size: tuple):
        """Everything is stretched to the new size, and the creatures find their shape again"""
        stretch = (numpy.array(size, float) / self.size)[:, None, None]
        self.size = numpy.array(size, float)
        for x in (self.x, self.before, self.after):
            x *= stretch

    # ------------------------------------------------------------------------
    # Rounds
    # ------------------------------------------------------------------------

    def _new_round(self):
        self.before, self.after = self.x.copy(), self.x.copy()      # where they were two rounds ago, and are now
        self.steps_done = 0
        self.rounds_done = 0
        self.round = self._round()

    @property
    def steps(self) -> int:
        """How many steps there are in a round"""
        parts, groups = len(self._parts(HANDFULS)), len(self._parts(GROUPS))
        return self.colors * parts * (self.colors - 1 + groups)

    def step(self):
        """A small part of a round"""
        next(self.round)
        self.steps_done += 1
        if self.steps_done == self.steps:
            self.steps_done = 0
            self.rounds_done += 1
            if self.rounds_done % 2 == 0:
                self.before, self.after = self.after, self.x.copy()
            self.round = self._round()

    def shown(self):
        """Where to draw them, on the way between two moments. So nobody sees them take turns

        The moments are two rounds apart. Most of a creature swings through its middle to the other side in one round,
        and back in the next. After two rounds, everything is where it was, and only the creature itself has moved.
        """
        part = (self.rounds_done % 2 + self.steps_done / self.steps) / 2
        return self.before + (self.after - self.before) * part

    def _parts(self, count: int) -> list:
        """Splits the particles of a color"""
        size = -(-self.num // count)
        return [(first, min(first + size, self.num)) for first in range(0, self.num, size)]

    def _round(self):
        """Stops after every step"""
        for color in range(self.colors):
            x, v = self.x[:, color], self.v[:, color]

            # Its own color first
            for start, end in self._parts(GROUPS):
                others = x.copy()
                for first, last in self._parts(HANDFULS):
                    # nobody looks at itself
                    same = numpy.arange(max(start, first), min(end, last))
                    self.apply_rule(x[:, start:end], v[:, start:end], others[:, first:last],
                                    self.rules[color, color], (same - start, same - first))
                    yield

            # Then the others. These stand still, so all of the color can look at the same time
            for other in range(self.colors):
                if other != color:
                    for first, last in self._parts(HANDFULS):
                        self.apply_rule(x, v, self.x[:, other, first:last], self.rules[color, other])
                        yield

    def apply_rule(self, x, v, others, g: float, same: tuple = None):
        """Changes the positions and velocities of some particles, after looking at a few others

        Args:
            x, v    (array):    The particles that move, both x and y
            others  (array):    The positions of those that they look at
            g       (float):    The force scale
            same    (tuple):    Which ones are the same particle in both
        """
        count = others.shape[1]
        x += v * ((count - 1) / 2)          # from the middle of the way, it is more exact

        d = x[:, :, None] - others[:, None, :]
        distance = d[0] * d[0] + d[1] * d[1]
        near = constants.PARTICLE_FORCE_LOWER_RANGE ** 2
        close = (distance < self.reach ** 2) & (distance > near)
        if same is not None:
            close[same] = False
        numpy.maximum(distance, near, out=distance)
        if constants.PARTICLE_POWER_OF_DISTANCE == 1:
            numpy.sqrt(distance, out=distance)
        else:
            distance **= constants.PARTICLE_POWER_OF_DISTANCE / 2

        # THE RULE
        d *= close * (g / self.num) / distance
        v += d.sum(axis=2)

        # ANOTHER MAIN RULE
        # LOSE ENERGY
        v *= self.lose_energy ** count
        x += v * ((count + 1) / 2)

        # Boundary property
        wall = constants.WALL_BOUNDARY
        if x.min() < wall or (x.max(axis=1) > self.size - wall).any():
            end = self.size[:, None] - wall
            low, high = x < wall, x > end
            x[:] = numpy.where(low, wall + 1, numpy.where(high, end - 1, x))
            hit = low | high
            v[hit] = (v[hit] * -self.heat).clip(-constants.WALL_MAX_SPEED, constants.WALL_MAX_SPEED)

    def pull(self, x: float, y: float, force: float):
        """The hand in the garden. Everything near it is pulled, or pushed if the force is negative"""
        d = numpy.array((x, y))[:, None, None] - self.x
        distance = numpy.sqrt((d * d).sum(axis=0))
        self.v += d / numpy.maximum(distance, 20) * force * (distance < constants.HAND_REACH)
