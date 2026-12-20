###################### 載入套件 ######################
import pygame  # 載入 pygame 套件，用來製作遊戲
import sys  # 載入 sys 套件，用來處理系統相關功能
import random  # 載入 random 套件，用來產生隨機數
import os  # 載入 os 套件，用來處理檔案與目錄相關功能

os.chdir(sys.path[0])  # 設定工作目錄為程式所在的目錄
###################### 全域變數 ######################
score = 0  # 記錄遊戲分數
highest_score = 0  # 記錄最高分數
game_over = False  # 記錄遊戲是否結束
initial_platform_y = 0
spring_chance = 0.2  # 記錄彈簧出現的機率
special_platform_chance = 0.2  # 記錄特殊平台出現的機率
springs = []  # 記錄彈簧物件的列表
monsters = []  # 記錄怪獸物件的列表


###################### 定義函式 ######################
def load_doodle_sprites():
    img_path = os.path.join("image", "src.png")
    source_image = pygame.image.load(img_path).convert_alpha()
    sprite_data = {
        "std_platform": (0, 0, 116, 30),
        "moving_platform": (0, 36, 116, 30),
        "break_platform": (0, 145, 124, 33),
        "spring_normal": (376, 188, 71, 35),
        "player_left_jumping": os.path.join("image", "l.png"),
        "player_left_falling": os.path.join("image", "ls.png"),
        "player_right_jumping": os.path.join("image", "r.png"),
        "player_right_falling": os.path.join("image", "rs.png"),
    }
    sprites = {}
    for name, data in sprite_data.items():
        if name.startswith("player_"):
            try:
                sprites[name] = pygame.image.load(data).convert_alpha()
            except Exception as e:
                print(f"Error loading image {data}: {e}")
        else:
            try:
                x, y, width, height = data
                sprites[name] = source_image.subsurface(
                    pygame.Rect(x, y, width, height)
                )
            except ValueError as e:
                print(f"Error unpacking sprite data for {name}: {e}")
    return sprites


###################### 物件類別 ######################
# 定義遊戲中會使用到的物件類別
# 例如：主角、敵人、障礙物等
class Player:
    def __init__(self, x, y, width, height, color, sprites=None):
        self.rect = pygame.Rect(x, y, width, height)  # 設定主角的矩形範圍
        self.color = color  # 設定主角的顏色
        self.speed = 5  # 設定主角的移動速度
        self.velocity_y = 0  # 設定主角的垂直速度
        self.jump_power = -12  # 設定主角的跳躍力量
        self.gravity = 0.5  # 設定重力加速度
        self.on_platform = False  # 設定主角是否在平台上
        self.sprites = sprites  # 設定主角的精靈圖片
        self.facing_right = True  # 設定主角的面向方向，初始為向左
        self.jumping = True  # 設定主角是否正在跳躍，初始為 False

    def draw(self, display_area):
        direction = "right" if self.facing_right else "left"
        state = "jumping" if self.jumping else "falling"
        sprite_key = f"player_{direction}_{state}"
        if self.sprites and sprite_key in self.sprites:
            sprite = self.sprites[sprite_key]
            sprite = pygame.transform.scale(
                self.sprites[sprite_key], (self.rect.width, self.rect.height)
            )

            sprite_rect = sprite.get_rect(center=self.rect.center)
            display_area.blit(sprite, sprite_rect)
        else:
            pygame.draw.rect(display_area, self.color, self.rect)
        # 在指定的顯示區域上繪製主角

    def move(self, direction, bg_x):
        self.rect.x += direction * self.speed  # 根據方向移動主角的 x 座標
        if direction < 0:
            self.facing_right = True  # 設定主角面向左邊
        elif direction > 0:
            self.facing_right = False  # 設定主角面向右邊
        if self.rect.right < 0:  # 如果主角超出左邊界
            self.rect.left = bg_x  # 將主角的 x 座標設為左邊界
        elif self.rect.left > bg_x:  # 如果主角超出右邊界
            self.rect.right = 0  # 將主角的 x 座標設為右邊界

    def apply_gravity(self):
        self.velocity_y += self.gravity  # 將重力加速度加到垂直速度上
        self.rect.y += self.velocity_y  # 根據垂直速度更新主角的 y 座標
        self.jumping = self.velocity_y < 0  # 設定主角是否正在跳躍

    def check_spring_collision(self, springs):
        if self.velocity_y > 0:
            cheak_points = max(1, int(abs(self.velocity_y) / 5))
            step_y = self.velocity_y / cheak_points
            for spring in springs:
                for i in range(cheak_points):
                    test_rect = self.rect.copy()
                    test_rect.y += i * step_y
                    if (
                        test_rect.bottom >= spring.rect.top
                        and test_rect.bottom <= spring.rect.bottom
                        and test_rect.right >= spring.rect.left
                        and test_rect.left <= spring.rect.right
                    ):
                        self.rect.bottom = spring.rect.top  # 將主角的底部設為彈簧的頂部
                        self.velocity_y = self.jump_power * 2
                        if spring_sound:
                            spring_sound.play()  # 播放彈簧音效
                        return True

        return False

    def check_platform_collision(self, platforms):
        if self.velocity_y > 0:
            cheak_points = max(1, int(abs(self.velocity_y) / 5))
            step_y = self.velocity_y / cheak_points
            for platform in platforms:
                if platform.is_special and platform.is_touched:
                    continue  # 如果平台是特殊平台且已被觸碰，則跳過碰撞檢查
                for i in range(cheak_points):
                    test_rect = self.rect.copy()
                    test_rect.y += i * step_y
                    if (
                        test_rect.bottom >= platform.rect.top
                        and test_rect.bottom <= platform.rect.bottom
                        and test_rect.right >= platform.rect.left
                        and test_rect.left <= platform.rect.right
                    ):
                        if platform.is_special:
                            platform.is_touched = True  # 設定特殊平台已被觸碰
                        self.rect.bottom = platform.rect.top
                        # 將主角的底部設為平台的頂部
                        self.velocity_y = self.jump_power  # 將垂直速度設為 0
                        self.on_platform = True  # 設定主角在平台上
                        if jump_sound:
                            jump_sound.play()  # 播放跳躍音效
                        return True
        return False


