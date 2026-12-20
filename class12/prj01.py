#############載入套件 / Import packages#############
import pygame  # 載入 pygame
import sys  # 載入系統工具
import os  # 載入作業系統工具
from pygame.locals import *  # 載入 pygame 常數


############定義函式 / Define functions#############
def roll_bg():
    global roll_y
    roll_y = (roll_y + 1) % bg_y
    screen.blit(img_bg, (0, roll_y - bg_y))
    screen.blit(img_bg, (0, roll_y))
    roll_y = (roll_y + 10) % bg_y


##################初始化設定 / Setup##################
# 初始化遊戲
os.chdir(sys.path[0])  # 設定工作目錄
pygame.init()  # 初始化 pygame
clock = pygame.time.Clock()  # 建立時鐘

###############載入圖片 / Load images###############
# 載入背景圖片
img_bg = pygame.image.load("image/space.png")  # 載入背景圖片
img_player_m = pygame.image.load("image/fighter_M.png")  # 載入玩家圖片
img_player_l = pygame.image.load("image/fighter_L.png")
img_player_r = pygame.image.load("image/fighter_R.png")
img_burner = pygame.image.load("image/starship_burner.png")
img_missile = pygame.image.load("image/bullet.png")
player_sprites = {
    "fighter_M": img_player_m,
    "fighter_L": img_player_l,
    "fighter_R": img_player_r,
}

##########遊戲視窗設定 / Game window settings###########
# 設定視窗標題
pygame.display.set_caption("Galaxy Lancer")  # 設定視窗標題

# 取得背景圖片尺寸作為視窗大小
bg_x = img_bg.get_width()  # 取得背景寬度
bg_y = img_bg.get_height()  # 取得背景高度
bg_size = (bg_x, bg_y)  # 設定視窗大小

# 建立視窗
screen = pygame.display.set_mode(bg_size)  # 建立遊戲視窗

# 初始化背景捲動位置
roll_y = 0


##############物件類別 / Object classes###############
class Player:
    def __init__(self, x, y, width, height, color, sprites=None, burner_img=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.speed = 10
        self.sprites = sprites
        self.facing_direction = "M"
        self.burner_img = burner_img
        self.burn_shift = 0

    def draw(self, screen):
        keys = pygame.key.get_pressed()
        show_burner = True
        if keys[K_DOWN]:
            show_burner = False
        if self.burner_img and show_burner:
            burner_w = self.rect.width // 4
            burner_h = self.rect.height // 2
            self.burn_shift = (self.burn_shift + 2) % 12
            burner_img = pygame.transform.scale(self.burner_img, (burner_w, burner_h))
            burner_x = self.rect.centerx - burner_w // 2
            burner_y = self.rect.bottom - burner_h // 2 + self.burn_shift
            screen.blit(burner_img, (burner_x, burner_y))
        if self.sprites:
            sprite_key = f"fighter_{self.facing_direction}"
            if sprite_key in self.sprites:
                sprite = pygame.transform.scale(
                    self.sprites[sprite_key], (self.rect.width, self.rect.height)
                )
                screen.blit(sprite, self.rect)
                return
        else:
            pygame.draw.rect(screen, self.color, self.rect)

    def handle_input(self, keys):
        moved = False
        if keys[K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
            self.facing_direction = "L"
            moved = True
        if keys[K_RIGHT] and self.rect.right < bg_x:
            self.rect.x += self.speed
            self.facing_direction = "R"
            moved = True
        if keys[K_UP] and self.rect.top > 0:
            self.rect.y -= self.speed
            moved = True
        if keys[K_DOWN] and self.rect.bottom < bg_y:
            self.rect.y += self.speed
            moved = True
        if not moved:
            self.facing_direction = "M"


class Missile:
    def __init__(self, x, y, width, height, speed, img=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.speed = speed
        self.active = False
        self.img = img

    def launch(self, x, y):
        self.rect.centerx = x
        self.rect.bottom = y
        self.active = True

    def move(self):
        if self.active:
            self.rect.y += self.speed
            if self.rect.bottom < 0:
                self.active = False

    def draw(self, screen):
        if self.active:
            if self.img:
                missile_img = pygame.transform.scale(
                    self.img, (self.rect.width, self.rect.height)
                )
                screen.blit(missile_img, self.rect)
            else:
                pygame.draw.rect(screen, (255, 255, 0), self.rect)


##############玩家設定 / Player settings###############
player_w = 80
player_h = 80
player_x = (bg_x - player_w) // 2
player_y = bg_y - player_h - 50
player = Player(
    player_x, player_y, player_w, player_h, (0, 255, 0), player_sprites, img_burner
)

##############飛彈設定 / Missile settings###############
missile_w = 12
missile_h = 32
missile_speed = -20
missile_x = 0
missile_y = 0
##############飛彈設定 / Missile settings###############
MISSILE_MAX = 10
missile = [
    Missile(0, 0, missile_w, missile_h, missile_speed, img_missile)
    for _ in range(MISSILE_MAX)
]
msl_cooldown = 0
msl_cooldown_max = 10
##############主程式 / Main program###############

# 取得使用者輸入
while True:  # 持續執行遊戲
    clock.tick(60)  # 限制每秒更新次數

    # 檢查按鍵事件
    for event in pygame.event.get():  # 取得事件
        if event.type == QUIT:  # 檢查離開事件
            sys.exit()  # 結束程式
        elif event.type == KEYDOWN:  # 檢查按鍵事件
            if event.key == K_F1:  # 檢查全螢幕按鍵
                screen = pygame.display.set_mode(bg_size, FULLSCREEN)  # 切換全螢幕
            elif event.key == K_ESCAPE:  # 檢查退出全螢幕按鍵
                screen = pygame.display.set_mode(bg_size)  # 切回視窗模式
            elif event.key == K_SPACE and msl_cooldown == 0:
                for msl in missile:
                    if not msl.active:
                        msl.launch(player.rect.centerx, player.rect.centery)
                        msl.launch(player.rect.centerx, player.rect.top)
                        break
    keys = pygame.key.get_pressed()
    player.handle_input(keys)
    for msl in missile:
        msl.move()
    # 繪製背景
    roll_bg()
    for msl in missile:
        msl.draw(screen)
    player.draw(screen)
    # 更新遊戲畫面
    pygame.display.update()  # 更新遊戲畫面
