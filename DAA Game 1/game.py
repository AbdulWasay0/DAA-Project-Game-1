import pygame
import time
import sys
import random
import math

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1400, 800
GAME_WIDTH = 900
PANEL_WIDTH = WIDTH - GAME_WIDTH
GRID_SIZE = 60
GRID_COLS = GAME_WIDTH // GRID_SIZE
GRID_ROWS = HEIGHT // GRID_SIZE
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 50, 50)
GREEN = (50, 200, 80)
BLUE = (50, 120, 220)
PURPLE = (180, 50, 220)
ORANGE = (255, 150, 30)
CYAN = (50, 200, 220)
DARK_RED = (180, 30, 30)
DARK_GREEN = (30, 150, 60)
GRAY = (200, 200, 200)
LIGHT_GRAY = (245, 245, 245)
DARK_GRAY = (100, 100, 100)
YELLOW = (255, 220, 0)
GOLD = (255, 200, 0)
PINK = (255, 100, 180)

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

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 5)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed - 2
        self.color = color
        self.life = 40
        self.size = random.randint(3, 6)
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.15
        self.life -= 1
        return self.life > 0

class Collectible:
    def __init__(self, grid_x, grid_y, fib_value, type_name):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.x = grid_x * GRID_SIZE + GRID_SIZE // 2
        self.y = grid_y * GRID_SIZE + GRID_SIZE // 2
        self.fib_value = fib_value
        self.type = type_name
        self.collected = False
        self.pulse = 0
        self.locked = True  # Starts locked
        
    def draw(self, screen, font_small, font_tiny):
        if self.collected:
            return
            
        self.pulse += 0.12
        pulse_offset = int(math.sin(self.pulse) * 3)
        
        # Draw grid cell background
        cell_rect = pygame.Rect(self.grid_x * GRID_SIZE, self.grid_y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
        
        if self.type == "coin":
            color = GOLD if not self.locked else (180, 150, 50)
            pygame.draw.rect(screen, color, cell_rect, 3)
            
            # Draw coin
            radius = 18 + pulse_offset
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), radius)
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), radius, 3)
            
            # Draw value
            text = font_small.render(f"F({self.fib_value})", True, WHITE if not self.locked else DARK_GRAY)
            text_rect = text.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(text, text_rect)
            
            if self.locked:
                # Draw lock icon
                lock_text = font_tiny.render("🔒", True, DARK_GRAY)
                screen.blit(lock_text, (self.x - 8, self.y + 15))
                
        elif self.type == "bonus":
            color = PINK if not self.locked else (180, 100, 140)
            pygame.draw.rect(screen, color, cell_rect, 3)
            
            # Draw star shape
            points = []
            for i in range(5):
                angle = (i * 4 * math.pi / 5) - math.pi / 2
                outer_radius = 20 + pulse_offset
                x = self.x + math.cos(angle) * outer_radius
                y = self.y + math.sin(angle) * outer_radius
                points.append((x, y))
                
                angle = ((i * 4 + 2) * math.pi / 5) - math.pi / 2
                inner_radius = 10
                x = self.x + math.cos(angle) * inner_radius
                y = self.y + math.sin(angle) * inner_radius
                points.append((x, y))
            
            pygame.draw.polygon(screen, color, points)
            pygame.draw.polygon(screen, WHITE, points, 3)
            
            # Draw value
            text = font_small.render(f"F({self.fib_value})", True, WHITE if not self.locked else DARK_GRAY)
            text_rect = text.get_rect(center=(int(self.x), int(self.y)))
            screen.blit(text, text_rect)

