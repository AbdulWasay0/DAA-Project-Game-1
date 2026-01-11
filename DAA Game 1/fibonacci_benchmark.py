import pygame
import time
import sys

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1400, 800
GAME_WIDTH = 700
PANEL_WIDTH = WIDTH - GAME_WIDTH
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 50, 50)
GREEN = (50, 200, 80)
DARK_RED = (180, 30, 30)
DARK_GREEN = (30, 150, 60)
GRAY = (200, 200, 200)
LIGHT_GRAY = (240, 240, 240)
DARK_GRAY = (100, 100, 100)
YELLOW = (255, 220, 0)

# Fibonacci Algorithms
def fib_naive(n):
    """Naive recursive implementation - O(2^n)"""
    if n <= 1:
        return 1
    return fib_naive(n-1) + fib_naive(n-2)

def fib_fast_doubling(n):
    """Fast doubling method - O(log n)"""
    def fib_pair(k):
        if k == 0:
            return (1, 1)
        a, b = fib_pair(k // 2)
        c = a * (2 * b - a)
        d = a * a + b * b
        if k % 2 == 0:
            return (c, d)
        else:
            return (d, c + d)
    fn, _ = fib_pair(n)
    return fn

class Ball:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.radius = 20
        self.gravity = 0.5
        self.bounce_damping = 0.85
        self.ground = HEIGHT - 100
        
    def update(self):
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        
        # Wall collision
        if self.x - self.radius < 0 or self.x + self.radius > GAME_WIDTH:
            self.vx *= -0.9
            self.x = max(self.radius, min(GAME_WIDTH - self.radius, self.x))
        
        # Ground collision
        if self.y + self.radius > self.ground:
            self.y = self.ground - self.radius
            self.vy *= -self.bounce_damping
            return True  # Bounce occurred
        
        return False
    
    def boost(self):
        self.vy = -15

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Fibonacci Bounce Challenge")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)
        self.font_tiny = pygame.font.Font(None, 18)
        self.reset()
        
    def reset(self):
        self.ball = Ball(GAME_WIDTH // 2, 100)
        self.n = 0
        self.fib_value = 1
        self.use_naive = True
        self.calculation_time = 0
        self.history = []
        self.max_history = 15
        self.paused = False
        self.warning_shown = False
        
    def calculate_fibonacci(self):
        start = time.time()
        
        if self.use_naive:
            # Safety limit for naive recursion
            if self.n > 35:
                self.paused = True
                self.warning_shown = True
                return
            result = fib_naive(self.n)
        else:
            result = fib_fast_doubling(self.n)
        
        elapsed = time.time() - start
        self.fib_value = result
        self.calculation_time = elapsed
        
        # Store history
        self.history.append({
            'n': self.n,
            'time': elapsed,
            'naive': self.use_naive
        })
        if len(self.history) > self.max_history:
            self.history.pop(0)
    
    def draw_game_area(self):
        # Background
        pygame.draw.rect(self.screen, LIGHT_GRAY, (0, 0, GAME_WIDTH, HEIGHT))
        
        # Ground
        pygame.draw.rect(self.screen, DARK_GRAY, (0, self.ball.ground, GAME_WIDTH, HEIGHT - self.ball.ground))
        
        # Ball
        color = RED if self.use_naive else GREEN
        
        # Size based on Fibonacci (capped)
        size = min(50, 20 + int(self.n * 1.5))
        
        # Glow effect if calculation is slow
        if self.calculation_time > 0.1:
            pygame.draw.circle(self.screen, YELLOW, (int(self.ball.x), int(self.ball.y)), size + 10, 3)
        
        pygame.draw.circle(self.screen, color, (int(self.ball.x), int(self.ball.y)), size)
        pygame.draw.circle(self.screen, BLACK, (int(self.ball.x), int(self.ball.y)), size, 2)
        
        # Mode indicator
        mode_text = "NAIVE RECURSION" if self.use_naive else "FAST DOUBLING"
        mode_color = DARK_RED if self.use_naive else DARK_GREEN
        text = self.font_medium.render(mode_text, True, mode_color)
        self.screen.blit(text, (20, 20))
        
        # Controls
        controls = [
            "SPACEBAR: Toggle Algorithm",
            "UP ARROW: Boost Ball",
            "R: Reset"
        ]
        y = 60
        for ctrl in controls:
            text = self.font_tiny.render(ctrl, True, DARK_GRAY)
            self.screen.blit(text, (20, y))
            y += 25
    
    def draw_panel(self):
        # Panel background
        pygame.draw.rect(self.screen, WHITE, (GAME_WIDTH, 0, PANEL_WIDTH, HEIGHT))
        pygame.draw.line(self.screen, GRAY, (GAME_WIDTH, 0), (GAME_WIDTH, HEIGHT), 3)
        
        x_offset = GAME_WIDTH + 20
        y = 20
        
        # Title
        title = self.font_large.render("Performance Monitor", True, BLACK)
        self.screen.blit(title, (x_offset, y))
        y += 50
        
        # Current values
        n_text = self.font_medium.render(f"Bounce #{self.n}", True, BLACK)
        self.screen.blit(n_text, (x_offset, y))
        y += 35
        
        # Fibonacci value (truncated if too long)
        fib_str = str(self.fib_value)
        if len(fib_str) > 30:
            fib_str = fib_str[:30] + "..."
        fib_text = self.font_small.render(f"F({self.n}) = {fib_str}", True, BLACK)
        self.screen.blit(fib_text, (x_offset, y))
        y += 35
        
        # Calculation time with color coding
        time_color = RED if self.calculation_time > 0.1 else GREEN if self.calculation_time < 0.001 else BLACK
        time_text = self.font_medium.render(f"Time: {self.calculation_time:.6f}s", True, time_color)
        self.screen.blit(time_text, (x_offset, y))
        y += 50
        
        # Algorithm pseudocode
        pygame.draw.line(self.screen, GRAY, (x_offset, y), (x_offset + PANEL_WIDTH - 40, y), 2)
        y += 15
        
        algo_title = self.font_medium.render("Current Algorithm:", True, BLACK)
        self.screen.blit(algo_title, (x_offset, y))
        y += 35
        
        if self.use_naive:
            code = [
                "def fib_naive(n):",
                "  if n <= 1: return 1",
                "  return fib_naive(n-1) +",
                "         fib_naive(n-2)",
                "",
                "Complexity: O(2^n)"
            ]
            color = DARK_RED
        else:
            code = [
                "def fib_fast_doubling(n):",
                "  # Matrix exponentiation",
                "  # using doubling method",
                "  ...",
                "",
                "Complexity: O(log n)"
            ]
            color = DARK_GREEN
        
        for line in code:
            text = self.font_tiny.render(line, True, color)
            self.screen.blit(text, (x_offset + 10, y))
            y += 22
        
        y += 20
        
        # Performance graph
        if len(self.history) > 1:
            pygame.draw.line(self.screen, GRAY, (x_offset, y), (x_offset + PANEL_WIDTH - 40, y), 2)
            y += 15
            
            graph_title = self.font_medium.render("Calculation Time History", True, BLACK)
            self.screen.blit(graph_title, (x_offset, y))
            y += 35
            
            graph_height = 150
            graph_width = PANEL_WIDTH - 60
            graph_x = x_offset + 10
            graph_y = y
            
            # Graph background
            pygame.draw.rect(self.screen, LIGHT_GRAY, (graph_x, graph_y, graph_width, graph_height))
            
            # Find max time for scaling
            max_time = max(h['time'] for h in self.history)
            if max_time > 0:
                # Draw points
                for i, h in enumerate(self.history):
                    px = graph_x + (i / (len(self.history) - 1)) * graph_width
                    py = graph_y + graph_height - (h['time'] / max_time) * (graph_height - 10)
                    col = RED if h['naive'] else GREEN
                    pygame.draw.circle(self.screen, col, (int(px), int(py)), 4)
                    
                    # Connect with lines
                    if i > 0:
                        prev_h = self.history[i-1]
                        prev_px = graph_x + ((i-1) / (len(self.history) - 1)) * graph_width
                        prev_py = graph_y + graph_height - (prev_h['time'] / max_time) * (graph_height - 10)
                        pygame.draw.line(self.screen, col, (int(prev_px), int(prev_py)), (int(px), int(py)), 2)
            
            # Max time label
            max_label = self.font_tiny.render(f"{max_time:.4f}s", True, DARK_GRAY)
            self.screen.blit(max_label, (graph_x + graph_width + 5, graph_y))
            
            y += graph_height + 20
        
        # Educational note
        y = HEIGHT - 150
        pygame.draw.line(self.screen, GRAY, (x_offset, y), (x_offset + PANEL_WIDTH - 40, y), 2)
        y += 15
        
        note_title = self.font_medium.render("Why This Matters:", True, BLACK)
        self.screen.blit(note_title, (x_offset, y))
        y += 30
        
        notes = [
            "Naive recursion recalculates",
            "the same values repeatedly.",
            "At n=30, it makes 2 billion",
            "function calls!",
            "",
            "Fast doubling uses math to",
            "skip redundant work."
        ]
        
        for note in notes:
            text = self.font_tiny.render(note, True, DARK_GRAY)
            self.screen.blit(text, (x_offset, y))
            y += 20
    
    def draw_warning(self):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        warning_lines = [
            "PERFORMANCE LIMIT REACHED",
            "",
            "Naive recursion is too slow beyond n=35",
            "Each bounce doubles the calculation time!",
            "",
            "Press SPACEBAR to switch to Fast Doubling",
            "Press R to reset"
        ]
        
        y = HEIGHT // 2 - 100
        for line in warning_lines:
            if line == warning_lines[0]:
                text = self.font_large.render(line, True, RED)
            else:
                text = self.font_medium.render(line, True, WHITE)
            rect = text.get_rect(center=(WIDTH // 2, y))
            self.screen.blit(text, rect)
            y += 40
    
    def run(self):
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.use_naive = not self.use_naive
                        self.paused = False
                        self.warning_shown = False
                    elif event.key == pygame.K_UP:
                        self.ball.boost()
                    elif event.key == pygame.K_r:
                        self.reset()
            
            if not self.paused:
                # Update ball
                bounced = self.ball.update()
                
                # Calculate Fibonacci on bounce
                if bounced and self.ball.vy < 0:  # Ensure it's bouncing up
                    self.n += 1
                    self.calculate_fibonacci()
            
            # Draw everything
            self.screen.fill(WHITE)
            self.draw_game_area()
            self.draw_panel()
            
            if self.warning_shown:
                self.draw_warning()
            
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()