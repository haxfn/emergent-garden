"""python -m unittest discover test"""

import math
import sys
import unittest
from pathlib import Path

import numpy

sys.path.insert(0, str(Path(__file__).parent.parent))

from src import constants, particle
from src.particle import Particles


def make(colors=5, num=20, seed=1, size=(1000, 1000), rules="cells"):
    return Particles(colors, num, constants.RULES[rules]["rules"], size, seed)


def play(particles, rounds):
    for _ in range(rounds * particles.steps):
        particles.step()


def one_by_one(x, v, rules, rounds, size, keep, heat):
    """The first version of this project, which had a loop for everything. x and v are [color][particle] = [x, y]"""
    wall = constants.WALL_BOUNDARY
    colors = range(len(x))
    for _ in range(rounds):
        for a in colors:
            for b in [a] + [b for b in colors if b != a]:
                for i, me in enumerate(x[a]):
                    for other in x[b]:
                        dx, dy = me[0] - other[0], me[1] - other[1]
                        d = math.sqrt(dx * dx + dy * dy)
                        force = rules[a][b] / (d * len(x[b])) if 1 < d < 100 else 0
                        for axis, distance in enumerate((dx, dy)):
                            v[a][i][axis] = (v[a][i][axis] + force * distance) * keep
                            me[axis] += v[a][i][axis]
                            if me[axis] < wall:
                                me[axis] = wall + 1
                                v[a][i][axis] *= -heat
                            elif me[axis] > size[axis] - wall:
                                me[axis] = size[axis] - wall - 1
                                v[a][i][axis] *= -heat


class TestParticles(unittest.TestCase):
    def test_same_as_one_by_one(self):
        """With groups of one, this is the first version, also at the walls"""
        parts = particle.HANDFULS, particle.GROUPS
        try:
            particle.HANDFULS = particle.GROUPS = 12
            for size in ((1000, 1000), (180, 220)):
                p = make(num=12, size=size)
                p.heat = 0.5            # so WALL_MAX_SPEED makes no difference
                x, v = p.x.transpose(1, 2, 0).tolist(), p.v.transpose(1, 2, 0).tolist()
                play(p, 4)
                one_by_one(x, v, p.rules.tolist(), 4, size, p.lose_energy, p.heat)
                numpy.testing.assert_allclose(p.x.transpose(1, 2, 0), x, atol=1e-8)
                numpy.testing.assert_allclose(p.v.transpose(1, 2, 0), v, atol=1e-8)
        finally:
            particle.HANDFULS, particle.GROUPS = parts

    def test_steps_of_a_round(self):
        """A round is over after exactly that many steps, with any number of particles"""
        for colors in (1, 2, 5):
            for num in (1, 3, 7, 10, 25, 101):
                p = make(colors, num)
                self.assertEqual(sum(1 for _ in p._round()), p.steps)

    def test_push_and_pull(self):
        for g, further in ((0.5, True), (-0.5, False), (0, None)):
            p = Particles(2, 1, [[0, g], [0, 0]], (1000, 1000))
            p.x[:, 0, 0], p.x[:, 1, 0] = (500, 500), (560, 500)
            p.step(), p.step()
            distance = p.x[0, 1, 0] - p.x[0, 0, 0]
            self.assertEqual(distance > 60 if further else distance < 60, further is not None)
            self.assertEqual(p.x[1, 0, 0], 500)

    def test_out_of_reach(self):
        p = Particles(2, 1, [[0, 1], [1, 0]], (1000, 1000))
        p.x[:, 0, 0], p.x[:, 1, 0] = (300, 500), (401, 500)
        before = p.x.copy()
        play(p, 5)
        numpy.testing.assert_array_equal(p.x, before)
        p.reach = 102
        play(p, 5)
        self.assertGreater(p.x[0, 1, 0] - p.x[0, 0, 0], 101)

    def test_alone(self):
        """A particle does not feel itself, wherever it goes"""
        p = Particles(1, 1, [[-1]], (1000, 1000))
        p.v[0] = 2
        play(p, 10)
        self.assertAlmostEqual(p.v[0, 0, 0], 2 * p.lose_energy ** 10)

    def test_stays_inside(self):
        for size in ((1000, 1000), (600, 1600), (300, 100)):
            p = make(num=30, size=size)
            p.v += 40
            for _ in range(20):
                play(p, 1)
                self.assertTrue(numpy.isfinite(p.x).all())
                self.assertGreaterEqual(p.x.min(), 25)
                self.assertTrue((p.x <= p.size[:, None, None] - 25).all())
                self.assertTrue((p.shown() <= p.size[:, None, None]).all())

    def test_count(self):
        """The ones that are there stay where they are"""
        p = make(5, 20)
        play(p, 3)
        x = p.x.copy()
        p.set_count(5, 30)
        numpy.testing.assert_array_equal(p.x[:, :, :20], x)
        p.set_count(3, 10)
        numpy.testing.assert_array_equal(p.x, x[:, :3, :10])
        play(p, 2)

    def test_resize(self):
        p = make()
        play(p, 2)
        x = p.x.copy()
        p.resize((2000, 500))
        numpy.testing.assert_allclose(p.x, x * numpy.array([2, 0.5])[:, None, None])
        self.assertTrue((p.shown() <= p.size[:, None, None]).all())

    def test_shown(self):
        """It never jumps, and after every two rounds it is where they were two rounds before"""
        p = make(num=40)
        play(p, 4)
        shown, before = p.shown(), p.x.copy()
        numpy.testing.assert_array_equal(shown, p.before)
        for _ in range(3):
            whole = numpy.abs(p.after - p.before).max()
            for _ in range(2 * p.steps):
                p.step()
                self.assertLessEqual(numpy.abs(p.shown() - shown).max(), whole / p.steps)
                shown = p.shown()
            numpy.testing.assert_array_equal(shown, before)
            before = p.x.copy()

    def test_hand(self):
        p = Particles(1, 2, [[0]], (1000, 1000))
        p.x[:, 0, 0], p.x[:, 0, 1] = (500, 500), (900, 900)
        p.pull(560, 500, 0.1)
        self.assertGreater(p.v[0, 0, 0], 0)
        self.assertEqual(p.v[0, 0, 1], 0)
        p.pull(560, 500, -0.2)
        self.assertLess(p.v[0, 0, 0], 0)

    def test_same_start(self):
        a, b = make(seed=5), make(seed=5)
        play(a, 3), play(b, 3)
        numpy.testing.assert_array_equal(a.x, b.x)
        a.respawn()
        self.assertFalse(numpy.array_equal(a.x, b.x))


if __name__ == "__main__":
    unittest.main()