class Player:
    def __init__(self, grid_x, grid_y):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.x = grid_x * GRID_SIZE + GRID_SIZE // 2
        self.y = grid_y * GRID_SIZE + GRID_SIZE // 2
        self.target_x = self.x
        self.target_y = self.y
        self.radius = 25
        self.move_speed = 0.2
        
    def move(self, dx, dy):
        """Move player in grid"""
        new_grid_x = self.grid_x + dx
        new_grid_y = self.grid_y + dy
        
        # Check bounds
        if 0 <= new_grid_x < GRID_COLS and 0 <= new_grid_y < GRID_ROWS:
            self.grid_x = new_grid_x
            self.grid_y = new_grid_y
            self.target_x = self.grid_x * GRID_SIZE + GRID_SIZE // 2
            self.target_y = self.grid_y * GRID_SIZE + GRID_SIZE // 2
            return True
        return False
    
    def update(self):
        """Smooth movement to target"""
        self.x += (self.target_x - self.x) * self.move_speed
        self.y += (self.target_y - self.y) * self.move_speed
    
    def draw(self, screen, color, use_naive):
        # Outer glow
        pygame.draw.circle(screen, (*color, 100), (int(self.x), int(self.y)), self.radius + 5)
        
        # Main body
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius, 3)
        
        # Algorithm indicator
        inner_color = DARK_RED if use_naive else DARK_GREEN
        pygame.draw.circle(screen, inner_color, (int(self.x), int(self.y)), self.radius - 10)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Fibonacci Grid Challenge")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)
        self.font_tiny = pygame.font.Font(None, 18)
        self.reset()
        
    def reset(self):
        self.player = Player(GRID_COLS // 2, GRID_ROWS - 2)
        self.n = 0
        self.fib_value = 1
        self.use_naive = True
        self.calculation_time = 0
        self.history = []
        self.max_history = 15
        self.paused = False
        self.warning_shown = False
        self.score = 0
        self.moves = 0
        self.level = 1
        self.particles = []
        self.collectibles = []
        self.can_move = True
        self.move_cooldown = 0
        self.generate_level()
        
    def generate_level(self):
        """Generate collectibles in grid"""
        self.collectibles = []
        
        # Clear player position
        player_positions = {(self.player.grid_x, self.player.grid_y)}
        
        # Generate coins (worth 100 points)
        num_coins = 8 + self.level * 2
        for i in range(num_coins):
            attempts = 0
            while attempts < 50:
                grid_x = random.randint(0, GRID_COLS - 1)
                grid_y = random.randint(0, GRID_ROWS - 1)
                
                if (grid_x, grid_y) not in player_positions:
                    fib_req = random.randint(max(3, self.n), self.n + 10 + self.level * 3)
                    self.collectibles.append(Collectible(grid_x, grid_y, fib_req, "coin"))
                    player_positions.add((grid_x, grid_y))
                    break
                attempts += 1
        
        # Generate bonus stars (worth 500 points)
        num_bonus = 2 + self.level // 2
        for i in range(num_bonus):
            attempts = 0
            while attempts < 50:
                grid_x = random.randint(0, GRID_COLS - 1)
                grid_y = random.randint(0, GRID_ROWS - 1)
                
                if (grid_x, grid_y) not in player_positions:
                    fib_req = random.randint(self.n + 5, self.n + 20 + self.level * 5)
                    self.collectibles.append(Collectible(grid_x, grid_y, fib_req, "bonus"))
                    player_positions.add((grid_x, grid_y))
                    break
                attempts += 1
    
    def calculate_fibonacci(self):
        """Calculate Fibonacci and update collectibles"""
        start = time.time()
        
        if self.use_naive:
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
        
        # Unlock collectibles
        for collectible in self.collectibles:
            if not collectible.collected and collectible.locked:
                if self.n >= collectible.fib_value:
                    collectible.locked = False
    
    def check_collection(self):
        """Check if player is on a collectible"""
        for collectible in self.collectibles:
            if not collectible.collected and not collectible.locked:
                if (self.player.grid_x == collectible.grid_x and 
                    self.player.grid_y == collectible.grid_y):
                    collectible.collected = True
                    
                    # Award points
                    if collectible.type == "coin":
                        points = 100
                        color = GOLD
                    else:
                        points = 500
                        color = PINK
                    
                    self.score += points * self.level
                    
                    # Create particles
                    for _ in range(30):
                        self.particles.append(Particle(collectible.x, collectible.y, color))
                    
                    # Check level complete
                    if all(c.collected for c in self.collectibles):
                        self.level += 1
                        self.score += 1000
                        self.generate_level()
    
    def draw_grid(self):
        """Draw the game grid"""
        # Draw grid cells
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x = col * GRID_SIZE
                y = row * GRID_SIZE
                
                # Checkerboard pattern
                if (row + col) % 2 == 0:
                    color = (250, 250, 250)
                else:
                    color = (240, 240, 245)
                
                pygame.draw.rect(self.screen, color, (x, y, GRID_SIZE, GRID_SIZE))
                
        # Draw grid lines
        for col in range(GRID_COLS + 1):
            x = col * GRID_SIZE
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, HEIGHT), 2)
        
        for row in range(GRID_ROWS + 1):
            y = row * GRID_SIZE
            pygame.draw.line(self.screen, GRAY, (0, y), (GAME_WIDTH, y), 2)
    
    def draw_game_area(self):
        # Background
        self.screen.fill(LIGHT_GRAY)
        self.draw_grid()
        
        # Draw collectibles
        for collectible in self.collectibles:
            collectible.draw(self.screen, self.font_small, self.font_tiny)
        
        # Draw particles
        self.particles = [p for p in self.particles if p.update()]
        for particle in self.particles:
            alpha = int((particle.life / 40) * 255)
            s = pygame.Surface((particle.size * 2, particle.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*particle.color, alpha), (particle.size, particle.size), particle.size)
            self.screen.blit(s, (int(particle.x) - particle.size, int(particle.y) - particle.size))
        
        # Draw player
        color = RED if self.use_naive else GREEN
        self.player.draw(self.screen, color, self.use_naive)
        
        # Top HUD
        hud_bg = pygame.Surface((GAME_WIDTH, 60), pygame.SRCALPHA)
        hud_bg.fill((0, 0, 0, 180))
        self.screen.blit(hud_bg, (0, 0))
        
        mode_text = "NAIVE O(2^n)" if self.use_naive else "FAST O(log n)"
        mode_color = (255, 100, 100) if self.use_naive else (100, 255, 150)
        text = self.font_medium.render(mode_text, True, mode_color)
        self.screen.blit(text, (15, 10))
        
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (15, 35))
        
        level_text = self.font_medium.render(f"Level: {self.level}", True, WHITE)
        self.screen.blit(level_text, (250, 35))
        
        moves_text = self.font_medium.render(f"Moves: {self.moves}", True, WHITE)
        self.screen.blit(moves_text, (400, 35))
        
        collected = sum(1 for c in self.collectibles if c.collected)
        total = len(self.collectibles)
        progress_text = self.font_medium.render(f"Items: {collected}/{total}", True, WHITE)
        self.screen.blit(progress_text, (580, 35))
        
        # Bottom controls
        control_bg = pygame.Surface((GAME_WIDTH, 40), pygame.SRCALPHA)
        control_bg.fill((0, 0, 0, 180))
        self.screen.blit(control_bg, (0, HEIGHT - 40))
        
        controls = "ARROWS: Move | SPACE: Toggle Algorithm | R: Reset"
        control_text = self.font_small.render(controls, True, WHITE)
        self.screen.blit(control_text, (15, HEIGHT - 30))
    
    def draw_panel(self):
        # Panel background
        pygame.draw.rect(self.screen, WHITE, (GAME_WIDTH, 0, PANEL_WIDTH, HEIGHT))
        pygame.draw.line(self.screen, GRAY, (GAME_WIDTH, 0), (GAME_WIDTH, HEIGHT), 3)
        
        x_offset = GAME_WIDTH + 20
        y = 20
        
        # Title
        title = self.font_large.render("Statistics", True, BLACK)
        self.screen.blit(title, (x_offset, y))
        y += 50
        
        # Current Fibonacci
        n_text = self.font_medium.render(f"Current: F({self.n})", True, BLACK)
        self.screen.blit(n_text, (x_offset, y))
        y += 35
        
        fib_str = str(self.fib_value)
        if len(fib_str) > 20:
            fib_str = fib_str[:20] + "..."
        fib_text = self.font_small.render(f"= {fib_str}", True, DARK_GRAY)
        self.screen.blit(fib_text, (x_offset, y))
        y += 40
        
        # Calculation time
        time_color = RED if self.calculation_time > 0.1 else GREEN
        time_text = self.font_medium.render(f"Calc Time:", True, BLACK)
        self.screen.blit(time_text, (x_offset, y))
        y += 30
        
        time_val = self.font_medium.render(f"{self.calculation_time:.6f}s", True, time_color)
        self.screen.blit(time_val, (x_offset, y))
        y += 45
        
        # Separator
        pygame.draw.line(self.screen, GRAY, (x_offset, y), (x_offset + PANEL_WIDTH - 40, y), 2)
        y += 20
        
        # Algorithm info
        algo_title = self.font_medium.render("Algorithm:", True, BLACK)
        self.screen.blit(algo_title, (x_offset, y))
        y += 30
        
        if self.use_naive:
            lines = [
                "Naive Recursion",
                "",
                "def fib(n):",
                "  if n <= 1:",
                "    return 1",
                "  return fib(n-1)",
                "       + fib(n-2)",
                "",
                "Time: O(2^n)",
                "Space: O(n)"
            ]
            color = DARK_RED
        else:
            lines = [
                "Fast Doubling",
                "",
                "Uses matrix",
                "exponentiation",
                "with doubling",
                "method",
                "",
                "Time: O(log n)",
                "Space: O(log n)"
            ]
            color = DARK_GREEN
        
        for line in lines:
            text = self.font_tiny.render(line, True, color)
            self.screen.blit(text, (x_offset + 5, y))
            y += 20
        
        y += 10
        
        # Performance graph
        if len(self.history) > 1:
            pygame.draw.line(self.screen, GRAY, (x_offset, y), (x_offset + PANEL_WIDTH - 40, y), 2)
            y += 20
            
            graph_title = self.font_medium.render("Performance", True, BLACK)
            self.screen.blit(graph_title, (x_offset, y))
            y += 30
            
            graph_height = 100
            graph_width = PANEL_WIDTH - 60
            graph_x = x_offset + 10
            graph_y = y
            
            pygame.draw.rect(self.screen, LIGHT_GRAY, (graph_x, graph_y, graph_width, graph_height))
            pygame.draw.rect(self.screen, GRAY, (graph_x, graph_y, graph_width, graph_height), 2)
            
            max_time = max(h['time'] for h in self.history)
            if max_time > 0:
                for i, h in enumerate(self.history):
                    if len(self.history) > 1:
                        px = graph_x + (i / (len(self.history) - 1)) * graph_width
                    else:
                        px = graph_x + graph_width / 2
                    py = graph_y + graph_height - (h['time'] / max_time) * (graph_height - 10)
                    col = RED if h['naive'] else GREEN
                    pygame.draw.circle(self.screen, col, (int(px), int(py)), 4)
                    
                    if i > 0:
                        prev_h = self.history[i-1]
                        prev_px = graph_x + ((i-1) / (len(self.history) - 1)) * graph_width
                        prev_py = graph_y + graph_height - (prev_h['time'] / max_time) * (graph_height - 10)
                        pygame.draw.line(self.screen, col, (int(prev_px), int(prev_py)), (int(px), int(py)), 2)
            
            max_label = self.font_tiny.render(f"Max: {max_time:.4f}s", True, DARK_GRAY)
            self.screen.blit(max_label, (graph_x, graph_y + graph_height + 5))
            
            y += graph_height + 30
        
        # Tips
        y = HEIGHT - 180
        pygame.draw.line(self.screen, GRAY, (x_offset, y), (x_offset + PANEL_WIDTH - 40, y), 2)
        y += 20
        
        tips_title = self.font_medium.render("How to Play:", True, BLACK)
        self.screen.blit(tips_title, (x_offset, y))
        y += 25
        
        tips = [
            "• Move to collect items",
            "• Each move increases F(n)",
            "• Items unlock at their F value",
            "• Gold coins = 100 pts",
            "• Pink stars = 500 pts",
            "",
            "Watch naive algorithm",
            "slow down dramatically!"
        ]
        
        for tip in tips:
            text = self.font_tiny.render(tip, True, DARK_GRAY)
            self.screen.blit(text, (x_offset, y))
            y += 18
    
    def draw_warning(self):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        warning_lines = [
            "⚠️ CALCULATION TOO SLOW ⚠️",
            "",
            "Naive recursion has reached its limit!",
            "At n=35, it makes over 29 MILLION function calls.",
            "",
            "This is why algorithm choice matters.",
            "",
            "Press SPACEBAR to switch to Fast Doubling",
            "Press R to restart"
        ]
        
        y = HEIGHT // 2 - 140
        for i, line in enumerate(warning_lines):
            if i == 0:
                text = self.font_large.render(line, True, RED)
            elif line == "":
                y += 10
                continue
            else:
                text = self.font_medium.render(line, True, WHITE)
            rect = text.get_rect(center=(WIDTH // 2, y))
            self.screen.blit(text, rect)
            y += 40
    
    def run(self):
        running = True
        keys_pressed = set()
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.use_naive = not self.use_naive
                        self.paused = False
                        self.warning_shown = False
                    elif event.key == pygame.K_r:
                        self.reset()
                    elif event.key in [pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN]:
                        keys_pressed.add(event.key)
                elif event.type == pygame.KEYUP:
                    if event.key in keys_pressed:
                        keys_pressed.remove(event.key)
            
            # Handle movement with cooldown
            if not self.paused and self.can_move and len(keys_pressed) > 0:
                moved = False
                
                if pygame.K_LEFT in keys_pressed:
                    moved = self.player.move(-1, 0)
                elif pygame.K_RIGHT in keys_pressed:
                    moved = self.player.move(1, 0)
                elif pygame.K_UP in keys_pressed:
                    moved = self.player.move(0, -1)
                elif pygame.K_DOWN in keys_pressed:
                    moved = self.player.move(0, 1)
                
                if moved:
                    self.moves += 1
                    self.n += 1
                    self.can_move = False
                    self.move_cooldown = 15  # Cooldown frames
                    self.calculate_fibonacci()
                    self.check_collection()
                    
                    # Movement particles
                    color = RED if self.use_naive else GREEN
                    for _ in range(5):
                        self.particles.append(Particle(self.player.x, self.player.y, color))
            
            # Update cooldown
            if self.move_cooldown > 0:
                self.move_cooldown -= 1
                if self.move_cooldown == 0:
                    self.can_move = True
            
            # Update player position smoothly
            self.player.update()
            
            # Draw everything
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