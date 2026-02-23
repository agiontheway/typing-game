import pygame
import random
import sys
from words import HOME_ROW, TOP_ROW, BOTTOM_ROW

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (100, 149, 237)
YELLOW = (255, 215, 0)
BALLOON_COLOR = (255, 105, 180)
GRAY = (128, 128, 128)
LIGHT_BLUE = (173, 216, 230)
GOLD = (255, 215, 0)
ORANGE = (255, 165, 0)
PURPLE = (147, 112, 219)

class MilestoneAnimation:
    """Celebratory animation for score milestones"""
    def __init__(self, x, y, milestone):
        self.x = x
        self.y = y
        self.milestone = milestone
        self.duration = 180  # 3 seconds at 60 FPS
        self.frame = 0
        self.active = True

        # Star particles
        self.stars = []
        for i in range(12):
            angle = (i / 12) * 360
            self.stars.append({
                'angle': angle,
                'distance': 0,
                'size': random.randint(3, 8)
            })

        # Confetti particles
        self.confetti = []
        for i in range(20):
            self.confetti.append({
                'x': x + random.randint(-30, 30),
                'y': y + random.randint(-30, 30),
                'vx': random.uniform(-2, 2),
                'vy': random.uniform(-4, -1),
                'rotation': random.uniform(0, 360),
                'rotation_speed': random.uniform(-10, 10),
                'color': random.choice([GOLD, ORANGE, PURPLE, YELLOW, GREEN]),
                'size': random.randint(4, 10)
            })

    def update(self):
        self.frame += 1
        if self.frame >= self.duration:
            self.active = False
            return

        # Update stars (expand outward)
        for star in self.stars:
            if self.frame < 60:
                star['distance'] += 2
            elif self.frame > 120:
                star['distance'] += 3  # Accelerate outward at end

        # Update confetti (fall with gravity)
        for conf in self.confetti:
            conf['x'] += conf['vx']
            conf['y'] += conf['vy']
            conf['vy'] += 0.2  # Gravity
            conf['rotation'] += conf['rotation_speed']

    def draw(self, screen):
        if not self.active:
            return

        # Calculate alpha for fade out at end
        if self.frame > 150:
            alpha = int(255 * (1 - (self.frame - 150) / 30))
        else:
            alpha = 255

        # Draw confetti
        for conf in self.confetti:
            if 0 <= conf['x'] < SCREEN_WIDTH and 0 <= conf['y'] < SCREEN_HEIGHT:
                # Draw rotated rectangle for confetti
                size = conf['size']
                surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                color_with_alpha = (*conf['color'], max(0, alpha))
                pygame.draw.rect(surf, color_with_alpha, (size // 2, size // 2, size, size))
                # Simple rotation effect by drawing at angle
                screen.blit(surf, (int(conf['x'] - size), int(conf['y'] - size)))

        # Draw expanding stars
        for star in self.stars:
            import math
            angle_rad = math.radians(star['angle'])
            star_x = self.x + math.cos(angle_rad) * star['distance']
            star_y = self.y + math.sin(angle_rad) * star['distance']

            if 0 <= star_x < SCREEN_WIDTH and 0 <= star_y < SCREEN_HEIGHT:
                # Draw star shape (simplified as diamond)
                size = star['size']
                color_with_alpha = (*GOLD, max(0, alpha))
                star_surf = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
                points = [
                    (size * 2, 0),
                    (size * 3, size * 2),
                    (size * 2, size * 4),
                    (size, size * 2)
                ]
                pygame.draw.polygon(star_surf, color_with_alpha, points)
                screen.blit(star_surf, (int(star_x - size * 2), int(star_y - size * 2)))

        # Draw milestone text with scale animation
        if self.frame < 90:
            # Scale up then settle
            scale = min(1.0, 0.5 + (self.frame / 60))
            text_alpha = min(255, alpha)
        else:
            scale = 1.0
            text_alpha = alpha

        font = pygame.font.Font(None, int(48 * scale))
        text = font.render(f"{self.milestone} Points!", True, GOLD)
        text_with_alpha = text.copy()
        text_with_alpha.set_alpha(text_alpha)

        text_rect = text_with_alpha.get_rect(center=(self.x, self.y))

        # Draw text shadow
        shadow = font.render(f"{self.milestone} Points!", True, BLACK)
        shadow.set_alpha(text_alpha // 2)
        shadow_rect = shadow.get_rect(center=(self.x + 2, self.y + 2))
        screen.blit(shadow, shadow_rect)

        # Draw main text
        screen.blit(text_with_alpha, text_rect)

        # Draw celebration emoji/symbol
        if self.frame < 120:
            emoji_font = pygame.font.Font(None, int(64 * scale))
            emoji = emoji_font.render("★", True, YELLOW)
            emoji.set_alpha(text_alpha)
            emoji_rect = emoji.get_rect(center=(self.x, self.y - 40))
            screen.blit(emoji, emoji_rect)

class BalloonEffect:
    """Visual effect for perfect word bonus"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 20
        self.max_radius = 80
        self.alpha = 255
        self.active = True

    def update(self):
        self.radius += 3
        self.alpha -= 8
        if self.alpha <= 0 or self.radius >= self.max_radius:
            self.active = False

    def draw(self, screen):
        if self.active and self.alpha > 0:
            # Create a surface with per-pixel alpha
            balloon_surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            color_with_alpha = (*BALLOON_COLOR, max(0, self.alpha))
            pygame.draw.circle(balloon_surface, color_with_alpha, (self.radius, self.radius), self.radius, 3)
            screen.blit(balloon_surface, (self.x - self.radius, self.y - self.radius))

class TypingGame:
    def __init__(self, word_list, mode_name):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Typing Game")
        self.clock = pygame.time.Clock()

        # Fonts
        self.title_font = pygame.font.Font(None, 48)
        self.target_font = pygame.font.Font(None, 64)
        self.input_font = pygame.font.Font(None, 64)
        self.score_font = pygame.font.Font(None, 36)
        self.info_font = pygame.font.Font(None, 28)

        # Word list for this game mode
        self.word_list = word_list
        self.mode_name = mode_name

        # Game state
        self.target_word = random.choice(self.word_list)
        self.user_input = ""
        self.score = 0
        self.mistakes_in_word = 0
        self.streak = 0
        self.balloon_effects = []
        self.milestone_animations = []
        self.last_milestone = 0

    def get_new_word(self):
        """Get a new random word from the word list"""
        self.target_word = random.choice(self.word_list)
        self.user_input = ""
        self.mistakes_in_word = 0

    def handle_keystroke(self, key):
        """Process a keystroke and update score"""
        if len(self.user_input) < len(self.target_word):
            expected_char = self.target_word[len(self.user_input)]

            if key == expected_char:
                # Correct keystroke
                self.user_input += key
                self.score += 10

                # Check for milestone achievements (every 1000 points)
                current_milestone = (self.score // 1000) * 1000
                if current_milestone > self.last_milestone and current_milestone > 0:
                    self.last_milestone = current_milestone
                    # Create milestone animation in top right corner
                    self.milestone_animations.append(
                        MilestoneAnimation(SCREEN_WIDTH - 150, 100, current_milestone)
                    )

                # Check if word is complete
                if self.user_input == self.target_word:
                    # Perfect word bonus
                    if self.mistakes_in_word == 0:
                        bonus = 50 * (1 + self.streak)
                        self.score += bonus
                        self.streak += 1
                        # Create balloon effect at center
                        self.balloon_effects.append(BalloonEffect(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

                        # Check for milestone again after bonus
                        current_milestone = (self.score // 1000) * 1000
                        if current_milestone > self.last_milestone and current_milestone > 0:
                            self.last_milestone = current_milestone
                            self.milestone_animations.append(
                                MilestoneAnimation(SCREEN_WIDTH - 150, 100, current_milestone)
                            )
                    else:
                        self.streak = 0

                    # Get new word
                    self.get_new_word()
            else:
                # Incorrect keystroke
                self.score = max(0, self.score - 5)
                self.mistakes_in_word += 1
                self.streak = 0

    def handle_backspace(self):
        """Handle backspace key"""
        if len(self.user_input) > 0:
            self.user_input = self.user_input[:-1]

    def draw(self):
        """Draw the game screen"""
        self.screen.fill(WHITE)

        # Draw mode name
        mode_text = self.info_font.render(f"Mode: {self.mode_name}", True, GRAY)
        self.screen.blit(mode_text, (SCREEN_WIDTH - 250, 20))

        # Draw title
        title_text = self.title_font.render("Type the word below:", True, BLACK)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)

        # Draw target word
        target_text = self.target_font.render(self.target_word, True, BLUE)
        target_rect = target_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(target_text, target_rect)

        # Draw user input
        # Show correct characters in green, current position in black
        input_x = SCREEN_WIDTH // 2 - (len(self.target_word) * 20)
        for i, char in enumerate(self.target_word):
            if i < len(self.user_input):
                char_text = self.input_font.render(self.user_input[i], True, GREEN)
            else:
                char_text = self.input_font.render("_", True, BLACK)
            self.screen.blit(char_text, (input_x + i * 40, 300))

        # Draw score
        score_text = self.score_font.render(f"Score: {self.score}", True, BLACK)
        self.screen.blit(score_text, (20, 20))

        # Draw streak
        if self.streak > 0:
            streak_text = self.score_font.render(f"Streak: {self.streak}x", True, YELLOW)
            self.screen.blit(streak_text, (20, 60))

        # Draw mistakes counter
        mistakes_text = self.info_font.render(f"Mistakes this word: {self.mistakes_in_word}", True, RED)
        self.screen.blit(mistakes_text, (20, 100))

        # Draw balloon effects
        for balloon in self.balloon_effects:
            balloon.draw(self.screen)

        # Draw milestone animations
        for milestone in self.milestone_animations:
            milestone.draw(self.screen)

        # Draw instructions
        instruction_text = self.info_font.render("Type the word | Backspace to delete", True, BLACK)
        instruction_rect = instruction_text.get_rect(center=(SCREEN_WIDTH // 2, 500))
        self.screen.blit(instruction_text, instruction_rect)

        pygame.display.flip()

    def update(self):
        """Update game state"""
        # Update balloon effects
        self.balloon_effects = [b for b in self.balloon_effects if b.active]
        for balloon in self.balloon_effects:
            balloon.update()

        # Update milestone animations
        self.milestone_animations = [m for m in self.milestone_animations if m.active]
        for milestone in self.milestone_animations:
            milestone.update()

    def run(self):
        """Main game loop"""
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_BACKSPACE:
                        self.handle_backspace()
                    elif event.unicode.isalpha():
                        self.handle_keystroke(event.unicode.lower())

            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

class MenuScreen:
    """Main menu for selecting game mode"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Typing Game - Select Mode")
        self.clock = pygame.time.Clock()

        # Fonts
        self.title_font = pygame.font.Font(None, 64)
        self.option_font = pygame.font.Font(None, 40)
        self.info_font = pygame.font.Font(None, 24)

        # Menu options
        self.options = [
            ("Home Row (ASDFGHJKL)", HOME_ROW, "Home Row"),
            ("Top Row (QWERTYUIOP)", TOP_ROW, "Top Row"),
            ("Bottom Row (ZXCVBNM)", BOTTOM_ROW, "Bottom Row")
        ]
        self.selected = 0

    def draw(self):
        """Draw the menu screen"""
        self.screen.fill(WHITE)

        # Draw title
        title_text = self.title_font.render("Typing Game", True, BLUE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title_text, title_rect)

        # Draw subtitle
        subtitle_text = self.info_font.render("Select your keyboard row training mode:", True, BLACK)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(subtitle_text, subtitle_rect)

        # Draw menu options
        start_y = 220
        spacing = 80

        for i, (label, _, _) in enumerate(self.options):
            # Highlight selected option
            if i == self.selected:
                color = BLUE
                # Draw selection box
                box_rect = pygame.Rect(SCREEN_WIDTH // 2 - 250, start_y + i * spacing - 10, 500, 60)
                pygame.draw.rect(self.screen, LIGHT_BLUE, box_rect)
                pygame.draw.rect(self.screen, BLUE, box_rect, 3)
            else:
                color = BLACK

            option_text = self.option_font.render(label, True, color)
            option_rect = option_text.get_rect(center=(SCREEN_WIDTH // 2, start_y + i * spacing + 15))
            self.screen.blit(option_text, option_rect)

        # Draw instructions
        instruction_text = self.info_font.render("Use UP/DOWN arrows to select, ENTER to start, ESC to quit", True, GRAY)
        instruction_rect = instruction_text.get_rect(center=(SCREEN_WIDTH // 2, 520))
        self.screen.blit(instruction_text, instruction_rect)

        pygame.display.flip()

    def run(self):
        """Main menu loop"""
        running = True

        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
                    elif event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % len(self.options)
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % len(self.options)
                    elif event.key == pygame.K_RETURN:
                        # Return selected word list and mode name
                        _, word_list, mode_name = self.options[self.selected]
                        return (word_list, mode_name)

            self.draw()
            self.clock.tick(FPS)

        return None

def main():
    """Main entry point"""
    while True:
        # Show menu
        menu = MenuScreen()
        selection = menu.run()

        if selection is None:
            # User quit from menu
            pygame.quit()
            sys.exit()

        # Start game with selected mode
        word_list, mode_name = selection
        game = TypingGame(word_list, mode_name)
        game.run()

        # After game ends, return to menu

if __name__ == "__main__":
    main()
