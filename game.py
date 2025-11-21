import pygame
import sys
import random
from pygame.locals import Rect
from random import randint

# --- 화면 크기 조정 ---
X = 1400  # 더 넓게
Y = 800

pygame.init()

SURFACE = pygame.display.set_mode((X, Y))
FPSCLOCK = pygame.time.Clock()

SMALLFONT = pygame.font.Font('NanumSquareRoundB.ttf', 30)
BIGFONT = pygame.font.Font('NanumSquareRoundB.ttf', 100)
pygame.display.set_caption("파이게임 해보기")

# 아이템 이미지 로드 (같은 디렉토리에 apple.jpg, bomb.jpg가 있어야 합니다)
try:
    apple_img = pygame.image.load('apple.jpg').convert_alpha()
    apple_img = pygame.transform.scale(apple_img, (40, 40))
except Exception:
    # 이미지가 없을 경우 간단한 대체 그래픽
    apple_img = pygame.Surface((40, 40), pygame.SRCALPHA)
    pygame.draw.circle(apple_img, (255, 0, 0), (20, 20), 20)

try:
    bomb_img = pygame.image.load('bomb.jpg').convert_alpha()
    bomb_img = pygame.transform.scale(bomb_img, (40, 40))
except Exception:
    bomb_img = pygame.Surface((40, 40))
    bomb_img.fill((0, 0, 0))


def getEvent():
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            return "keydown"
        elif event.type == pygame.KEYUP:
            return "keyup"
    return None


def draw_button(text, rect, base_color, hover_color):
    """버튼 그리기 함수"""
    mouse_pos = pygame.mouse.get_pos()
    clicked = pygame.mouse.get_pressed()[0]
    is_hover = rect.collidepoint(mouse_pos)
    color = hover_color if is_hover else base_color

    pygame.draw.rect(SURFACE, color, rect, border_radius=15)
    label = SMALLFONT.render(text, True, (255, 255, 255))
    label_rect = label.get_rect(center=rect.center)
    SURFACE.blit(label, label_rect)

    return is_hover and clicked


