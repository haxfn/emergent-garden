"""
AUTHOR: Vishal Paudel
DATE: 5th of March 2023
"""

import asyncio

from src.game import Game

if __name__ == '__main__':
    game = Game()
    asyncio.run(game.run())
