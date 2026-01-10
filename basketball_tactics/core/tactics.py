#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Tactics data model for saving/loading plays"""

import json
from typing import List, Dict, Tuple
from .player import Player
from .basketball import Basketball
from .stage import StageManager


class Arrow:
    """Represents a movement arrow on the tactics board"""
    
    def __init__(self, start: Tuple[float, float], end: Tuple[float, float],
                 player_id: int = None, arrow_type: str = "move"):
        """
        Initialize an arrow
        
        Args:
            start: Starting position (x, y)
            end: Ending position (x, y)
            player_id: Associated player ID (if any)
            arrow_type: Type of arrow (move, pass, screen)
        """
        self.start = start
        self.end = end
        self.player_id = player_id
        self.arrow_type = arrow_type
        self.color = self._get_color_by_type()
        
    def _get_color_by_type(self) -> Tuple[int, int, int]:
        """Get arrow color based on type"""
        colors = {
            'move': (0, 255, 0),      # Green for movement
            'pass': (255, 255, 0),    # Yellow for pass
            'screen': (255, 165, 0),  # Orange for screen
        }
        return colors.get(self.arrow_type, (255, 255, 255))
    
    def to_dict(self) -> Dict:
        """Serialize arrow to dictionary"""
        return {
            'start': list(self.start),
            'end': list(self.end),
            'player_id': self.player_id,
            'arrow_type': self.arrow_type,
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Arrow':
        """Deserialize arrow from dictionary"""
        return Arrow(
            tuple(data['start']),
            tuple(data['end']),
            data.get('player_id'),
            data.get('arrow_type', 'move')
        )


class Tactics:
    """Represents a complete tactics/play"""
    
    def __init__(self, name: str = "New Play"):
        """
        Initialize tactics
        
        Args:
            name: Name of the play/tactics
        """
        self.name = name
        self.players: List[Player] = []
        self.arrows: List[Arrow] = []
        self.tags: List[str] = []  # Strategy tags (e.g., "Pick and Roll", "Zone Defense")
        self.description = ""
        self.basketball = Basketball()  # Add basketball to tactics
        self.stage_manager = StageManager()  # Add stage management
        
    def add_player(self, player: Player):
        """Add a player to the tactics"""
        self.players.append(player)
        
    def add_arrow(self, arrow: Arrow):
        """Add an arrow to the tactics"""
        self.arrows.append(arrow)
        
    def remove_arrow(self, arrow: Arrow):
        """Remove an arrow from the tactics"""
        if arrow in self.arrows:
            self.arrows.remove(arrow)
            
    def clear_arrows(self):
        """Clear all arrows"""
        self.arrows.clear()
        
    def to_dict(self) -> Dict:
        """Serialize tactics to dictionary"""
        return {
            'name': self.name,
            'players': [p.to_dict() for p in self.players],
            'arrows': [a.to_dict() for a in self.arrows],
            'tags': self.tags,
            'description': self.description,
            'basketball': self.basketball.to_dict(),
            'stages': self.stage_manager.to_dict(),
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Tactics':
        """Deserialize tactics from dictionary"""
        tactics = Tactics(data.get('name', 'New Play'))
        tactics.players = [Player.from_dict(p) for p in data.get('players', [])]
        tactics.arrows = [Arrow.from_dict(a) for a in data.get('arrows', [])]
        tactics.tags = data.get('tags', [])
        tactics.description = data.get('description', '')
        
        # Load basketball if exists, otherwise create default
        if 'basketball' in data:
            tactics.basketball = Basketball.from_dict(data['basketball'])
        else:
            tactics.basketball = Basketball()
        
        # Load stages if exists
        if 'stages' in data:
            tactics.stage_manager = StageManager.from_dict(data['stages'])
        else:
            tactics.stage_manager = StageManager()
            
        return tactics
    
    def save_to_file(self, filename: str):
        """Save tactics to JSON file"""
        with open(filename, 'w') as f:
            json.dump(self.to_dict(), f, indent=2)
            
    @staticmethod
    def load_from_file(filename: str) -> 'Tactics':
        """Load tactics from JSON file"""
        with open(filename, 'r') as f:
            data = json.load(f)
        return Tactics.from_dict(data)
