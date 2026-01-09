#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""UI panels for strategy and statistics"""

import pygame
from typing import List
from ..core.simulator import SimulationStats


class StrategyPanel:
    """Left panel for strategy selection and tags"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """
        Initialize strategy panel
        
        Args:
            x: X position
            y: Y position
            width: Panel width
            height: Panel height
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        self.bg_color = (60, 60, 60)
        self.border_color = (100, 100, 100)
        
        # Predefined strategy tags
        self.available_strategies = [
            "Pick and Roll",
            "Isolation",
            "Motion Offense",
            "Triangle Offense",
            "Zone Defense",
            "Man-to-Man",
            "Press Defense",
            "Fast Break",
        ]
        
    def draw(self, surface: pygame.Surface, font: pygame.font.Font,
             active_tags: List[str]):
        """
        Draw the strategy panel
        
        Args:
            surface: Surface to draw on
            font: Font to use
            active_tags: Currently active strategy tags
        """
        # Draw background
        pygame.draw.rect(surface, self.bg_color,
                        (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, self.border_color,
                        (self.x, self.y, self.width, self.height), 2)
        
        # Draw title
        title = font.render("Strategy Tags", True, (255, 255, 255))
        surface.blit(title, (self.x + 10, self.y + 10))
        
        # Draw strategy list
        y_offset = self.y + 50
        for strategy in self.available_strategies:
            is_active = strategy in active_tags
            color = (0, 255, 0) if is_active else (200, 200, 200)
            
            text = font.render(f"{'✓' if is_active else '○'} {strategy}",
                             True, color)
            surface.blit(text, (self.x + 15, y_offset))
            y_offset += 30
            
        # Draw instructions
        y_offset += 30
        instructions = [
            "Instructions:",
            "Click to toggle tags",
            "(Future feature)",
        ]
        
        for instruction in instructions:
            text = font.render(instruction, True, (150, 150, 150))
            surface.blit(text, (self.x + 10, y_offset))
            y_offset += 25


class StatsPanel:
    """Right panel for simulation statistics"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """
        Initialize stats panel
        
        Args:
            x: X position
            y: Y position
            width: Panel width
            height: Panel height
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        self.bg_color = (60, 60, 60)
        self.border_color = (100, 100, 100)
        
    def draw(self, surface: pygame.Surface, font: pygame.font.Font,
             stats: SimulationStats):
        """
        Draw the statistics panel
        
        Args:
            surface: Surface to draw on
            font: Font to use
            stats: Simulation statistics
        """
        # Draw background
        pygame.draw.rect(surface, self.bg_color,
                        (self.x, self.y, self.width, self.height))
        pygame.draw.rect(surface, self.border_color,
                        (self.x, self.y, self.width, self.height), 2)
        
        # Draw title
        title = font.render("Statistics", True, (255, 255, 255))
        surface.blit(title, (self.x + 10, self.y + 10))
        
        # Draw score
        y_offset = self.y + 50
        score_text = font.render(f"Score: {stats.score_offense} - {stats.score_defense}",
                                True, (255, 255, 255))
        surface.blit(score_text, (self.x + 10, y_offset))
        y_offset += 40
        
        # Draw statistics
        stat_items = [
            ("Possessions", stats.possessions),
            ("Turnovers", stats.turnovers),
            ("Shots Taken", stats.shots_taken),
            ("Shots Made", stats.shots_made),
            ("FG%", f"{(stats.shots_made / max(stats.shots_taken, 1) * 100):.1f}%"),
            ("Pace", f"{stats.pace:.1f}"),
        ]
        
        for label, value in stat_items:
            text = font.render(f"{label}: {value}", True, (200, 200, 200))
            surface.blit(text, (self.x + 10, y_offset))
            y_offset += 30
            
        # Draw additional info
        y_offset += 20
        info_texts = [
            "Simulation Info:",
            "",
            "Stats update during",
            "PLAY mode when",
            "actions are executed",
        ]
        
        for info in info_texts:
            text = font.render(info, True, (150, 150, 150))
            surface.blit(text, (self.x + 10, y_offset))
            y_offset += 25