def game_loop(mode="normal"):
    """실제 게임 루프"""
    player = Rect(0, 0, 60, 60)
    playerColor = (255, 0, 255)

    plane = Rect(0, Y - 30, X, 30)
    planeColor = (0, 255, 0)

    if mode == "unimaginably_hard":
        player.centerx = random.randint(player.width // 2, X - player.width // 2)
    else:
        player.centerx = X / 2
    player.bottom = Y - 30

    point = 0

    # 난이도별 설정
    if mode == "easy":
        speed = 1
        obstacle_width = 10
        speed_gain = 0.5
        width_gain = 5
        max_width = 100
        num_blocks = 1
    elif mode == "hard":
        speed = 13
        obstacle_width = 80
        speed_gain = 3
        width_gain = 40
        max_width = 400
        num_blocks = 3
    elif mode == "very_hard":
        speed = 15
        obstacle_width = 100
        speed_gain = 5
        width_gain = 45
        max_width = 500
        num_blocks = 5
    elif mode == "most_hardest":
        # 가장 어려운 난이도 설정
        speed = 20
        obstacle_width = 125
        speed_gain = 7.5
        width_gain = 60
        max_width = 550
        num_blocks = 10
    elif mode == "unimaginably_hard":
        # 상상할 수 없이 어려운 난이도 설정
        speed = 30
        obstacle_width = 150
        speed_gain = 10
        width_gain = 75
        max_width = 600
        num_blocks = 15
    elif mode == "most_easiest":
        # 가장 쉬운 난이도 설정
        speed = 0.25
        obstacle_width = 0.5
        speed_gain = 0.125
        width_gain = 2.5
        max_width = 75
        num_blocks = 1
    else:  # normal
        speed = 5
        obstacle_width = 30
        speed_gain = 1.5
        width_gain = 10
        max_width = 220
        num_blocks = 2

    # 여러 장애물 생성
    obstacles = []
    for _ in range(num_blocks):
        rect = Rect(randint(0, X), randint(-Y, 0), obstacle_width, 500)
        obstacles.append(rect)

    # 마지막으로 블록 수를 늘렸던 점수 기록 (하드 이상 모드에서 100점마다 한 번씩 증가)
    last_block_increase = 0

    obstacleColor = (255, 0, 0)

    # 하드 이상에서 적용되는 시작 카운트다운
    start_count = None
    if mode == "hard":
        start_count = 1
    elif mode == "very_hard":
        start_count = 2
    elif mode == "most_hardest":
        start_count = 3
    elif mode == "unimaginably_hard":
        start_count = 5

    if start_count is not None:
        end_time = pygame.time.get_ticks() + start_count * 1000
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return ("exit_to_menu", mode)

            remaining = max(0, end_time - pygame.time.get_ticks())
            remain_s = (remaining + 999) // 1000

            SURFACE.fill((255, 255, 255))
            pygame.draw.rect(SURFACE, planeColor, plane)
            pygame.draw.rect(SURFACE, playerColor, player)
            for obstacle in obstacles:
                pygame.draw.rect(SURFACE, obstacleColor, obstacle)

            # 큰 숫자와 안내 텍스트 표시
            count_text = BIGFONT.render(str(remain_s), True, (200, 0, 0))
            SURFACE.blit(count_text, count_text.get_rect(center=(X / 2, Y / 2)))
            info_text = SMALLFONT.render("시작까지", True, (0, 0, 0))
            SURFACE.blit(info_text, (X / 2 - info_text.get_width() / 2, Y / 2 + 120))

            pygame.display.update()
            if remaining <= 0:
                break
            FPSCLOCK.tick(60)

    # 아이템 관련 초기화
    items = []  # 각 아이템은 {'rect': Rect, 'type': 'apple'|'bomb', 'y': float}
    item_size = 40
    next_item_time = pygame.time.get_ticks() + randint(0, 500)
    immune = False
    immune_end = 0

    while True:
        getEvent()
        keys = pygame.key.get_pressed()

        # ESC 누르면 난이도 선택 화면으로 돌아감
        if keys[pygame.K_ESCAPE]:
            return ("exit_to_menu", mode)

        if keys[pygame.K_LEFT] and player.left > 0:
            player.move_ip(-10, 0)
        if keys[pygame.K_RIGHT] and player.right < X:
            player.move_ip(10, 0)

        # 장애물 이동
        for obstacle in obstacles:
            obstacle.move_ip(0, speed)
            if obstacle.top > Y:
                point += 1
                obstacle.centerx = randint(0, X)
                obstacle.bottom = 0

                # 증가 간격: 'most_hardest'는 5점마다, 그 외는 2점마다
                increase_interval = 30 if mode == "most_hardest" or mode == "unimaginably_hard" else 10

                if point % increase_interval == 0:
                    speed += speed_gain
                    obstacle_width = min(max_width, obstacle_width + width_gain)
                    for o in obstacles:
                        o.width = int(obstacle_width)

                # 하드 이상 모드에서는 점수가 100점 증가할 때마다 장애물 수를 +1
                if mode in ("hard", "very_hard", "most_hardest"):
                    if point - last_block_increase >= 100 and point > 0:
                        # 새 장애물은 화면 상단 쪽에 생성
                        new_rect = Rect(randint(0, max(0, X - int(obstacle_width))), randint(-Y, 0), int(obstacle_width), 500)
                        obstacles.append(new_rect)
                        last_block_increase = point

            # 충돌 체크 (면역 상태면 무시)
            if player.colliderect(obstacle) and not immune:
                return point, mode

        # 아이템 스폰
        current_time = pygame.time.get_ticks()
        if current_time >= next_item_time:
            typ = 'apple' if random.random() < 0.6 else 'bomb'
            rect = Rect(randint(0, X - item_size), -item_size, item_size, item_size)
            items.append({'rect': rect, 'type': typ, 'y': float(-item_size)})
            next_item_time = current_time + randint(0, 500)

        # 아이템 이동 및 충돌 처리
        # 아이템 낙하 속도는 장애물 속도의 1/1.5
        fall_speed = speed / 1.5
        for item in items[:]:
            # 소수점 이동을 위해 별도 y 좌표 사용
            item['y'] += fall_speed
            item['rect'].top = int(item['y'])

            if item['rect'].top > Y:
                items.remove(item)
                continue

            if player.colliderect(item['rect']):
                if item['type'] == 'apple':
                    # 3초 면역
                    immune = True
                    immune_end = current_time + 3000
                else:  # bomb
                    # 속도 증가: speed + speed * speed_gain, 최대 500
                    speed = min(500, speed + speed * speed_gain)
                items.remove(item)

        # 면역 상태 갱신
        if immune and current_time >= immune_end:
            immune = False

        text = SMALLFONT.render(f"점수: {point}   난이도: {mode.upper()}", True, (0, 0, 0))

        SURFACE.fill((255, 255, 255))
        pygame.draw.rect(SURFACE, planeColor, plane)
        pygame.draw.rect(SURFACE, playerColor, player)
        for obstacle in obstacles:
            pygame.draw.rect(SURFACE, obstacleColor, obstacle)

        # 아이템 그리기
        for item in items:
            if item['type'] == 'apple':
                SURFACE.blit(apple_img, item['rect'])
            else:
                SURFACE.blit(bomb_img, item['rect'])

        # 면역 상태 표시
        if immune:
            remain_ms = max(0, immune_end - current_time)
            remain_s = (remain_ms + 999) // 1000
            immune_text = SMALLFONT.render(f"면역: {remain_s}s", True, (0, 100, 255))
            SURFACE.blit(immune_text, (50, 90))

        SURFACE.blit(text, (50, 50))

        pygame.display.update()
        FPSCLOCK.tick(60)


def game_over_screen(point, mode):
    """게임 오버 화면 + 다시 시작 버튼"""
    while True:
        SURFACE.fill((255, 255, 255))
        gameOver = BIGFONT.render(f"Game Over: {point}", True, (0, 0, 0))
        titlePos = gameOver.get_rect(center=(X / 2, Y / 2 - 100))
        SURFACE.blit(gameOver, titlePos)

        diffText = SMALLFONT.render(f"난이도: {mode.upper()}", True, (100, 100, 100))
        SURFACE.blit(diffText, (X / 2 - diffText.get_width() / 2, Y / 2 - 20))

        restart_btn = pygame.Rect(X / 2 - 220, Y / 2 + 50, 200, 80)
        if draw_button("다시 시작", restart_btn, (0, 150, 255), (0, 200, 255)):
            return "restart"

        diff_btn = pygame.Rect(X / 2 + 20, Y / 2 + 50, 200, 80)
        if draw_button("난이도 변경", diff_btn, (150, 150, 150), (180, 180, 180)):
            return "change"

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


def difficulty_screen():
    """난이도 선택 화면"""
    while True:
        SURFACE.fill((255, 255, 255))
        title = BIGFONT.render("난이도 선택", True, (0, 0, 0))
        SURFACE.blit(title, title.get_rect(center=(X / 2, Y / 2 - 150)))

        easy_btn = pygame.Rect(X / 2 - 500, Y / 2, 200, 80)
        normal_btn = pygame.Rect(X / 2 - 250, Y / 2, 200, 80)
        hard_btn = pygame.Rect(X / 2, Y / 2, 200, 80)

        very_hard_btn = pygame.Rect(X / 2 + 250, Y / 2, 250, 80)
        unimaginably_hard_btn = pygame.Rect(X / 2 + 250, Y / 2 + 120, 250, 80)

        if draw_button("쉬움", easy_btn, (0, 200, 150), (0, 255, 200)):
            return "easy"
        if draw_button("보통", normal_btn, (0, 150, 0), (0, 200, 0)):
            return "normal"
        if draw_button("어려움", hard_btn, (200, 0, 0), (255, 50, 50)):
            return "hard"
        if draw_button("매우 어려움", very_hard_btn, (100, 0, 150), (150, 0, 200)):
            return "very_hard"
        if draw_button("상상초월", unimaginably_hard_btn, (255, 0, 100), (255, 100, 150)):
            return "unimaginably_hard"

        # 가장 쉬운 난이도 버튼 (타이틀 아래쪽에 배치)
        most_easiest_btn = pygame.Rect(X / 2 - 125, Y / 2 - 120, 250, 80)
        if draw_button("가장 쉬운", most_easiest_btn, (0, 100, 100), (0, 150, 150)):
            return "most_easiest"

        # 가장 어려운 난이도 버튼(아래쪽에 배치)
        most_hardest_btn = pygame.Rect(X / 2 - 125, Y / 2 + 120, 250, 80)
        if draw_button("가장 어려운", most_hardest_btn, (50, 0, 50), (100, 0, 100)):
            return "most_hardest"

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


def main():
    mode = difficulty_screen()  # 처음 한 번만 선택
    while True:
        res = game_loop(mode)
        # 게임 루프에서 ESC로 돌아오면 난이도 선택 화면으로 이동
        if isinstance(res, tuple) and len(res) >= 1 and res[0] == "exit_to_menu":
            mode = difficulty_screen()
            continue

        score, mode = res
        result = game_over_screen(score, mode)
        if result == "change":
            mode = difficulty_screen()


if __name__ == "__main__":
    main()
