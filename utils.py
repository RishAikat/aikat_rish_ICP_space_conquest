# Importing modules
import pygame as pg
from settings import *
from sprites import *
from math import floor

#Instantiates Map
class Map:
    def __init__(self, filename):
        self.data = []

        with open(filename, 'rt') as f:
            for line in f:
                self.data.append(line.strip())

        # self.tilewidth = len(self.data[0])
        # self.tileheight = len(self.data)
        # self.width = self.tilewidth * TILESIZE
        # self.height = self.tileheight * TILESIZE
        #print('map instantiated')

# Creates And Updates Character
class Spritesheet:
    def __init__(self, filename):
        self.spritesheet = pg.image.load(filename).convert()

    def get_image(self, x, y, width, height):
        image = pg.Surface((width, height))
        image.blit(self.spritesheet, (0,0), (x, y, width, height))
        # New variable to rotate/translate/scale
        new_image = pg.transform.scale(image, (width, height))
        image = new_image
        return image

# Formula to Kill Particles
class Cooldown():
    def __init__(self):
        self.current_time = 0
        self.event_time = 0
        self.delta = 0
    def ticking(self):
        self.current_time = floor((pg.time.get_ticks())/1000)
        self.delta = self.current_time - self.event_time
    def timer(self):
        self.current_time = floor((pg.time.get_ticks())/1000)

# class Refresh_Map():
#     for row, tiles in enumerate(self.map.data):
#         for col, tile in enumerate(tiles):
#             if tile == 'B':
#                 Wall(self, col, row)
#             if tile == '1':
#                 Asteroid(self, col, row)
#             if tile == 'U':
#                 Level(self, col, row)
#             if tile == 'I':
#                 f = FloorTile(self, col, row, CYAN)
#                 f.variant = 'ice'
            
            
#     for row, tiles in enumerate(self.map.data):
#         for col, tile in enumerate(tiles):
#             if tile == 'M':
#                 Mob(self, col, row)
#             if tile == 'E':
#                 Enemy(self, col, row)
#             if tile == '9':
#                 self.player = Player(self, col, row)
#             if tile == 'P':
#                 Planet(self, col, row)
#             if tile == 'G':
#                 Gem(self, col, row)