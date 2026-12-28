"""Defaults, colors, and sets of rules
"""

PARTICLE_DEFAULT_SPAWN_NUM = 100        # of each color
PARTICLE_MAX_SPAWN_NUM = 200

# ADVANCED CONTROLS
FRAME_RATE = 60
SPEED = 6                               # rounds in a second. In one, every particle looks at every other
MAX_SPEED = 20
MAX_STEP_TIME = 0.009                   # seconds in each frame, the rest is for drawing
TRAILS = 2                              # seconds until they are gone

PARTICLE_LOSE_ENERGY = 1 - 0.9 / 1000   # what is left of the velocity after looking at one particle
PARTICLE_FORCE_LOWER_RANGE = 1
PARTICLE_FORCE_UPPER_RANGE = 100
PARTICLE_POWER_OF_DISTANCE = 1          # with 1 the force is the same at every distance, with 2 it is 1 / distance

WALL_HEAT = 2.5                         # a particle leaves the wall this much faster than it came
WALL_MAX_SPEED = 1                      # but not faster than this, or it could get faster and faster between the walls
WALL_BOUNDARY = 25

HAND_REACH = 180                        # the mouse, or a finger
HAND_FORCE = 0.35

# ALMOST NEVER CHANGES:
SCREEN_DIM = (1000, 1000)
SPACE_AREA = 1000 * 1000                # on every screen, only the shape is different
PARTICLE_DEFAULT_RADIUS = 3

# THE RULES
# Each row is one color, and how strongly it is pushed away by red, yellow, green, blue and white.
# If the number is negative, it is pulled. All of them have been in this file at some time
COLORS = ("red", "yellow", "green", "blue", "white")
RULES = {
    # 5th of March 2023, "Best Set of Parameters", when there was no white
    "wanderers": {
        "colors": 4,
        "heat": 1,
        "rules": (
            (-0.65, -0.1, -0.3, 0.55, 0),
            (0.6, -0.6, 0.4, -0.3, 0),
            (-0.4, 0.5, 0.15, -0.2, 0),
            (-0.4, 0.5, 0.5, -0.5, 0),
            (0, 0, 0, 0, 0),
        ),
    },
    # 6th of March 2023, with white
    "cells": {
        "colors": 5,
        "heat": 2.5,
        "rules": (
            (-0.65, -0.2, -0.3, 0.55, 0.7),
            (0.6, -0.6, 0.4, -0.3, -0.1),
            (-0.4, 0.5, 0.3, -0.2, 0.5),
            (-0.4, -0.7, 0.5, -0.5, -0.2),
            (0.4, -0.3, -0.6, -0.2, -0.3),
        ),
    },
    # 14th of June 2023, red does not like itself any more
    "crystals": {
        "colors": 5,
        "heat": 2.5,
        "rules": (
            (0.65, -0.2, -0.3, 0.55, 0.7),
            (0.6, -0.6, 0.4, -0.3, -0.1),
            (-0.4, 0.5, 0.3, -0.2, 0.5),
            (-0.4, -0.7, 0.5, -0.5, -0.2),
            (0.4, -0.3, -0.6, 0.8, -0.3),
        ),
    },
}
DEFAULT_RULES = "wanderers"

# Colors of the particles, in the order of COLORS
THEME_DARK = {
    "back": (0, 0, 0),
    "particles": ((255, 74, 94), (255, 201, 53), (31, 200, 160), (106, 139, 255), (243, 245, 250)),
    "glow": 0.38,
}
THEME_LIGHT = {
    "back": (255, 255, 255),
    "particles": ((208, 16, 76), (196, 134, 0), (0, 168, 138), (47, 98, 217), (29, 33, 42)),
    "glow": 0.2,
}
