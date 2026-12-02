import pygame
import sys

pygame.init()

WIDTH, HEIGHT = 800, 600
FPS = 60

BG_COLOR = (18, 18, 24)
PADDLE_COLOR = (235, 235, 245)
BALL_COLOR = (255, 195, 113)
TEXT_COLOR = (210, 210, 220)
ROW_COLORS = [
    (239, 83, 80),
    (255, 167, 38),
    (255, 238, 88),
    (102, 187, 106),
    (66, 165, 245),
]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Block Breaker")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 24)
big_font = pygame.font.SysFont("consolas", 48, bold=True)


def create_bricks(rows=5, cols=10):
    bricks = []
    padding = 8
    margin_top = 70
    margin_side = 35
    brick_w = (WIDTH - 2 * margin_side - (cols - 1) * padding) // cols
    brick_h = 26

    for r in range(rows):
        color = ROW_COLORS[r % len(ROW_COLORS)]
        for c in range(cols):
            x = margin_side + c * (brick_w + padding)
            y = margin_top + r * (brick_h + padding)
            rect = pygame.Rect(x, y, brick_w, brick_h)
            bricks.append((rect, color))
    return bricks


def reset_game():
    paddle = pygame.Rect(WIDTH // 2 - 60, HEIGHT - 40, 120, 14)
    ball = pygame.Rect(WIDTH // 2 - 9, HEIGHT // 2, 18, 18)
    ball_vel = [5, -5]
    bricks = create_bricks()
    return paddle, ball, ball_vel, bricks, 0, "PLAYING"


def main():
    paddle, ball, ball_vel, bricks, score, state = reset_game()
    paddle_speed = 8

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and state != "PLAYING":
                if event.key == pygame.K_r:
                    paddle, ball, ball_vel, bricks, score, state = reset_game()

        if state == "PLAYING":
            keys = pygame.key.get_pressed()
            if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and paddle.left > 0:
                paddle.x -= paddle_speed
            if (keys[pygame.K_RIGHT] or keys[pygame.K_d]) and paddle.right < WIDTH:
                paddle.x += paddle_speed

            ball.x += ball_vel[0]
            ball.y += ball_vel[1]

            if ball.left <= 0 or ball.right >= WIDTH:
                ball_vel[0] = -ball_vel[0]
            if ball.top <= 0:
                ball_vel[1] = -ball_vel[1]

            if ball.bottom >= HEIGHT:
                state = "GAME_OVER"

            if ball.colliderect(paddle) and ball_vel[1] > 0:
                offset = (ball.centerx - paddle.centerx) / (paddle.width / 2)
                ball_vel[0] = int(offset * 7) or (1 if offset >= 0 else -1)
                ball_vel[1] = -abs(ball_vel[1])

            for brick in bricks[:]:
                rect, color = brick
                if ball.colliderect(rect):
                    bricks.remove(brick)
                    score += 10
                    overlap_left = ball.right - rect.left
                    overlap_right = rect.right - ball.left
                    overlap_top = ball.bottom - rect.top
                    overlap_bottom = rect.bottom - ball.top
                    min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

                    if min_overlap in (overlap_left, overlap_right):
                        ball_vel[0] = -ball_vel[0]
                    else:
                        ball_vel[1] = -ball_vel[1]
                    break

            if not bricks:
                state = "VICTORY"

        screen.fill(BG_COLOR)

        for rect, color in bricks:
            pygame.draw.rect(screen, color, rect, border_radius=4)

        pygame.draw.rect(screen, PADDLE_COLOR, paddle, border_radius=6)
        pygame.draw.ellipse(screen, BALL_COLOR, ball)

        score_surf = font.render(f"SCORE: {score}", True, TEXT_COLOR)
        screen.blit(score_surf, (20, 20))

        if state in ("GAME_OVER", "VICTORY"):
            title = "YOU WIN!" if state == "VICTORY" else "GAME OVER"
            title_surf = big_font.render(title, True, BALL_COLOR)
            sub_surf = font.render("Press R to Play Again", True, TEXT_COLOR)
            screen.blit(title_surf, title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
            screen.blit(sub_surf, sub_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()