class Platform:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        color,
        is_special=False,
        sprites=None,
        is_moving=False,
        speed=0,
    ):
        self.rect = pygame.Rect(x, y, width, height)  # 設定平台的矩形範圍
        self.color = color  # 設定平台的顏色
        self.is_special = is_special  # 設定彈簧是否為特殊彈簧
        self.is_touched = False  # 設定特殊彈簧是否已被觸碰
        self.sprites = sprites  # 設定平台的精靈圖片
        self.is_moving = is_moving
        self.speed = speed

    def draw(self, display_area):
        if self.is_special and self.is_touched:
            return  # 如果彈簧是特殊彈簧且已被觸碰，則不繪製
        if self.is_moving:
            sprite_key = "moving_platform"
        elif self.is_special:
            sprite_key = "break_platform"
        else:
            sprite_key = "std_platform"
        if self.sprites and sprite_key in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites[sprite_key], (self.rect.width, self.rect.height)
            )
            display_area.blit(sprite, self.rect)
        else:
            if self.is_moving:
                pygame.draw.rect(display_area, (0, 120, 255), self.rect)
            else:
                pygame.draw.rect(display_area, self.color, self.rect)
        # 在指定的顯示區域上繪製平台

    def update(self):
        if not self.is_moving:
            return
        self.rect.x += self.speed
        if self.rect.left <= 0:
            self.rect.left = 0
            self.speed = abs(self.speed)
        elif self.rect.right >= bg_x:
            self.rect.right = bg_x
            self.speed = -abs(self.speed)


class Spring:
    def __init__(self, x, y, width, height, color, sprites=None, platform=None):
        self.rect = pygame.Rect(x, y, width, height)  # 設定彈簧的矩形範圍
        self.color = color  # 設定彈簧的顏色
        self.sprites = sprites  # 設定彈簧的精靈圖片
        self.platform = platform
        self.offset_x = x - platform.rect.x if platform else 0

    def draw(self, display_area):
        if self.sprites and "spring_normal" in self.sprites:
            sprite = pygame.transform.scale(
                self.sprites["spring_normal"], (self.rect.width, self.rect.height)
            )
            display_area.blit(sprite, self.rect)
        else:
            pygame.draw.rect(display_area, self.color, self.rect)

    def move_with_platform(self, dy):
        # 在指定的顯示區域上繪製彈簧
        self.rect.y += dy  # 將彈簧的 y 座標加上 dy，讓彈簧跟著平台移動

    def follow_platform(self):
        if self.platform:
            self.rect.x = self.platform.rect.x + self.offset_x


