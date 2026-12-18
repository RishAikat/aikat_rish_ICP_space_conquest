# Importing modules
import pygame as pg
from pygame.sprite import Sprite
from settings import *
from utils import *
from os import path
import random

vec = pg.math.Vector2



# Creates Rules For Collisions
def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

# Sets position off of collision
def collide_with_walls(sprite, group, dir):
    hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
    # Horizontal Collisions
    if dir == "x":
        if hits:
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2

            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    
    # Vertical Collisions
    if dir == "y":
        if hits:
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.width / 2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.width / 2
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

# Creates Player Class with Sprite as Super Class
class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_players
        Sprite.__init__(self, self.groups)
        self.game = game
        # This provides us with raster images for use in animation or otherwise
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        #self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()   
        # Player Motion
        self.vel = vec(0,0)
        self.acc = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.cofric = PLAYER_FRIC
        self.hit_rect = PLAYER_HIT_RECT
        # Start with current frames and last update at zero so we can cycle through animations
        self.current_frame = 0
        self.last_update = 0
        # Accounting for the states of the player.
        self.jumping = False
        self.moving = False
        self.gems = 0
        z = 100
        self.collected_planets = 0
        self.killed_enemies = 0
        self.display = True
        self.counter = 1
        self.ammo = MAX_AMMO
        self.lives = z
        #print("player instance created")
        self.load_images()

    # Gets player input
    def get_keys(self):
        keys = pg.key.get_pressed()
        if keys[pg.K_a]:
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_d]:
            self.acc.x = PLAYER_ACC
        if keys[pg.K_w]:
            self.acc.y = -PLAYER_ACC
        if keys[pg.K_s]:
            self.acc.y = PLAYER_ACC
        if keys[pg.K_f]:
            if self.ammo == 0:
                pass
            else:
                self.pew()
                self.ammo -= 1
        if keys[pg.K_c]:
            self.ammo = MAX_AMMO
        # Unsure if required
        # if self.vel.x != 0 and self.vel.y != 0:
        #     self.vel *= 0.707106
    
    # Shoots the projectile
    def pew(self):
        if self.acc.x == 0 and self.acc.y == 0:
            PewPew(self.game, self.hit_rect.centerx, self.rect.centery, TILESIZE/8, TILESIZE/8, 0, -10)
        else:
            PewPew(self.game, self.hit_rect.centerx, self.rect.centery, TILESIZE/8, TILESIZE/8, (self.acc.x)*20, (self.acc.y)*20)

    def jump(self):
        pass
    # Picks Up Player Skins
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0,0, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(0,0, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(0,0, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(0,0, TILESIZE, TILESIZE)]
    # Cycles through Character Animations
    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    #Checks for coin collection
    # def check_coins(self):
    #     hits = pg.sprite.spritecollide(self, self.coins, True)
    #     self.game.score += len(hits)

    #Rules for Character Movement
    def update(self):
        #print(self.pos)
        self.animate()
        self.acc = vec(0,0)
        self.get_keys()
        # self.acc += self.vel * self.cofric
        self.acc.x += self.vel.x * self.cofric
        self.acc.y += self.vel.y * self.cofric
        self.vel += self.acc
        # Limits Max Fall Speed
        # Prompted AI to prevent funneling through tiles
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        # Updates position off of Vel and Acc
        # Used exponential calculation with game.dt to update position
        # Movement in Ice
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc * (self.game.dt ** 2)
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc
        self.pos += self.vel + 0.5 * self.acc
        tile_hits = pg.sprite.spritecollide(self, self.game.all_tiles, False)
        if tile_hits:
            if tile_hits[0].variant == "ice":
                self.cofric = 0
        else:
                self.cofric = -.1
        # Gem Collection
        hits = pg.sprite.spritecollide(self, self.game.all_gems, True)
        for h in hits:
            self.gems += 1
            self.game.score += 1
            self.game.pickup_snd.play()
            for i in range(20):
                Particle(self.game, hits[0].rect.x, hits[0].rect.y, GOLD)
                hits[0].kill()
        # Planet Discovery
        hits = pg.sprite.spritecollide(self, self.game.all_planets, True)
        for h in hits:
            self.game.score += 3
            self.game.pickway_snd.play()
            for i in range(20):
                Particle(self.game, hits[0].rect.x, hits[0].rect.y, GREEN)
                hits[0].kill()
            self.collected_planets += 1
        # Asteroid Collision
        hits = pg.sprite.spritecollide(self, self.game.all_asteroids, False)
        if hits:
            self.lives -= 2
            self.game.score -= 1
            #self.kill()
            self.game.pickdown_snd.play()
            #self.game.next_level('level21.txt')
        # Enemy Collision
        hits = pg.sprite.spritecollide(self, self.game.all_enemies, True)
        for h in hits:
            self.lives -= 1
            self.game.score -= 2
            #self.game.pickup_snd.play()
            for i in range(20):
                Particle(self.game, hits[0].rect.x, hits[0].rect.y, RED)
                hits[0].kill()
        

        
        # Progresses to Next Level        
        hits = pg.sprite.spritecollide(self, self.game.all_stars, False)
        if hits and self.game.level == 0:
            self.collected_planets = 0
            self.killed_enemies = 0
            for sprite in self.game.all_sprites:
                sprite.kill()
            self.game.next_level('level11.txt')
        hits = pg.sprite.spritecollide(self, self.game.all_levels, False)
        if hits and self.game.level == 1:
            if self.collected_planets > 6 and self.killed_enemies > 5:
                self.collected_planets = 0
                self.killed_enemies = 0
                for sprite in self.game.all_sprites:
                    sprite.kill()
                self.game.next_level('level1.txt')
        if hits and self.game.level == 2:
            if self.collected_planets > 16 and self.killed_enemies > 10:
                self.collected_planets = 0
                self.killed_enemies = 0
                for sprite in self.game.all_sprites:
                    sprite.kill()
                self.game.next_level('level2.txt')
        if hits and self.game.level == 3:
            if self.collected_planets > 29 and self.killed_enemies > 31:
                self.collected_planets = 0
                self.killed_enemies = 0
                for sprite in self.game.all_sprites:
                    sprite.kill()
                self.game.next_level('level3.txt')

        hits = pg.sprite.spritecollide(self, self.game.all_pewps, True)
        for h in hits:
            self.lives -= 2 #Enemy.power
            self.game.score -= 3
            #self.game.pickup_snd.play()
            
            for i in range(50):
                Particle(self.game, hits[0].rect.x, hits[0].rect.y, RED)
                hits[0].kill()
        
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

# Copied over and modifed code from class Player
class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        # This provides us with raster images for use in animation or otherwise
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        self.image.set_colorkey(RED)
        #self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y 
        self.speed = 275
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.hit_rect = MOB_HIT_RECT
        # Start with current frames and last update at zero so we can cycle through animations
        self.current_frame = 0
        self.last_update = 0
        # Accounting for the states of the mob.
        self.jumping = False
        self.moving = False
        #print("enemy instance created")
        self.load_images()

    # Picks Up Mob Skins
    def load_images(self):
            self.idle_frames = [self.spritesheet.get_image(64,32, TILESIZE, TILESIZE), 
                                self.spritesheet.get_image(96,0, TILESIZE, TILESIZE), 
                                self.spritesheet.get_image(64,32, TILESIZE, TILESIZE), 
                                self.spritesheet.get_image(96,32, TILESIZE, TILESIZE)]
    
    # Cycles through Mob Animations
    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            # Decides when to switch to next frame
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    #Rules for Mob Movement
    def follow(self,obj):
        # Make the mob follow the player, which is the objective
        direction = vec(obj.rect.centerx - self.rect.centerx, obj.rect.centery - self.rect.centery)
        if direction.length() > 0:
            direction = direction.normalize()
        self.vel = direction
    
    def update(self):   
        self.animate()
        self.follow(self.game.player)
        self.pos += self.vel * self.speed * self.game.dt
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

# Copied over and modifed code from class Mob
class Enemy(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        # This provides us with raster images for use in animation or otherwise
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        self.image.set_colorkey(RED)
        #self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y 
        self.speed = 275
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.hit_rect = MOB_HIT_RECT
        # Start with current frames and last update at zero so we can cycle through animations
        self.current_frame = 0
        self.last_update = 0
        self.lives = 4
        self.shoot_paused_until = 0
        self.duration_ms = 3
        self.count = 0
        #self.power = 1
        # Accounting for the states of the mob.
        self.jumping = False
        self.moving = False
        #print("enemy instance created")
        self.load_images()

    # Picks Up Mob Skins
    def load_images(self):
            self.idle_frames = [self.spritesheet.get_image(32,0, TILESIZE, TILESIZE), 
                                self.spritesheet.get_image(32,0, TILESIZE, TILESIZE), 
                                self.spritesheet.get_image(32,0, TILESIZE, TILESIZE), 
                                self.spritesheet.get_image(32,0, TILESIZE, TILESIZE)]
    # Cycles through Mob Animations
    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            # Decides when to switch to next frame
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.moving:
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def spawn_gem(self):
        x = self.pos.x
        y = self.pos.y
        Gem.spawn_gem(self.game, x, y)

    def update(self):   
        self.animate()
        hits = pg.sprite.spritecollide(self, self.game.all_pews, True)
        for h in hits:
            self.lives -=1
            if self.lives <= 0:
                #self.spawn_gem()
                self.game.score += 2
                self.game.pickwaywaydown_snd.play()
                self.kill()
                self.game.player.killed_enemies += 1
            #self.power += 1
        
        # def has_line_of_sight(self, target, obstacles):
        #     start_pos = self.rect.center
        #     end_pos = (target.rect.centerx, target.rect.centery)

        #     for obstacle in obstacles:
        #         if obstacle.rect.clipline(start_pos, end_pos):
        #            return False  # View is blocked

        #     return True  # View is clear

        # #if has_line_of_sight(self, self.game.player, self.game.all_asteroids) == True:
        
        # self.shoot_paused_until = pg.time.get_ticks() + self.duration_ms
        # current_time = pg.time.get_ticks()
        # if current_time >= self.shoot_paused_until:
        #     for i in range(4):
        #         PewPewPew(self.game, (self.rect.x+16), (self.rect.y+16), TILESIZE/8, TILESIZE/8, self.game.player)
        self.count += 1
        if self.count == 100:
            PewPewPew(self.game, (self.rect.x+16), (self.rect.y+16), TILESIZE/8, TILESIZE/8)
            self.count = 0
   
        # self.countdown = Cooldown()
        # self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        # self.countdown.ticking()
        # self.pos += self.vel * self.speed * self.game.dt
        # if self.countdown.delta > 1:
        #     for i in range(4):
        #          PewPewPew(self.game, (self.rect.x+16), (self.rect.y+16), TILESIZE/8, TILESIZE/8, self.game.player)



        
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

# Creates Wall Class with Sprite as Super Class
class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        #print("Wall Instance Created")

# Copied Wall Class to make Asteroid Class with Sprite as Super Class
class Asteroid(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_asteroids
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = self.spritesheet.get_image(0,32, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        self.current_frame = 0
        self.last_update = 0
        #print("Asteroid Instance Created")

    def update(self):
        hits = pg.sprite.spritecollide(self, self.game.all_players, False)
        if hits:
            # x = self.rect.x
            # y = self.rect.y
            self.game.player.lives -= 2
            self.game.score -= 1
            #self.kill()
            self.game.pickdown_snd.play()
            self.kill()

            # self.event_time = floor((pg.time.get_ticks())/1000)
            # if floor((pg.time.get_ticks())/1000) - self.event_time == 2500:
            #     Asteroid(self, self.game, x, y)

# Copied Wall Class to Make FloorTile Class with Sprite as Super Class
class FloorTile(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_tiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheetice.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE,TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos 
        #print("Tile Instance Created")
        self.variant = ""
        self.current_frame = 0
        self.last_update = 0
        self.load_images()  

    # Takes images from spritesheet
    def load_images(self):
        self.idle_frames = [self.spritesheet.get_image(0, 0, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(32, 0, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(64, 0, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(96, 0, TILESIZE, TILESIZE),
                            self.spritesheet.get_image(0, 32, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(32, 32, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(64, 32, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(96, 32, TILESIZE, TILESIZE),
                            self.spritesheet.get_image(0, 64, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(32, 64, TILESIZE, TILESIZE),
                            self.spritesheet.get_image(64, 64, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(96, 64, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(0, 96, TILESIZE, TILESIZE), 
                            self.spritesheet.get_image(32, 96, TILESIZE, TILESIZE)]
            
        # Cycles through Ice Animations
    def animate(self):
        now = pg.time.get_ticks()
        if now - self.last_update > 350:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
            bottom = self.rect.bottom
            self.image = self.idle_frames[self.current_frame]
            self.rect = self.image.get_rect()
            self.rect.bottom = bottom

    def update(self):
        self.animate()

# Copied Wall Class to Make Particle Class with Sprite as Super Class
class Particle(Sprite):
    def __init__(self, game, x, y, color):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/4, TILESIZE/4))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.vel = vec(random.randint(-180,180),random.randint(-180,180))
        self.pos = vec(x,y)
        self.speed = 0.25
        self.rect.center = self.pos
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)
        #print("Particle Instance Created")
        #print(self.rect.x)
        #print(self.rect.y)

    # Randomizes Directions and Removes after Duration
    def update(self):
        self.countdown.ticking()
        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.delta > 1:
            self.kill()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

# Copied Wall Class to Make Gem Class with Sprite as Super Class
class Gem(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_gems
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = self.spritesheet.get_image(96,128, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        #print("Gem Instance Created")

    def spawn_gem(game, x, y):
        new_sprite = Gem(game, x, y)
        game.all_sprites.add(new_sprite)

# Copied Gem Class to Make Planet Class with Sprite as Super Class
class Planet(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_planets
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        skins = [self.spritesheet.get_image(64,32, TILESIZE, TILESIZE), 
                 self.spritesheet.get_image(96,32, TILESIZE, TILESIZE), 
                 self.spritesheet.get_image(0,64, TILESIZE, TILESIZE), 
                 self.spritesheet.get_image(32,64, TILESIZE, TILESIZE), 
                 self.spritesheet.get_image(64,64, TILESIZE, TILESIZE), 
                 self.spritesheet.get_image(96,64, TILESIZE, TILESIZE), 
                 self.spritesheet.get_image(0,96, TILESIZE, TILESIZE)]
        self.image = random.choice(skins)
        #self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        #print("Planet Instance Created")

# Copied Gem Class to Make Level Class with Sprite as Super Class
class Level(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_levels
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = self.spritesheet.get_image(32,96, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        #print("LevelUp Instance Created")

# Copied Particle Class to Make Projectile Class with Sprite as Super Class
class PewPew(Sprite):
    def __init__(self, game, x, y, w, h, sx, sy):
        self.groups = game.all_sprites, game.all_pews
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((w,h))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.radius = TILESIZE / 8
        pg.draw.circle(self.image, YELLOW, self.rect.center, self.radius)
        self.rect.x = x
        self.rect.y = y
        self.speed_x = sx
        self.speed_y = sy
        self.fired = False

    def update(self):
        hits = pg.sprite.spritecollide(self, self.game.all_asteroids, False)
        if hits:
            self.kill()
        self.rect.x += self.speed_x
        self.rect.y += self.speed_y

        if self.rect.y < 0 or self.rect.y > HEIGHT or self.rect.x < 0 or self.rect.x > WIDTH:
            self.kill()

# Copied PewPew Class to Make Another Projectile Class with Sprite as Super Class
class PewPewPew(Sprite):
    def __init__(self, game, x, y, w, h):
        self.groups = game.all_sprites, game.all_pewps
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((w,h))
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.radius = TILESIZE / 8
        pg.draw.circle(self.image, YELLOW, self.rect.center, self.radius)
        self.rect.x = x
        self.rect.y = y
        self.objx = self.game.player.rect.centerx
        self.objy = self.game.player.rect.centery
        self.count = 0
        self.fired = False

    def update(self):
        self.rect.centerx += (self.objx - self.rect.centerx)/60
        self.rect.centery += (self.objy - self.rect.centery)/60
        if self.count >= 61:
            self.kill()
        self.count += 1
        
        if self.rect.y < 0 or self.rect.y > HEIGHT or self.rect.x < 0 or self.rect.x > WIDTH:
            self.kill()
        hits = pg.sprite.spritecollide(self, self.game.all_asteroids, False)
        if hits:
            self.kill()

# Copied Asteroid Class to make Arrow Classes with Sprite as Super Class
class LeftArrow(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_arrows
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheetarrow.png"))
        self.image = self.spritesheet.get_image(32,32, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
class DownArrow(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_arrows
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheetarrow.png"))
        self.image = self.spritesheet.get_image(0,32, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
class UpArrow(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_arrows
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheetarrow.png"))
        self.image = self.spritesheet.get_image(0,0, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
class RightArrow(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_arrows
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheetarrow.png"))
        self.image = self.spritesheet.get_image(32,0, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
class Star(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_stars
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "spritesheetarrow.png"))
        self.image = self.spritesheet.get_image(0,64, TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos