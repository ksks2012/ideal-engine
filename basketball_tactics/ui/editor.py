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
    MOVE = "MOVE"  # Mode for moving players only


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
        
        # Court setup with NBA proportions (28.65m x 15.24m ≈ 1.88:1 ratio)
        court_width = 950   # Represents 28.65m (length)
        court_height = 506  # Represents 15.24m (width), maintaining 1.88:1 ratio
        court_x = 250
        court_y = 147  # Centered vertically: (800 - 506) / 2 ≈ 147
        self.court = Court(court_x, court_y, court_width, court_height)
        
        # Tactics and players
        self.tactics = Tactics("New Play")
        self._initialize_default_players()
        
        # Initialize basketball at center court
        court_center = self.court.get_center()
        self.tactics.basketball.set_position(court_center[0], court_center[1])
        
        # Simulator
        self.simulator = Simulator(self.tactics.players)
        
        # UI Panels
        self.strategy_panel = StrategyPanel(10, 100, 230, 600)
        self.stats_panel = StatsPanel(1170, 100, 220, 600)
        
        # Edit mode state
        self.selected_player: Optional[Player] = None
        self.dragging = False
        self.dragging_ball = False  # Track if dragging basketball
        self.drawing_arrow = False
        self.arrow_start: Optional[Tuple[int, int]] = None
        self.arrow_type = "move"
        self.selected_arrow: Optional[Arrow] = None  # Track selected arrow for moving
        self.dragging_arrow = False  # Track if dragging arrow
        self.arrow_drag_offset = (0, 0)  # Offset for arrow dragging
        
        # Fonts
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 24)
        self.font_small = pygame.font.Font(None, 20)
        
    def _initialize_default_players(self):
        """Initialize default player positions"""
        # Get court center for positioning
        court_center_x, court_center_y = self.court.get_center()
        
        # Calculate positions based on court dimensions
        # Using meters and converting to pixels via court scale
        scale_x = self.court.scale_x
        scale_y = self.court.scale_y
        
        # Offensive team (red) - positioned on left half court
        # Point Guard: top of the key
        pg_x = self.court.x + int(8.0 * scale_x)  # 8m from baseline
        pg_y = court_center_y
        
        # Shooting Guard: wing position
        sg_x = self.court.x + int(6.0 * scale_x)
        sg_y = court_center_y - int(3.5 * scale_y)
        
        # Small Forward: opposite wing
        sf_x = self.court.x + int(6.0 * scale_x)
        sf_y = court_center_y + int(3.5 * scale_y)
        
        # Power Forward: low post
        pf_x = self.court.x + int(3.5 * scale_x)
        pf_y = court_center_y - int(2.5 * scale_y)
        
        # Center: low post opposite side
        c_x = self.court.x + int(3.5 * scale_x)
        c_y = court_center_y + int(2.5 * scale_y)
        
        offensive_positions = [
            (pg_x, pg_y, "PG"),  # Point Guard
            (sg_x, sg_y, "SG"),  # Shooting Guard
            (sf_x, sf_y, "SF"),  # Small Forward
            (pf_x, pf_y, "PF"),  # Power Forward
            (c_x, c_y, "C"),     # Center
        ]
        
        # Add offensive team (red)
        for i, (x, y, pos) in enumerate(offensive_positions):
            player = Player(i, f"Off {i+1}", pos)
            player.set_position(x, y)
            player.team = 0
            player.color = (255, 50, 50)  # Red
            self.tactics.add_player(player)
        
        # Defensive team (blue) - positioned on right half court
        # Mirror positions on the defensive end
        def_pg_x = self.court.x + self.court.width - int(8.0 * scale_x)
        def_pg_y = court_center_y
        
        def_sg_x = self.court.x + self.court.width - int(6.0 * scale_x)
        def_sg_y = court_center_y - int(3.5 * scale_y)
        
        def_sf_x = self.court.x + self.court.width - int(6.0 * scale_x)
        def_sf_y = court_center_y + int(3.5 * scale_y)
        
        def_pf_x = self.court.x + self.court.width - int(3.5 * scale_x)
        def_pf_y = court_center_y - int(2.5 * scale_y)
        
        def_c_x = self.court.x + self.court.width - int(3.5 * scale_x)
        def_c_y = court_center_y + int(2.5 * scale_y)
        
        defensive_positions = [
            (def_pg_x, def_pg_y, "PG"),  # Point Guard
            (def_sg_x, def_sg_y, "SG"),  # Shooting Guard
            (def_sf_x, def_sf_y, "SF"),  # Small Forward
            (def_pf_x, def_pf_y, "PF"),  # Power Forward
            (def_c_x, def_c_y, "C"),     # Center
        ]
        
        # Add defensive team (blue)
        for i, (x, y, pos) in enumerate(defensive_positions):
            player = Player(i + 5, f"Def {i+1}", pos)
            player.set_position(x, y)
            player.team = 1
            player.color = (50, 50, 255)  # Blue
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
            
        elif event.key == pygame.K_m:
            # Switch to MOVE mode
            self.mode = Mode.MOVE
            self.simulator.stop()
            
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
                
        elif event.key == pygame.K_b:
            # Toggle basketball visibility
            self.tactics.basketball.visible = not self.tactics.basketball.visible
            
        elif event.key == pygame.K_n:
            # Create new stage from current state
            stage = self.tactics.stage_manager.create_new_stage(
                self.tactics.players, 
                self.tactics.basketball, 
                self.tactics.arrows
            )
            print(f"Created {stage.name} (Total: {self.tactics.stage_manager.get_stage_count()})")
            
        elif event.key == pygame.K_u:
            # Update current stage with current state
            self.tactics.stage_manager.update_current_stage(
                self.tactics.players, 
                self.tactics.basketball, 
                self.tactics.arrows
            )
            current = self.tactics.stage_manager.get_current_stage()
            if current:
                print(f"Updated {current.name}")
            
        elif event.key == pygame.K_LEFT:
            # Go to previous stage
            if self.tactics.stage_manager.previous_stage():
                stage = self.tactics.stage_manager.get_current_stage()
                if stage:
                    stage.restore_state(self.tactics.players, self.tactics.basketball, self.tactics.arrows)
                    print(f"Loaded {stage.name}")
                    
        elif event.key == pygame.K_RIGHT:
            # Go to next stage
            if self.tactics.stage_manager.next_stage():
                stage = self.tactics.stage_manager.get_current_stage()
                if stage:
                    stage.restore_state(self.tactics.players, self.tactics.basketball, self.tactics.arrows)
                    print(f"Loaded {stage.name}")
            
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
                
                # In EDIT mode, only allow drawing arrows, not moving players
                # Check if clicking on a player to start drawing arrow
                clicked_player = self._get_player_at_position(mouse_x, mouse_y)
                
                if clicked_player:
                    self.selected_player = clicked_player
                    # Start drawing arrow from player (no dragging in EDIT mode)
                    self.drawing_arrow = True
                    self.arrow_start = (clicked_player.x, clicked_player.y)
                    
            elif self.mode == Mode.MOVE:
                mouse_x, mouse_y = event.pos
                
                # Check if clicking on an arrow first (for move arrows)
                clicked_arrow = self._get_arrow_at_position(mouse_x, mouse_y)
                if clicked_arrow and clicked_arrow.arrow_type == "move":
                    self.selected_arrow = clicked_arrow
                    self.dragging_arrow = True
                    # Calculate offset from arrow start to click point
                    self.arrow_drag_offset = (mouse_x - clicked_arrow.start[0], 
                                             mouse_y - clicked_arrow.start[1])
                    return
                
                # Check if clicking on basketball
                if self._is_point_on_basketball(mouse_x, mouse_y):
                    self.dragging_ball = True
                    return
                
                # Check if clicking on a player
                clicked_player = self._get_player_at_position(mouse_x, mouse_y)
                
                if clicked_player:
                    self.selected_player = clicked_player
                    self.dragging = True
                    
        elif event.button == 3:  # Right click
            if self.mode == Mode.EDIT and self.drawing_arrow:
                # Cancel arrow drawing
                self.drawing_arrow = False
                self.arrow_start = None
            elif self.mode == Mode.EDIT or self.mode == Mode.MOVE:
                # Right click on player to toggle ball possession
                mouse_x, mouse_y = event.pos
                clicked_player = self._get_player_at_position(mouse_x, mouse_y)
                if clicked_player:
                    # Toggle ball possession
                    if self.tactics.basketball.held_by_player_id == clicked_player.id:
                        # Release ball
                        self.tactics.basketball.release()
                        self.tactics.basketball.visible = True
                        print(f"Ball released from {clicked_player.name}")
                    else:
                        # Give ball to player
                        self.tactics.basketball.attach_to_player(
                            clicked_player.id, 
                            clicked_player.x, 
                            clicked_player.y
                        )
                        self.tactics.basketball.visible = False  # Hide main ball
                        print(f"Ball given to {clicked_player.name}")
                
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
                
            elif self.mode == Mode.MOVE:
                # In MOVE mode, just stop dragging
                self.dragging = False
                
            # Stop dragging basketball
            self.dragging_ball = False
            
            # Stop dragging arrow
            self.dragging_arrow = False
            self.selected_arrow = None
                
    def _handle_mouse_motion(self, event):
        """Handle mouse motion events"""
        mouse_x, mouse_y = event.pos
        
        # Handle arrow dragging (move arrows with players and ball) - MOVE mode only
        if self.dragging_arrow and self.selected_arrow:
            if self.court.is_point_on_court(mouse_x, mouse_y):
                # Calculate new arrow position
                new_start_x = mouse_x - self.arrow_drag_offset[0]
                new_start_y = mouse_y - self.arrow_drag_offset[1]
                
                # Calculate displacement
                dx = new_start_x - self.selected_arrow.start[0]
                dy = new_start_y - self.selected_arrow.start[1]
                
                # Move arrow
                self.selected_arrow.start = (new_start_x, new_start_y)
                self.selected_arrow.end = (self.selected_arrow.end[0] + dx, 
                                          self.selected_arrow.end[1] + dy)
                
                # Move associated player if exists
                if self.selected_arrow.player_id is not None:
                    player = self._get_player_by_id(self.selected_arrow.player_id)
                    if player:
                        player.set_position(new_start_x, new_start_y)
                        
                        # If player holds the ball, move ball too
                        if self.tactics.basketball.held_by_player_id == player.id:
                            self.tactics.basketball.set_position(new_start_x, new_start_y)
                
                # Check if basketball is on the arrow path and move it too
                if self._is_basketball_on_arrow(self.selected_arrow):
                    ball_x = self.tactics.basketball.x + dx
                    ball_y = self.tactics.basketball.y + dy
                    self.tactics.basketball.set_position(ball_x, ball_y)
                    
            return
        
        # Handle basketball dragging - MOVE mode only
        if self.dragging_ball and self.court.is_point_on_court(mouse_x, mouse_y):
            self.tactics.basketball.set_position(mouse_x, mouse_y)
            self.tactics.basketball.release()  # Release from player when manually moved
            return
        
        # Handle player dragging - MOVE mode only
        if self.mode == Mode.MOVE and self.dragging and self.selected_player:
            # Update player position if on court
            if self.court.is_point_on_court(mouse_x, mouse_y):
                self.selected_player.set_position(mouse_x, mouse_y)
                
                # If ball is held by this player, move ball with player
                if self.tactics.basketball.held_by_player_id == self.selected_player.id:
                    self.tactics.basketball.set_position(mouse_x, mouse_y)
                
    def _get_player_at_position(self, x: int, y: int) -> Optional[Player]:
        """Get player at given position"""
        for player in self.tactics.players:
            distance = ((player.x - x)**2 + (player.y - y)**2) ** 0.5
            if distance <= player.radius:
                return player
        return None
    
    def _get_player_by_id(self, player_id: int) -> Optional[Player]:
        """Get player by ID"""
        for player in self.tactics.players:
            if player.id == player_id:
                return player
        return None
    
    def _get_arrow_at_position(self, x: int, y: int) -> Optional[Arrow]:
        """Get arrow at given position (check if clicking on arrow start point)"""
        for arrow in self.tactics.arrows:
            # Check if clicking near arrow start point (within 15 pixels)
            distance = ((arrow.start[0] - x)**2 + (arrow.start[1] - y)**2) ** 0.5
            if distance <= 15:
                return arrow
        return None
    
    def _is_basketball_on_arrow(self, arrow: Arrow) -> bool:
        """Check if basketball is overlapping with arrow path"""
        ball = self.tactics.basketball
        
        # Simple check: is ball close to arrow start or end
        start_dist = ((ball.x - arrow.start[0])**2 + (ball.y - arrow.start[1])**2) ** 0.5
        end_dist = ((ball.x - arrow.end[0])**2 + (ball.y - arrow.end[1])**2) ** 0.5
        
        # If ball is within 30 pixels of start or end, consider it "on" the arrow
        return start_dist <= 30 or end_dist <= 30
    
    def _is_point_on_basketball(self, x: int, y: int) -> bool:
        """Check if point is on basketball"""
        if not self.tactics.basketball.visible:
            return False
        ball = self.tactics.basketball
        distance = ((ball.x - x)**2 + (ball.y - y)**2) ** 0.5
        return distance <= ball.radius
    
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
            self._draw_arrow(self.arrow_start, (mouse_x, mouse_y), (150, 150, 150), arrow_type=self.arrow_type)
        
        # Draw players
        self._draw_players()
        
        # Draw basketball
        self._draw_basketball()
        
        # Draw UI panels
        self.strategy_panel.draw(self.screen, self.font_small, self.tactics.tags)
        self.stats_panel.draw(self.screen, self.font_small, self.simulator.stats)
        
        # Draw mode indicator
        self._draw_mode_indicator()
        
        # Draw stage indicator
        self._draw_stage_indicator()
        
        # Draw help text
        self._draw_help_text()
        
        pygame.display.flip()
        
    def _draw_arrows(self):
        """Draw all tactics arrows"""
        for arrow in self.tactics.arrows:
            # Highlight selected arrow
            if arrow == self.selected_arrow:
                # Draw thicker highlight
                self._draw_arrow(arrow.start, arrow.end, (255, 255, 255), width=5, arrow_type=arrow.arrow_type)
            self._draw_arrow(arrow.start, arrow.end, arrow.color, arrow_type=arrow.arrow_type)
            
    def _draw_arrow(self, start: Tuple[float, float], end: Tuple[float, float],
                   color: Tuple[int, int, int], width: int = 3, arrow_type: str = "move"):
        """Draw a single arrow with type-specific head"""
        import math
        
        # Draw line
        pygame.draw.line(self.screen, color,
                        (int(start[0]), int(start[1])),
                        (int(end[0]), int(end[1])), width)
        
        # Calculate angle
        angle = math.atan2(end[1] - start[1], end[0] - start[0])
        arrow_size = 15
        
        if arrow_type == "screen":
            # Draw T-shaped head for screen arrows
            # Perpendicular line at the end
            t_length = 20  # Length of T cross
            perp_angle = angle + math.pi / 2
            
            # Calculate T bar endpoints
            t_left_x = end[0] + t_length / 2 * math.cos(perp_angle)
            t_left_y = end[1] + t_length / 2 * math.sin(perp_angle)
            t_right_x = end[0] - t_length / 2 * math.cos(perp_angle)
            t_right_y = end[1] - t_length / 2 * math.sin(perp_angle)
            
            # Draw T bar
            pygame.draw.line(self.screen, color,
                           (int(t_left_x), int(t_left_y)),
                           (int(t_right_x), int(t_right_y)),
                           width + 1)
        else:
            # Draw regular arrowhead for move and pass arrows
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
            text_color = (255, 255, 255) if player.team == 0 else (255, 255, 200)
            text = self.font_small.render(player.position, True, text_color)
            text_rect = text.get_rect(center=(int(player.x), int(player.y)))
            self.screen.blit(text, text_rect)
            
            # Draw basketball on player if held
            if self.tactics.basketball.held_by_player_id == player.id:
                self._draw_basketball_on_player(player)
            
    def _draw_basketball(self):
        """Draw the basketball (only when not held by player)"""
        if not self.tactics.basketball.visible:
            return
        
        # Don't draw if held by a player (will be drawn on player instead)
        if self.tactics.basketball.held_by_player_id is not None:
            return
            
        ball = self.tactics.basketball
        
        # Draw basketball shadow for depth
        shadow_offset = 2
        pygame.draw.circle(self.screen, (100, 70, 0),
                         (int(ball.x) + shadow_offset, int(ball.y) + shadow_offset),
                         ball.radius, 0)
        
        # Draw basketball main body
        pygame.draw.circle(self.screen, ball.color,
                         (int(ball.x), int(ball.y)),
                         ball.radius)
        
        # Draw basketball outline
        pygame.draw.circle(self.screen, (200, 100, 0),
                         (int(ball.x), int(ball.y)),
                         ball.radius, 2)
        
        # Draw basketball lines for detail
        pygame.draw.arc(self.screen, (200, 100, 0),
                       (int(ball.x) - ball.radius, int(ball.y) - ball.radius,
                        ball.radius * 2, ball.radius * 2),
                       0, 3.14159, 1)
    
    def _draw_basketball_on_player(self, player):
        """Draw a small basketball indicator on player (top-right corner)"""
        # Position: top-right of player circle
        ball_offset_x = 10  # 10 pixels to the right
        ball_offset_y = -10  # 10 pixels up
        ball_x = int(player.x + ball_offset_x)
        ball_y = int(player.y + ball_offset_y)
        ball_radius = 6  # Smaller radius for indicator
        
        # Draw basketball shadow
        pygame.draw.circle(self.screen, (100, 70, 0),
                         (ball_x + 1, ball_y + 1),
                         ball_radius, 0)
        
        # Draw basketball main body
        pygame.draw.circle(self.screen, (255, 140, 0),  # Orange
                         (ball_x, ball_y),
                         ball_radius)
        
        # Draw basketball outline
        pygame.draw.circle(self.screen, (200, 100, 0),
                         (ball_x, ball_y),
                         ball_radius, 2)
            
    def _draw_mode_indicator(self):
        """Draw current mode indicator"""
        mode_colors = {
            Mode.EDIT: (0, 255, 0),      # Green for EDIT
            Mode.PLAY: (255, 165, 0),    # Orange for PLAY
            Mode.MOVE: (255, 255, 0),    # Yellow for MOVE
        }
        mode_color = mode_colors.get(self.mode, (255, 255, 255))
        mode_text = self.font_large.render(f"Mode: {self.mode}", True, mode_color)
        self.screen.blit(mode_text, (self.width // 2 - 100, 20))
        
    def _draw_stage_indicator(self):
        """Draw current stage indicator"""
        stage_count = self.tactics.stage_manager.get_stage_count()
        current_stage = self.tactics.stage_manager.get_current_stage()
        
        if stage_count > 0 and current_stage:
            stage_text = f"Stage: {current_stage.stage_number}/{stage_count}"
            text = self.font_medium.render(stage_text, True, (200, 200, 255))
            self.screen.blit(text, (self.width // 2 - 80, 60))
        elif stage_count == 0:
            stage_text = "No stages (Press N to create)"
            text = self.font_small.render(stage_text, True, (150, 150, 150))
            self.screen.blit(text, (self.width // 2 - 100, 60))
        
    def _draw_help_text(self):
        """Draw help text"""
        help_texts = [
            "E: Edit (Draw Only) | M: Move (Drag All) | P: Play | Right-Click: Give/Take Ball",
            "←/→: Prev/Next Stage | 1: Move | 2: Pass | 3: Screen (T-shape) | N/U: Stage",
            "Ctrl+S: Save | Ctrl+L: Load | C: Clear | Space: Pause",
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
