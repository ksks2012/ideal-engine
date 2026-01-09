#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Player manager for loading player data and attributes"""

import json
from typing import Dict, List
from .player import Player


class PlayerManager:
    """Manages player data and attributes"""
    
    def __init__(self):
        """Initialize player manager"""
        self.players: Dict[int, Player] = {}
        self.next_id = 0
        
    def create_player(self, name: str, position: str,
                     attributes: Dict[str, float] = None) -> Player:
        """
        Create a new player
        
        Args:
            name: Player name
            position: Player position (PG, SG, SF, PF, C)
            attributes: Player attributes dictionary
            
        Returns:
            Created player instance
        """
        player = Player(self.next_id, name, position, attributes)
        self.players[self.next_id] = player
        self.next_id += 1
        return player
    
    def get_player(self, player_id: int) -> Player:
        """Get player by ID"""
        return self.players.get(player_id)
    
    def get_all_players(self) -> List[Player]:
        """Get all players"""
        return list(self.players.values())
    
    def load_from_json(self, filename: str):
        """
        Load players from JSON file
        
        Args:
            filename: Path to JSON file
        """
        with open(filename, 'r') as f:
            data = json.load(f)
            
        for player_data in data.get('players', []):
            player = Player.from_dict(player_data)
            self.players[player.id] = player
            self.next_id = max(self.next_id, player.id + 1)
            
    def save_to_json(self, filename: str):
        """
        Save players to JSON file
        
        Args:
            filename: Path to JSON file
        """
        data = {
            'players': [p.to_dict() for p in self.players.values()]
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
            
    def import_player_attributes(self, player_id: int,
                                attributes: Dict[str, float]):
        """
        Import/update player attributes from external data
        
        Args:
            player_id: Player ID
            attributes: Dictionary of attributes to update
        """
        player = self.get_player(player_id)
        if player:
            player.attributes.update(attributes)