class Monster:
    def __init__(self, x, y, width=42, height=38, platform=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.speed = random.choice((-1.8, 1.8))
        self.alive = True
        self.animation_frame = 0
        self.platform = platform
        self.offset_x = x - platform.rect.x if platform else 0

    def update(self):
        self.rect.x += self.speed
        left_bound = self.platform.rect.left if self.platform else 0
        right_bound = self.platform.rect.right if self.platform else bg_x
        if self.rect.left <= left_bound:
            self.rect.left = left_bound
            self.speed = abs(self.speed)
        elif self.rect.right >= right_bound:
            self.rect.right = right_bound
            self.speed = -abs(self.speed)
        self.offset_x = self.rect.x - self.platform.rect.x if self.platform else 0
        self.rect.y = self.platform.rect.top - self.rect.height if self.platform else self.rect.y
        self.animation_frame = (self.animation_frame + 1) % 60

    def draw(self, display_area):
        if not self.alive:
            return

        body_color = (165, 70, 220)
        outline_color = (70, 30, 100)
        pygame.draw.rect(display_area, outline_color, self.rect.inflate(4, 4), 3)
        pygame.draw.rect(display_area, body_color, self.rect)

        eye_y = self.rect.top + 10
        pygame.draw.circle(display_area, (255, 255, 255),
                           (self.rect.left + 12, eye_y), 7)
        pygame.draw.circle(display_area, (255, 255, 255),
                           (self.rect.right - 12, eye_y), 7)
        pygame.draw.circle(display_area, (30, 30, 30),
                           (self.rect.left + 14, eye_y), 3)
        pygame.draw.circle(display_area, (30, 30, 30),
                           (self.rect.right - 14, eye_y), 3)

        bounce = 2 if self.animation_frame < 30 else 0
        mouth_rect = pygame.Rect(
            self.rect.left + 10,
            self.rect.bottom - 14 - bounce,
            self.rect.width - 20,
            8,
        )
        pygame.draw.rect(display_area, (255, 180, 180), mouth_rect)


###################### 初始化設定 ######################
pygame.init()  # 初始化 pygame 所有模組
pygame.mixer.init()  # 初始化 pygame 的音效模組
try:
    jump_sound = pygame.mixer.Sound("jump.mp3")
    print(f"初始化音效模組成功")
except Exception as e:
    print(f"初始化音效模組失敗: {e}")
try:
    spring_sound = pygame.mixer.Sound("spring.mp3")  # 載入跳躍音效檔案
    print(f"載入音效檔案成功")
except Exception as e:
    print(f"載入音效檔案失敗: {e}")
    spring_sound = None  # 如果載入失敗，將音效設為 None
FPS = pygame.time.Clock()  # 建立時鐘物件，用來控制遊戲更新速度

###################### 遊戲視窗設定 ######################
# 設定遊戲視窗的大小、標題與背景顏色
bg_x = 400
bg_y = 600
bg_size = (bg_x, bg_y)
pygame.display.set_caption("Doodle Jump")  # 設定遊戲視窗標題
screen = pygame.display.set_mode(bg_size)  # 設定遊戲視窗大小
###################### 載入圖片 ######################
try:
    sprites = load_doodle_sprites()  # 載入遊戲所需
    use_sprites = True
    print(f"成功載入圖片{len(sprites)}個精靈圖片")
except Exception as e:
    print(f"載入圖片失敗: {e}")
    print("請確認 images 資料夾是否存在，並且包含所需的圖片檔案。")
    sprites = None
    use_sprites = False
###################### 主角設定 ######################
# 設定主角的外觀、位置、移動速度等屬性
player_w = 50
player_h = 50
player_x = (bg_x - player_w) // 2
player_y = bg_y - player_h - 50
player = Player(
    player_x, player_y, player_w, player_h, (0, 255, 0), sprites
)  # 建立主角物件，設定位置、大小與顏色
###################### 平台設定 ######################
platform_w = 80
platform_h = 20
platforms = []
platform_x = (bg_x - platform_w) // 2
platform_y = bg_y - platform_h - 10
platform = Platform(
    platform_x, platform_y, platform_w, platform_h, (100, 100, 100), False, sprites
)
# 建立平台物件，設定位置、大小與顏色
platforms.append(platform)  # 將平台物件加入平台列表
if score > 50 and random.random() < 0.20:
    monster_x = platform.rect.centerx - 21
    monster = Monster(
        max(platform.rect.left, min(monster_x, platform.rect.right - 42)),
        platform.rect.top - 38,
        platform=platform,
    )
    monsters.append(monster)
platform_count = random.randint(8, 10) + 10  # 隨機生成平台數量
for i in range(platform_count):
    x = random.randint(0, bg_x - platform_w)  # 隨機生成平台的 x 座標
    y = (bg_y - 100) - (i * 60)  # 計算平台的 y 座標，讓平台間隔一定距離
    platform = Platform(
        x, y, platform_w, platform_h, (100, 100, 100), False, sprites
    )  # 建立平台物件，設定位置、大小與顏色
    platforms.append(platform)  # 將平台物件加入平台列表

if len(platforms) > 3:
    monster_platform = platforms[3]
    monster = Monster(
        monster_platform.rect.centerx - 21,
        monster_platform.rect.top - 38,
        platform=monster_platform,
    )
    monsters.append(monster)

######################字行設定 ######################
font = pygame.font.SysFont("Microsoft JhengHei", 24)  # 設定字型與大小


###################### 自訂程式 ######################
def update_camera():
    global score, initial_player_y, springs, monsters
    screen_middle = bg_y // 2
    if player.rect.y < screen_middle:
        camera_move = screen_middle - player.rect.y
        player.rect.y = screen_middle
        score += int(camera_move / 10)
        for platform in platforms:
            platform.rect.y += camera_move
        for spring in springs:
            spring.move_with_platform(camera_move)
        for monster in monsters:
            monster.rect.y += camera_move
        y_min = bg_y
        for platform in platforms[:]:
            if platform.rect.top > bg_y:
                platforms.remove(platform)
            if platform.rect.top < y_min:
                y_min = platform.rect.top
        for spring in springs[:]:
            if spring.rect.top > bg_y:
                springs.remove(spring)
        for monster in monsters[:]:
            if monster.rect.top > bg_y:
                monsters.remove(monster)
        if len(platforms) < platform_count:
            x = random.randint(0, bg_x - platform_w)  # 隨機生成平台的 x 座標
            y = y_min - 60  # 計算平台的 y 座標，讓平台間隔一定距離

            if score > 100 and random.random() < special_platform_chance:
                platform = Platform(
                    x, y, platform_w, platform_h, (255, 0, 0), True, sprites
                )
            else:
                is_moving = score > 50 and random.random() < 0.25
                move_speed = random.choice((-3, 3)) if is_moving else 0
                platform = Platform(
                    x,
                    y,
                    platform_w,
                    platform_h,
                    (100, 100, 100),
                    False,
                    sprites,
                    is_moving,
                    move_speed,
                )  # 建立平台物件，設定位置、大小與顏色

            platforms.append(platform)  # 將平台物件加入平台列表
            if random.random() < spring_chance:  # 根據彈簧出現的機率決定是否生成彈簧
                spring_w = 35
                spring_h = 20
                spring_x = (
                    platform.rect.x + (platform_w - spring_w) // 2
                )  # 計算彈簧的 x 座標，讓彈簧置中於平台
                spring_y = platform.rect.y - spring_h  # 計算彈簧的 y
                spring = Spring(
                    spring_x,
                    spring_y,
                    spring_w,
                    spring_h,
                    (255, 215, 0),
                    sprites,
                    platform,
                )
                # 建立彈簧物件，設定位置、大小與顏色
                springs.append(spring)  # 將彈簧物件加入彈簧列表


def reset_game():
    global score, game_over, platforms, initial_player_y, highest_score, springs, monsters
    player.rect.x = (bg_x - player_w) // 2
    player.rect.y = bg_y - player_h - 50
    player.velocity_y = 0
    platforms.clear()
    springs.clear()
    monsters.clear()
    platform_x = (bg_x - platform_w) // 2
    platform_y = bg_y - platform_h - 10
    platform = Platform(
        platform_x, platform_y, platform_w, platform_h, (100, 100, 100), False, sprites
    )  # 建立平台物件，設定位置、大小與顏色
    platforms.append(platform)  # 將平台物件加入平台列表
    for i in range(platform_count - 1):
        x = random.randint(0, bg_x - platform_w)  # 隨機生成平台的 x 座標
        y = (bg_y - 100) - (i * 60)
        platform = Platform(
            x, y, platform_w, platform_h, (100, 100, 100), False, sprites
        )  # 建立平台物件，設定位置、大小與顏色
        platforms.append(platform)  # 將平台物件加入平台列表
    if len(platforms) > 3:
        monster_platform = platforms[3]
        monster = Monster(
            monster_platform.rect.centerx - 21,
            monster_platform.rect.top - 38,
            platform=monster_platform,
        )
        monsters.append(monster)
    if random.random() < spring_chance:  # 根據彈簧出現的機率決定是否生成彈簧
        spring_w = 35
        spring_h = 20
        spring_x = (
            platform.rect.x + (platform_w - spring_w) // 2
        )  # 計算彈簧的 x 座標，讓彈簧置中於平台
        spring_y = platform.rect.y - spring_h  # 計算彈簧的 y 座標，讓彈簧置於平台上方
        spring = Spring(
            spring_x,
            spring_y,
            spring_w,
            spring_h,
            (255, 215, 0),
            sprites,
            platform,
        )  # 建立彈簧物件，設定位置、大小與顏色
        springs.append(spring)  # 將彈簧物件加入彈簧列表
    score = 0
    game_over = False
    initial_player_y = player.rect.y


###################### 主程式 ######################
# 撰寫遊戲主要執行內容
# 例如：遊戲迴圈、事件偵測、畫面更新等
while True:
    FPS.tick(60)  # 設定遊戲更新速度為每秒 60 次
    screen.fill((225, 225, 255))  # 將遊戲視窗填滿黑色背景
    if not game_over:
        update_camera()  # 更新攝影機位置，讓主角保持在畫面中間
        keys = pygame.key.get_pressed()  # 取得目前按下的按鍵狀態
        if keys[pygame.K_LEFT]:  # 如果按下左方向鍵
            player.move(-1, bg_x)  # 主角向左移動
        if keys[pygame.K_RIGHT]:  # 如果按下右方向鍵
            player.move(1, bg_x)  # 主角向右移動

        for platform in platforms:
            platform.update()
        for spring in springs:
            spring.follow_platform()
        for monster in monsters:
            monster.update()
            if player.rect.colliderect(monster.rect):
                if player.velocity_y > 0 and player.rect.bottom - monster.rect.top < 24:
                    monster.alive = False
                    monsters.remove(monster)
                    player.velocity_y = player.jump_power
                    score += 50
                    if jump_sound:
                        jump_sound.play()
                else:
                    game_over = True
                    if score > highest_score:
                        highest_score = score
        player.apply_gravity()  # 應用重力影響主角
        if not player.check_spring_collision(springs):  # 檢查主角是否與彈簧碰撞
            player.check_platform_collision(platforms)  # 檢查主角是否與平台碰
        if player.rect.top > bg_y:  # 如果主角超出下邊界
            game_over = True  # 設定遊戲結束
            if score > highest_score:
                highest_score = score  # 更新最高分數
    for event in pygame.event.get():  # 取得所有事件
        if event.type == pygame.QUIT:  # 如果事件類型是退出遊戲
            sys.exit()  # 結束程式
        elif (
            event.type == pygame.KEYDOWN and game_over
        ):  # 如果事件類型是按鍵按下且遊戲結束
            reset_game()  # 重置遊戲

    for platform in platforms:
        platform.draw(screen)  # 在遊戲視窗上繪製平台
    for spring in springs:
        spring.draw(screen)  # 在遊戲視窗上繪製彈簧
    for monster in monsters:
        monster.draw(screen)
    player.draw(screen)  # 在遊戲視窗上繪製主角
    score_text = font.render(f"分數: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))  # 在遊戲視窗上顯示分數
    if game_over:
        game_over_text = font.render("遊戲結束，按任意鍵重新開始", True, (0, 0, 0))
        highest_score_text = font.render(f"最高分數: {highest_score}", True, (0, 0, 0))
        text_rect = game_over_text.get_rect(center=(bg_x / 2, bg_y / 2))
        score_rect = highest_score_text.get_rect(center=(bg_x / 2, bg_y / 2 + 40))
        screen.blit(game_over_text, text_rect)  # 在遊戲視窗上顯示遊戲結束訊息
        screen.blit(highest_score_text, score_rect)  # 顯示最高分數
    pygame.display.update()  # 更新遊戲視窗顯示內容
