#############載入套件 / Import packages#############
import pygame  # 載入 pygame
import sys  # 載入系統工具
import os  # 載入作業系統工具
from pygame.locals import *  # 載入 pygame 常數


############定義函式 / Define functions#############


##################初始化設定 / Setup##################
# 初始化遊戲
os.chdir(sys.path[0])  # 設定工作目錄
pygame.init()  # 初始化 pygame
clock = pygame.time.Clock()  # 建立時鐘

###############載入圖片 / Load images###############
# 載入背景圖片
img_bg = pygame.image.load("image/space.png")  # 載入背景圖片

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

# 更新遊戲畫面
    pygame.display.update()  # 更新遊戲畫面
