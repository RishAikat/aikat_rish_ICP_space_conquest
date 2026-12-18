    # This file was created by: Rish Aikat
# Content inspired by: Chris Cozort
# I do solemnly swear to create concise and informative comments

'''

BBBBBBBBBBBBBBBBBBBBBBBBUUUBBBB
B...G.....E..I.E.....PPPPPPPPPB
B..E.1P..1.1...GG...II..IG....B
B.1.....1111111111111111111111B
B.II......11.....1.1..1....I..B
B.1..P..1IIIIIII.IIIIIIIIIIIIIB
B.1..1P....1...1..1.P1I.11....B
B11111111111111111.1111....E..B
B1.E....111.1..1111..1.1..G1.1B
B1.111G1.1I.E1.1..1...P..1...1B
B...1E1E.IIIIIIIIIIII.IIII.E1.B
B..1.P111111111111111111111111B
B1I.1E.I...I.1I.E11I1III.E.1.EB
B.EE..1IIIIIIIIIIIIIIIIII.II..B
B..IIIIIIIIIIIIIIIIIIIIIII.I..B
B1111111111111111111111...1...B
BE.1..1..I..1E..1....1.E......B
B...E1..1E....1P.1G.1..111E11.B
B1...1I..I.I.EI.IIII.IE.I.I.I.B.
B1...GE.PE11111111111111111111B.
B........IIII...I.I1..I...PPPPB
BI1.....I..IIIII..PI...I..PPPPB
B..PI.....G...I.I1.I....1.PPP9B
BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB

The game engine consists of three (four) basic components:
Input - keys, buttons, voice, mouse, touch, breath, movement, control stick
Process - input processed (direction of control, magnitude)
Output - Draw new frames pixels, sound, haptic (senses)
(Store)
change test

GOALS: Collect all Coins, Avoid Enemies
RULES: Don't get hit by enemies, Complete Level in Timer
FEEDBACK: Sounds, Changes in screen
FREEDOM: Can move as desired within map
'''

#Importing required modules

import pygame as pg
from os import path
from settings import *
from sprites import *
from utils import *
import time


