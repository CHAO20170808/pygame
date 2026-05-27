import pygame
import random
import sys

# --- 初始化 ---
pygame.init()

# 設定顏色 (稍微調整了配色，讓視覺更舒適)
BLACK      = (20, 20, 20)
WHITE      = (255, 255, 255)
RED        = (231, 76, 60)
GREEN      = (46, 204, 113)
SNAKE_HEAD = (39, 174, 96)
FOOD_COLOR = (241, 196, 15)
TEXT_COLOR = (236, 240, 241)

# 配置
WIDTH, HEIGHT = 800, 600
CELL_SIZE = 20
FPS = 10  # 調整為合理的 10 FPS

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Python 貪食蛇 - 優化版")
clock = pygame.time.Clock()
# 使用系統預設字體以確保相容性
font = pygame.font.SysFont("microsoftjhenghei", 24)
font_big = pygame.font.SysFont("microsoftjhenghei", 48)

class Snake:
    def __init__(self):
        self.reset()
    
    def reset(self):
        # 初始位置對齊格子
        self.body = [(WIDTH // 2, HEIGHT // 2), 
                     (WIDTH // 2, HEIGHT // 2 + CELL_SIZE), 
                     (WIDTH // 2, HEIGHT // 2 + 2 * CELL_SIZE)]
        self.direction = (0, -CELL_SIZE)  # 向上
        self.new_direction = self.direction # 緩衝，防止快速按鍵導致自殺
    
    def get_head(self):
        return self.body[0]
    
    def move(self, grow=False):
        self.direction = self.new_direction
        head_x, head_y = self.get_head()
        new_head = (head_x + self.direction[0], head_y + self.direction[1])
        
        self.body.insert(0, new_head)
        if not grow:
            self.body.pop()
    
    def check_collision(self):
        head = self.get_head()
        # 邊界碰撞
        if head[0] < 0 or head[0] >= WIDTH or head[1] < 0 or head[1] >= HEIGHT:
            return True
        # 身體碰撞 (排除頭部)
        if head in self.body[1:]:
            return True
        return False
    
    def draw(self):
        for i, (x, y) in enumerate(self.body):
            color = SNAKE_HEAD if i == 0 else GREEN
            # 畫出蛇身，留 1 像素邊界看起來有節點感
            rect = pygame.Rect(x + 1, y + 1, CELL_SIZE - 2, CELL_SIZE - 2)
            pygame.draw.rect(screen, color, rect, border_radius=4)

class Food:
    def __init__(self, snake_body):
        self.pos = self.get_random_position(snake_body)
    
    def get_random_position(self, snake_body):
        while True:
            x = random.randrange(0, WIDTH, CELL_SIZE)
            y = random.randrange(0, HEIGHT, CELL_SIZE)
            if (x, y) not in snake_body:
                return (x, y)
    
    def draw(self):
        x, y = self.pos
        rect = pygame.Rect(x + 2, y + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(screen, FOOD_COLOR, rect, border_radius=CELL_SIZE)

def draw_text(text, font, color, center_pos):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=center_pos)
    screen.blit(surf, rect)

def main():
    snake = Snake()
    food = Food(snake.body)
    score = 0
    game_over = False
    
    while True:
        # 1. 事件處理
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key == pygame.K_r:
                        snake.reset()
                        food = Food(snake.body)
                        score = 0
                        game_over = False
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                else:
                    # 控制方向：增加 new_direction 緩衝，避免 180 度直接回頭自殺
                    if (event.key == pygame.K_UP or event.key == pygame.K_w) and snake.direction != (0, CELL_SIZE):
                        snake.new_direction = (0, -CELL_SIZE)
                    elif (event.key == pygame.K_DOWN or event.key == pygame.K_s) and snake.direction != (0, -CELL_SIZE):
                        snake.new_direction = (0, CELL_SIZE)
                    elif (event.key == pygame.K_LEFT or event.key == pygame.K_a) and snake.direction != (CELL_SIZE, 0):
                        snake.new_direction = (-CELL_SIZE, 0)
                    elif (event.key == pygame.K_RIGHT or event.key == pygame.K_d) and snake.direction != (-CELL_SIZE, 0):
                        snake.new_direction = (CELL_SIZE, 0)

        # 2. 邏輯更新
        if not game_over:
            # 檢查是否吃到食物
            is_grow = False
            if snake.get_head() == food.pos:
                score += 1
                food = Food(snake.body)
                is_grow = True
            
            snake.move(grow=is_grow)
            
            # 檢查死亡
            if snake.check_collision():
                game_over = True

        # 3. 畫面渲染
        screen.fill(BLACK)
        snake.draw()
        food.draw()
        
        # 分數顯示
        draw_text(f"Score: {score}", font, WHITE, (60, 30))
        
        if game_over:
            # 遮罩效果
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0,0))
            draw_text("GAME OVER", font_big, RED, (WIDTH//2, HEIGHT//2 - 40))
            draw_text(f"Final Score: {score}", font, WHITE, (WIDTH//2, HEIGHT//2 + 20))
            draw_text("Press 'R' to Restart or 'ESC' to Quit", font, GREEN, (WIDTH//2, HEIGHT//2 + 70))

        pygame.display.flip()
        clock.tick(FPS)

if __name__ == "__main__":
    main()