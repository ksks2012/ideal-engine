#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Basketball court rendering"""

import pygame
from typing import Tuple


class Court:
    """Renders a basketball court"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """
        Initialize court
        
        Args:
            x: X position of court
            y: Y position of court
            width: Court width in pixels
            height: Court height in pixels
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        # Colors
        self.court_color = (210, 180, 140)  # Tan/wood color
        self.line_color = (255, 255, 255)   # White lines
        self.three_point_color = (255, 255, 255)
        
    def draw(self, surface: pygame.Surface):
        """Draw the basketball court"""
        # Draw court background
        pygame.draw.rect(surface, self.court_color, 
                        (self.x, self.y, self.width, self.height))
        
        # Draw border
        pygame.draw.rect(surface, self.line_color,
                        (self.x, self.y, self.width, self.height), 3)
        
        # Draw center line
        center_x = self.x + self.width // 2
        pygame.draw.line(surface, self.line_color,
                        (center_x, self.y),
                        (center_x, self.y + self.height), 2)
        
        # Draw center circle
        center_y = self.y + self.height // 2
        pygame.draw.circle(surface, self.line_color,
                          (center_x, center_y), 50, 2)
        
        # Draw three-point line (simplified arc)
        # Left side (offensive side)
        three_point_radius = int(self.height * 0.35)
        basket_x = self.x + 50
        basket_y = center_y
        
        pygame.draw.arc(surface, self.three_point_color,
                       (basket_x - three_point_radius,
                        basket_y - three_point_radius,
                        three_point_radius * 2,
                        three_point_radius * 2),
                       -1.2, 1.2, 2)
        
        # Draw paint/key
        key_width = 150
        key_height = int(self.height * 0.3)
        key_x = self.x + 20
        key_y = center_y - key_height // 2
        
        pygame.draw.rect(surface, self.line_color,
                        (key_x, key_y, key_width, key_height), 2)
        
        # Draw basket
        pygame.draw.circle(surface, self.line_color,
                          (basket_x, basket_y), 8, 2)
        
        # Draw backboard
        pygame.draw.line(surface, self.line_color,
                        (self.x + 30, basket_y - 30),
                        (self.x + 30, basket_y + 30), 3)
        
    def is_point_on_court(self, x: int, y: int) -> bool:
        """Check if a point is on the court"""
        return (self.x <= x <= self.x + self.width and
                self.y <= y <= self.y + self.height)
    
    def get_center(self) -> Tuple[int, int]:
        """Get the center point of the court"""
        return (self.x + self.width // 2, self.y + self.height // 2)
