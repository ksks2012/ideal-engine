#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Player data model and attributes"""

from typing import Dict, Tuple


class Player:
    """Represents a basketball player with attributes and position"""
    
    def __init__(self, player_id: int, name: str, position: str, 
                 attributes: Dict[str, float] = None):
        """
        Initialize a player
        
        Args:
            player_id: Unique player identifier
            name: Player name
            position: Player position (PG, SG, SF, PF, C)
            attributes: Dictionary of player attributes (e.g., 3PT, Speed, Defense)
        """
        self.id = player_id
        self.name = name
        self.position = position
        self.attributes = attributes or {
            '3PT': 70,      # Three-point shooting ability (0-100)
            '2PT': 75,      # Two-point shooting ability (0-100)
            'Speed': 70,    # Movement speed (0-100)
            'Defense': 70,  # Defensive ability (0-100)
            'Pass': 70,     # Passing ability (0-100)
            'Dribble': 70,  # Ball handling (0-100)
        }
        
        # Current position on the court (x, y in pixels)
        self.x = 0
        self.y = 0
        
        # Team (0 = offense, 1 = defense)
        self.team = 0
        
        # Visual properties
        self.color = (255, 0, 0) if self.team == 0 else (0, 0, 255)
        self.radius = 15
        self.selected = False
        
    def set_position(self, x: float, y: float):
        """Set player position on court"""
        self.x = x
        self.y = y
        
    def get_position(self) -> Tuple[float, float]:
        """Get player position on court"""
        return (self.x, self.y)
    
    def get_shooting_modifier(self, shot_type: str) -> float:
        """
        Get shooting probability modifier based on player attributes
        
        Args:
            shot_type: '2PT' or '3PT'
            
        Returns:
            Modifier value (e.g., 0.2 for +20%)
        """
        base_skill = self.attributes.get(shot_type, 70)
        return (base_skill - 70) / 100.0  # Convert to modifier around 0
    
    def to_dict(self) -> Dict:
        """Serialize player to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'position': self.position,
            'attributes': self.attributes,
            'x': self.x,
            'y': self.y,
            'team': self.team,
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Player':
        """Deserialize player from dictionary"""
        player = Player(
            data['id'],
            data['name'],
            data['position'],
            data.get('attributes')
        )
        player.set_position(data['x'], data['y'])
        player.team = data.get('team', 0)
        # Set color based on team after loading
        player.color = (255, 50, 50) if player.team == 0 else (50, 50, 255)
        return player
