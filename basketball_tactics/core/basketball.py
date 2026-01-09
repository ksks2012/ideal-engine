#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Basketball model and properties"""

from typing import Tuple


class Basketball:
    """Represents the basketball on the court"""
    
    def __init__(self, x: float = 0, y: float = 0):
        """
        Initialize basketball
        
        Args:
            x: Initial X position
            y: Initial Y position
        """
        self.x = x
        self.y = y
        self.radius = 8  # Basketball radius in pixels
        self.color = (255, 140, 0)  # Orange color
        self.visible = True
        
        # Physics properties for future use
        self.vx = 0.0  # Velocity X
        self.vy = 0.0  # Velocity Y
        
        # Possession tracking
        self.held_by_player_id = None  # ID of player holding the ball
        
    def set_position(self, x: float, y: float):
        """Set basketball position"""
        self.x = x
        self.y = y
        
    def get_position(self) -> Tuple[float, float]:
        """Get basketball position"""
        return (self.x, self.y)
    
    def attach_to_player(self, player_id: int, player_x: float, player_y: float):
        """
        Attach ball to a player
        
        Args:
            player_id: Player ID holding the ball
            player_x: Player X position
            player_y: Player Y position
        """
        self.held_by_player_id = player_id
        self.x = player_x
        self.y = player_y
        
    def release(self):
        """Release ball from player"""
        self.held_by_player_id = None
        
    def is_held(self) -> bool:
        """Check if ball is held by a player"""
        return self.held_by_player_id is not None
    
    def to_dict(self) -> dict:
        """Serialize basketball to dictionary"""
        return {
            'x': self.x,
            'y': self.y,
            'visible': self.visible,
            'held_by_player_id': self.held_by_player_id,
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Basketball':
        """Deserialize basketball from dictionary"""
        ball = Basketball(data.get('x', 0), data.get('y', 0))
        ball.visible = data.get('visible', True)
        ball.held_by_player_id = data.get('held_by_player_id')
        return ball
