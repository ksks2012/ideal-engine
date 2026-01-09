#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Basketball court rendering with NBA standard dimensions"""

import pygame
import math
from typing import Tuple


class Court:
    """Renders a basketball court based on NBA standard dimensions
    
    NBA Court Dimensions:
    - Length: 28.65m (94 ft)
    - Width: 15.24m (50 ft)
    - Three-point arc: 7.25m (23.75 ft) from basket center
    - Three-point corner: 6.70m from basket center
    - Free throw line: 4.57m (15 ft) from basket center
    - Basket height: 3.05m (10 ft)
    - Line width: 0.05m (5 cm)
    """
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """
        Initialize court
        
        Args:
            x: X position of court
            y: Y position of court
            width: Court width in pixels (will represent 28.65m)
            height: Court height in pixels (will represent 15.24m)
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        
        # NBA dimensions in meters
        self.court_length_m = 28.65  # 94 ft
        self.court_width_m = 15.24   # 50 ft
        
        # Scale factor: pixels per meter
        self.scale_x = width / self.court_length_m
        self.scale_y = height / self.court_width_m
        
        # Use average scale for circular elements to maintain proportions
        self.scale = (self.scale_x + self.scale_y) / 2
        
        # Line width in pixels (5 cm = 0.05m)
        self.line_width = max(2, int(0.05 * self.scale))
        
        # Colors
        self.court_color = (210, 180, 140)  # Tan/wood color
        self.line_color = (255, 255, 255)   # White lines
        self.three_point_color = (255, 255, 255)
        self.paint_color = (200, 170, 130)  # Slightly darker for paint area
        
    def draw(self, surface: pygame.Surface):
        """Draw the basketball court with NBA standard dimensions"""
        # Draw court background
        pygame.draw.rect(surface, self.court_color, 
                        (self.x, self.y, self.width, self.height))
        
        # Draw border (court boundary)
        pygame.draw.rect(surface, self.line_color,
                        (self.x, self.y, self.width, self.height), self.line_width)
        
        # Calculate center positions
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        
        # Draw center line
        pygame.draw.line(surface, self.line_color,
                        (center_x, self.y),
                        (center_x, self.y + self.height), self.line_width)
        
        # Draw center circle (radius 1.8m = 6 ft)
        center_circle_radius = int(1.8 * self.scale)
        pygame.draw.circle(surface, self.line_color,
                          (center_x, center_y), center_circle_radius, self.line_width)
        
        # Draw both half courts (left = offensive, right = defensive)
        self._draw_half_court(surface, self.x, center_y, facing_right=True)
        self._draw_half_court(surface, self.x + self.width, center_y, facing_right=False)
        
    def _draw_half_court(self, surface: pygame.Surface, baseline_x: int, 
                        center_y: int, facing_right: bool):
        """
        Draw one half of the court including basket, three-point line, paint area
        
        Args:
            surface: Surface to draw on
            baseline_x: X position of the baseline
            center_y: Y position of court center
            facing_right: True if basket faces right, False if faces left
        """
        direction = 1 if facing_right else -1
        
        # Basket position (1.575m from baseline = 5.18 ft, center of basket)
        basket_distance_m = 1.575
        basket_x = baseline_x + direction * int(basket_distance_m * self.scale_x)
        basket_y = center_y
        
        # Draw backboard (1.2m wide = 4 ft, positioned 1.2m from baseline)
        backboard_width_m = 1.2
        backboard_x = baseline_x + direction * int(1.2 * self.scale_x)
        backboard_half_height = int((backboard_width_m / 2) * self.scale_y)
        pygame.draw.line(surface, self.line_color,
                        (backboard_x, center_y - backboard_half_height),
                        (backboard_x, center_y + backboard_half_height), 
                        self.line_width + 1)
        
        # Draw basket rim (diameter 0.45m = 18 inches)
        rim_radius = int(0.45 * self.scale / 2)
        pygame.draw.circle(surface, (255, 100, 0),  # Orange rim
                          (basket_x, basket_y), rim_radius, self.line_width)
        
        # Draw paint area (key/lane)
        # Width: 4.9m (16 ft), Length from baseline: 5.8m (19 ft)
        paint_width_m = 4.9
        paint_length_m = 5.8
        paint_width = int(paint_width_m * self.scale_y)
        paint_length = int(paint_length_m * self.scale_x)
        
        paint_x = baseline_x if facing_right else baseline_x - paint_length
        paint_y = center_y - paint_width // 2
        
        # Draw paint background (slightly darker)
        pygame.draw.rect(surface, self.paint_color,
                        (paint_x, paint_y, paint_length, paint_width))
        
        # Draw paint outline
        pygame.draw.rect(surface, self.line_color,
                        (paint_x, paint_y, paint_length, paint_width), 
                        self.line_width)
        
        # Draw free throw line (4.57m from basket center = 15 ft)
        free_throw_distance_m = 4.57
        free_throw_x = basket_x + direction * int(free_throw_distance_m * self.scale_x)
        free_throw_top_y = paint_y
        free_throw_bottom_y = paint_y + paint_width
        
        pygame.draw.line(surface, self.line_color,
                        (free_throw_x, free_throw_top_y),
                        (free_throw_x, free_throw_bottom_y), 
                        self.line_width)
        
        # Draw free throw circle (radius 1.8m = 6 ft)
        ft_circle_radius = int(1.8 * self.scale)
        pygame.draw.circle(surface, self.line_color,
                          (free_throw_x, center_y), 
                          ft_circle_radius, self.line_width)
        
        # Draw three-point line
        self._draw_three_point_line(surface, basket_x, basket_y, 
                                    baseline_x, facing_right)
        
        # Draw restricted area arc (1.25m radius = 4 ft)
        restricted_radius = int(1.25 * self.scale)
        start_angle = -math.pi/2 if facing_right else math.pi/2
        end_angle = math.pi/2 if facing_right else 3*math.pi/2
        
        self._draw_arc(surface, basket_x, basket_y, restricted_radius,
                      start_angle, end_angle, self.line_color, self.line_width)
    
    def _draw_three_point_line(self, surface: pygame.Surface, 
                               basket_x: int, basket_y: int,
                               baseline_x: int, facing_right: bool):
        """
        Draw the three-point line
        
        Args:
            surface: Surface to draw on
            basket_x: X position of basket center
            basket_y: Y position of basket center
            baseline_x: X position of baseline
            facing_right: True if basket faces right
        """
        # Three-point arc radius: 7.25m (23.75 ft)
        three_point_radius_m = 7.24  # 23.75 ft
        three_point_radius = int(three_point_radius_m * self.scale)
        
        # Three-point corner distance: 6.70m from basket (straight line to corner)
        corner_distance_m = 6.70  # 22 ft
        corner_y_offset = int(corner_distance_m * self.scale_y)
        
        direction = 1 if facing_right else -1
        
        # Calculate where the arc meets the corner lines
        # The arc should connect smoothly to the corner lines
        # Find the x position where the arc intersects y = corner_y_offset
        try:
            # Using Pythagorean theorem: x² + y² = r²
            # Solve for x when y = corner_y_offset
            x_offset_from_basket = math.sqrt(three_point_radius**2 - corner_y_offset**2)
            arc_end_x = basket_x + direction * x_offset_from_basket
        except ValueError:
            # If corner is beyond arc radius, use approximation
            arc_end_x = basket_x + direction * three_point_radius * 0.5
        
        # Draw corner lines (straight portions) - from baseline to arc
        # Top corner line
        pygame.draw.line(surface, self.three_point_color,
                        (baseline_x, basket_y - corner_y_offset),
                        (int(arc_end_x), basket_y - corner_y_offset),
                        self.line_width)
        
        # Bottom corner line
        pygame.draw.line(surface, self.three_point_color,
                        (baseline_x, basket_y + corner_y_offset),
                        (int(arc_end_x), basket_y + corner_y_offset),
                        self.line_width)
        
        # Draw the arc portion
        # Calculate angles for the arc to connect with corner lines
        max_angle = math.asin(min(1.0, corner_y_offset / three_point_radius))
        
        if facing_right:
            start_angle = -max_angle
            end_angle = max_angle
        else:
            start_angle = math.pi - max_angle
            end_angle = math.pi + max_angle
        
        self._draw_arc(surface, basket_x, basket_y, three_point_radius,
                      start_angle, end_angle, self.three_point_color, self.line_width)
    
    def _draw_arc(self, surface: pygame.Surface, center_x: int, center_y: int,
                  radius: int, start_angle: float, end_angle: float,
                  color: Tuple[int, int, int], width: int):
        """
        Draw an arc using line segments
        
        Args:
            surface: Surface to draw on
            center_x: X position of arc center
            center_y: Y position of arc center
            radius: Arc radius in pixels
            start_angle: Start angle in radians
            end_angle: End angle in radians
            color: Line color
            width: Line width
        """
        # Number of segments for smooth arc
        segments = max(20, int(abs(end_angle - start_angle) * radius / 5))
        
        points = []
        for i in range(segments + 1):
            angle = start_angle + (end_angle - start_angle) * i / segments
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            points.append((int(x), int(y)))
        
        if len(points) > 1:
            pygame.draw.lines(surface, color, False, points, width)
        
    def is_point_on_court(self, x: int, y: int) -> bool:
        """Check if a point is on the court"""
        return (self.x <= x <= self.x + self.width and
                self.y <= y <= self.y + self.height)
    
    def get_center(self) -> Tuple[int, int]:
        """Get the center point of the court"""
        return (self.x + self.width // 2, self.y + self.height // 2)