# Class Blueprint for Entire Game
class Game:
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        #print('game class initialized')
        self.clock = pg.time.Clock()
        self.running = True
        self.playing = True
        self.score = 0
        self.highscore = 0

    #Loading files
    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir,"highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')
        self.snd_dir = path.join(self.game_dir, 'sounds')
        self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "coin.flac"))
        self.pickdown_snd = pg.mixer.Sound(path.join(self.snd_dir, "8bit_bomb_explosion.wav"))
        self.pickwaydown_snd = pg.mixer.Sound(path.join(self.snd_dir, "ouch1.mp3"))
        self.pickwaywaydown_snd = pg.mixer.Sound(path.join(self.snd_dir, "sci-fi 1_2.wav"))
        self.pickway_snd = pg.mixer.Sound(path.join(self.snd_dir, "Accept.mp3"))
        self.map = Map(path.join(self.game_dir, map))
        # Creates file if does not exist
        try:
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("Hello World!")
            #print("File created successfully.")
        except FileExistsError:
            #print("File already exists. No action taken.")
            pass

        # Open file to try set highscore with except set to 0
        with open(self.game_save_file, 'r') as f:
            try:
                #if self.game.score > self.highscore:
                self.highscore = int(f.read())
                #print("Highscore Set")
            except:
                self.highscore = 0
                #print("Highscore 0")

    def next_level(self, level):
        self.load_data(level)
        self.level += 1
        if self.level > 1:
            self.text_display = False
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'B':
                    Wall(self, col, row)
                if tile == '1':
                    Asteroid(self, col, row)
                if tile == 'U':
                    Level(self, col, row)
                if tile == 'I':
                    f = FloorTile(self, col, row)
                    f.variant = 'ice'
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'E':
                    Enemy(self, col, row)
                if tile == '9':
                    self.player = Player(self, col, row)
                if tile == 'P':
                    Planet(self, col, row)
                if tile == 'G':
                    Gem(self, col, row)
        pg.mixer.music.load(path.join(self.snd_dir, "bg_msc.ogg"))
        pg.mixer.music.play(loops=-1)
    
    def new(self):
        self.load_data('level0.txt')
        self.text_display = True
        self.level = 0
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_asteroids = pg.sprite.Group()
        self.all_stars = pg.sprite.Group()
        self.all_arrows = pg.sprite.Group()
        self.all_enemies = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_gems = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()
        self.all_tiles = pg.sprite.Group()
        self.all_planets = pg.sprite.Group()
        self.all_levels = pg.sprite.Group()
        self.all_pews = pg.sprite.Group()
        self.all_players = pg.sprite.Group()
        self.all_pewps = pg.sprite.Group()
        # Instantiate Player Here 
        # Instantiates  all sprite classes
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'B':
                    Wall(self, col, row)
                if tile == '1':
                    Asteroid(self, col, row)
                if tile == '3':
                    LeftArrow(self, col, row)
                if tile == '4':
                    UpArrow(self, col, row)
                if tile == '5':
                    RightArrow(self, col, row)
                if tile == '6':
                    DownArrow(self, col, row)
                if tile == '7':
                    Star(self, col, row)
                if tile == 'U':
                    Level(self, col, row)
                if tile == 'I':
                    f = FloorTile(self, col, row, CYAN)
                    f.variant = 'ice'
                
                
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'E':
                    Enemy(self, col, row)
                if tile == '9':
                    self.player = Player(self, col, row)
                if tile == 'P':
                    Planet(self, col, row)
                if tile == 'G':
                    Gem(self, col, row)
        pg.mixer.music.load(path.join(self.snd_dir, "bg_msc.ogg"))
        pg.mixer.music.play(loops=-1)
    def run(self):
        while self.running:
            self.dt = self.clock.tick(FPS)/1000
            self.events() # Gets Player Input
            self.update() # Updates Game
            self.draw() # Draws Sprites

    # Checks to see if quit
    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.score > self.highscore:
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))
                if self.playing:
                    self.playing = False
                self.running = False

    # This block of code handles processing of changes based on input
    def update(self):
        self.all_sprites.update()

    # Prints text on the screen
    def draw_text(self, text, size, color, x, y):
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    #Draws game components
    def draw(self):
        self.screen.fill(BLACK)
        self.all_sprites.draw(self.screen)
        #self.draw_text("Frames per second: " + str(floor(1/self.dt)), 24, WHITE, WIDTH/2, HEIGHT/1.5)
        self.draw_text(f"Score:{self.score} ", 24, YELLOW, WIDTH/2, HEIGHT/9)
        self.draw_text(f"High Score:{self.highscore} ", 24, GOLD, WIDTH/2, HEIGHT/13)
        self.draw_text(f"Lives:{self.player.lives} ", 24, PINK, WIDTH/2, HEIGHT/19)
        #self.draw_text(f"P:{self.player.collected_planets} ", 24, GREEN, WIDTH/2, HEIGHT/1.2)
        #self.draw_text(f"E:{self.player.killed_enemies} ", 24, GREEN, WIDTH/2, HEIGHT/1.35)
        if self.text_display == True:
            self.draw_text("Follow the green arrows", 18, GREEN, WIDTH/7, HEIGHT/4.8)
            self.draw_text("Bullets go in direction of player", 18, GREEN, WIDTH/6.4, HEIGHT/7.6)
            self.draw_text("Collect the planets", 1, GREEN, WIDTH/7, HEIGHT/7)
            self.draw_text("Collect the gems", 18, GREEN, WIDTH/7, HEIGHT/6.4)
            self.draw_text("Avoid the asteroids", 18, GREEN, WIDTH/7, HEIGHT/5.7)
            self.draw_text("Kill the enemies", 18, GREEN, WIDTH/7, HEIGHT/5.2)
            self.draw_text("If done, proceed to next level (Fast Forwards, blue arrows)", 18, GREEN, WIDTH/4, HEIGHT/8.5)
        self.draw_text("WASD - Move, F - Shoot, C - Reload", 16, BLUE, WIDTH/2, HEIGHT/1.06)
        self.draw_text("Collect all planets/gems, Kill all enemies", 16, RED, WIDTH/8, HEIGHT/420)
        pg.display.flip()
        if self.player.lives <= 0:
            self.pickwaydown_snd.play()
            self.draw_text("GAME OVER", 160, RED, WIDTH/2, HEIGHT/2.5)
            self.pickwaydown_snd.play()
            pg.display.flip()
            self.pickwaydown_snd.play()
            time.sleep(3)
            pg.quit()


#Starts Game
if __name__ == "__main__":
    g = Game()


while g.running:
    g.new()
    g.run()

pg.quit()