#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Main editor UI and game loop"""

import pygame
import sys
from typing import Optional, Tuple, List
from ..core.player import Player
from ..core.tactics import Tactics, Arrow
from ..core.simulator import Simulator
from .court import Court
from .panels import StrategyPanel, StatsPanel


class Mode:
    """Editor modes"""
    EDIT = "EDIT"
    PLAY = "PLAY"


class Editor:
    """Main basketball tactics editor"""
    
    def __init__(self, width: int = 1400, height: int = 800):
        """
        Initialize editor
        
        Args:
            width: Window width
            height: Window height
        """
        pygame.init()
        
        self.width = width
        self.height = height
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Basketball Tactics Editor")
        
        self.clock = pygame.time.Clock()
        self.fps = 60
        self.running = True
        
        # Mode
        self.mode = Mode.EDIT
        
        # Court setup
        court_width = 900
        court_height = 600
        court_x = 250
        court_y = 100
        self.court = Court(court_x, court_y, court_width, court_height)
        
        # Tactics and players
        self.tactics = Tactics("New Play")
        self._initialize_default_players()
        
        # Simulator
        self.simulator = Simulator(self.tactics.players)
        
        # UI Panels
        self.strategy_panel = StrategyPanel(10, 100, 230, 600)
        self.stats_panel = StatsPanel(1170, 100, 220, 600)
        
        # Edit mode state
        self.selected_player: Optional[Player] = None
        self.dragging = False
        self.drawing_arrow = False
        self.arrow_start: Optional[Tuple[int, int]] = None
        self.arrow_type = "move"
        
        # Fonts
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 20)
        
    def _initialize_default_players(self):
        """Initialize default player positions"""
        # Offensive team (red)
        positions = [
            (350, 350, "PG"),  # Point Guard
            (400, 250, "SG"),  # Shooting Guard
            (400, 450, "SF"),  # Small Forward
            (500, 300, "PF"),  # Power Forward
            (500, 400, "C"),   # Center
        ]
        
        for i, (x, y, pos) in enumerate(positions):
            player = Player(i, f"Player {i+1}", pos)
            player.set_position(x, y)
            player.team = 0
            player.color = (255, 50, 50)
            self.tactics.add_player(player)
            
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.KEYDOWN:
                self._handle_keydown(event)
                
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._handle_mouse_down(event)
                
            elif event.type == pygame.MOUSEBUTTONUP:
                self._handle_mouse_up(event)
                
            elif event.type == pygame.MOUSEMOTION:
                self._handle_mouse_motion(event)
                
    def _handle_keydown(self, event):
        """Handle keyboard events"""
        if event.key == pygame.K_ESCAPE:
            self.running = False
            
        elif event.key == pygame.K_e:
            # Switch to EDIT mode
            self.mode = Mode.EDIT
            self.simulator.stop()
            
        elif event.key == pygame.K_p:
            # Switch to PLAY mode
            self.mode = Mode.PLAY
            self.simulator.reset()
            self.simulator.execute_arrows(self.tactics.arrows)
            self.simulator.start()
            
        elif event.key == pygame.K_SPACE:
            # Pause/Resume simulation
            if self.mode == Mode.PLAY:
                if self.simulator.running:
                    self.simulator.stop()
                else:
                    self.simulator.start()
                    
        elif event.key == pygame.K_r:
            # Reset simulation
            if self.mode == Mode.PLAY:
                self.simulator.reset()
                self.simulator.execute_arrows(self.tactics.arrows)
                
        elif event.key == pygame.K_s and pygame.key.get_mods() & pygame.KMOD_CTRL:
            # Save tactics (Ctrl+S)
            self.tactics.save_to_file("tactics/current_play.json")
            print("Tactics saved!")
            
        elif event.key == pygame.K_l and pygame.key.get_mods() & pygame.KMOD_CTRL:
            # Load tactics (Ctrl+L)
            try:
                self.tactics = Tactics.load_from_file("tactics/current_play.json")
                self.simulator = Simulator(self.tactics.players)
                print("Tactics loaded!")
            except Exception as e:
                print(f"Failed to load tactics: {e}")
                
        elif event.key == pygame.K_c:
            # Clear arrows
            if self.mode == Mode.EDIT:
                self.tactics.clear_arrows()
                
        elif event.key == pygame.K_1:
            self.arrow_type = "move"
        elif event.key == pygame.K_2:
            self.arrow_type = "pass"
        elif event.key == pygame.K_3:
            self.arrow_type = "screen"
            
    def _handle_mouse_down(self, event):
        """Handle mouse button down events"""
        if event.button == 1:  # Left click
            if self.mode == Mode.EDIT:
                mouse_x, mouse_y = event.pos
                
                # Check if clicking on a player
                clicked_player = self._get_player_at_position(mouse_x, mouse_y)
                
                if clicked_player:
                    self.selected_player = clicked_player
                    self.dragging = True
                    
                    # Start drawing arrow from player
                    self.drawing_arrow = True
                    self.arrow_start = (clicked_player.x, clicked_player.y)
                    
        elif event.button == 3:  # Right click
            if self.mode == Mode.EDIT and self.drawing_arrow:
                # Cancel arrow drawing
                self.drawing_arrow = False
                self.arrow_start = None
                
    def _handle_mouse_up(self, event):
        """Handle mouse button up events"""
        if event.button == 1:  # Left click
            if self.mode == Mode.EDIT:
                if self.drawing_arrow and self.arrow_start:
                    mouse_x, mouse_y = event.pos
                    
                    # Create arrow if on court
                    if self.court.is_point_on_court(mouse_x, mouse_y):
                        arrow = Arrow(
                            self.arrow_start,
                            (mouse_x, mouse_y),
                            self.selected_player.id if self.selected_player else None,
                            self.arrow_type
                        )
                        self.tactics.add_arrow(arrow)
                        
                self.dragging = False
                self.drawing_arrow = False
                self.arrow_start = None
                
    def _handle_mouse_motion(self, event):
        """Handle mouse motion events"""
        if self.mode == Mode.EDIT and self.dragging and self.selected_player:
            mouse_x, mouse_y = event.pos
            
            # Update player position if on court
            if self.court.is_point_on_court(mouse_x, mouse_y):
                self.selected_player.set_position(mouse_x, mouse_y)
                
    def _get_player_at_position(self, x: int, y: int) -> Optional[Player]:
        """Get player at given position"""
        for player in self.tactics.players:
            distance = ((player.x - x)**2 + (player.y - y)**2) ** 0.5
            if distance <= player.radius:
                return player
        return None
    
    def update(self):
        """Update game state"""
        if self.mode == Mode.PLAY and self.simulator.running:
            self.simulator.update(1.0 / self.fps)
            
    def draw(self):
        """Draw everything"""
        # Clear screen
        self.screen.fill((40, 40, 40))
        
        # Draw court
        self.court.draw(self.screen)
        
        # Draw arrows
        self._draw_arrows()
        
        # Draw current arrow being created
        if self.mode == Mode.EDIT and self.drawing_arrow and self.arrow_start:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            self._draw_arrow(self.arrow_start, (mouse_x, mouse_y), (150, 150, 150))
        
        # Draw players
        self._draw_players()
        
        # Draw UI panels
        self.strategy_panel.draw(self.screen, self.font_small, self.tactics.tags)
        self.stats_panel.draw(self.screen, self.font_small, self.simulator.stats)
        
        # Draw mode indicator
        self._draw_mode_indicator()
        
        # Draw help text
        self._draw_help_text()
        
        pygame.display.flip()
        
    def _draw_arrows(self):
        """Draw all tactics arrows"""
        for arrow in self.tactics.arrows:
            self._draw_arrow(arrow.start, arrow.end, arrow.color)
            
    def _draw_arrow(self, start: Tuple[float, float], end: Tuple[float, float],
                   color: Tuple[int, int, int]):
        """Draw a single arrow"""
        # Draw line
        pygame.draw.line(self.screen, color,
                        (int(start[0]), int(start[1])),
                        (int(end[0]), int(end[1])), 3)
        
        # Draw arrowhead
        import math
        angle = math.atan2(end[1] - start[1], end[0] - start[0])
        arrow_size = 15
        
        left_angle = angle + 2.8
        right_angle = angle - 2.8
        
        left_point = (
            end[0] - arrow_size * math.cos(left_angle),
            end[1] - arrow_size * math.sin(left_angle)
        )
        right_point = (
            end[0] - arrow_size * math.cos(right_angle),
            end[1] - arrow_size * math.sin(right_angle)
        )
        
        pygame.draw.polygon(self.screen, color, [end, left_point, right_point])
        
    def _draw_players(self):
        """Draw all players"""
        for player in self.tactics.players:
            # Draw player circle
            color = player.color
            if player == self.selected_player:
                # Highlight selected player
                pygame.draw.circle(self.screen, (255, 255, 0),
                                 (int(player.x), int(player.y)),
                                 player.radius + 3, 3)
            
            pygame.draw.circle(self.screen, color,
                             (int(player.x), int(player.y)),
                             player.radius)
            
            # Draw player position text
            text = self.font_small.render(player.position, True, (255, 255, 255))
            text_rect = text.get_rect(center=(int(player.x), int(player.y)))
            self.screen.blit(text, text_rect)
            
    def _draw_mode_indicator(self):
        """Draw current mode indicator"""
        mode_color = (0, 255, 0) if self.mode == Mode.EDIT else (255, 165, 0)
        mode_text = self.font_large.render(f"Mode: {self.mode}", True, mode_color)
        self.screen.blit(mode_text, (self.width // 2 - 100, 20))
        
    def _draw_help_text(self):
        """Draw help text"""
        help_texts = [
            "E: Edit Mode | P: Play Mode | Space: Pause/Resume",
            "1: Move Arrow | 2: Pass Arrow | 3: Screen Arrow",
            "C: Clear Arrows | Ctrl+S: Save | Ctrl+L: Load",
        ]
        
        y_offset = self.height - 60
        for text in help_texts:
            rendered = self.font_small.render(text, True, (200, 200, 200))
            self.screen.blit(rendered, (20, y_offset))
            y_offset += 20
            
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.fps)
            
        pygame.quit()
        sys.exit()


def main():
    """Entry point"""
    editor = Editor()
    editor.run()


if __name__ == "__main__":
    main()
