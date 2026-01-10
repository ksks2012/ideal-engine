#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Stage management for multi-step tactics"""

import json
from typing import List, Dict
from copy import deepcopy


class Stage:
    """Represents a single stage/step in a tactics play"""
    
    def __init__(self, stage_number: int = 1, name: str = ""):
        """
        Initialize a stage
        
        Args:
            stage_number: Stage sequence number
            name: Stage name/description
        """
        self.stage_number = stage_number
        self.name = name or f"Stage {stage_number}"
        
        # Store positions and state for this stage
        self.player_positions: Dict[int, tuple] = {}  # player_id -> (x, y)
        self.basketball_position: tuple = (0, 0)
        self.basketball_held_by: int = None
        self.arrows: List = []  # Store arrow data for this stage
        
    def capture_state(self, players, basketball, arrows):
        """
        Capture current state of players, ball, and arrows
        
        Args:
            players: List of Player objects
            basketball: Basketball object
            arrows: List of Arrow objects
        """
        # Capture player positions
        self.player_positions.clear()
        for player in players:
            self.player_positions[player.id] = (player.x, player.y)
        
        # Capture basketball state
        self.basketball_position = (basketball.x, basketball.y)
        self.basketball_held_by = basketball.held_by_player_id
        
        # Capture arrows
        self.arrows = [arrow.to_dict() for arrow in arrows]
        
    def restore_state(self, players, basketball, arrows_list):
        """
        Restore state to players, ball, and arrows
        
        Args:
            players: List of Player objects
            basketball: Basketball object
            arrows_list: List to populate with Arrow objects
        """
        from .tactics import Arrow
        
        # Restore player positions
        for player in players:
            if player.id in self.player_positions:
                x, y = self.player_positions[player.id]
                player.set_position(x, y)
        
        # Restore basketball state
        basketball.x, basketball.y = self.basketball_position
        basketball.held_by_player_id = self.basketball_held_by
        
        # Restore arrows
        arrows_list.clear()
        for arrow_data in self.arrows:
            arrows_list.append(Arrow.from_dict(arrow_data))
            
    def to_dict(self) -> Dict:
        """Serialize stage to dictionary"""
        return {
            'stage_number': self.stage_number,
            'name': self.name,
            'player_positions': {str(k): list(v) for k, v in self.player_positions.items()},
            'basketball_position': list(self.basketball_position),
            'basketball_held_by': self.basketball_held_by,
            'arrows': self.arrows,
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'Stage':
        """Deserialize stage from dictionary"""
        stage = Stage(data['stage_number'], data.get('name', ''))
        stage.player_positions = {int(k): tuple(v) for k, v in data['player_positions'].items()}
        stage.basketball_position = tuple(data['basketball_position'])
        stage.basketball_held_by = data.get('basketball_held_by')
        stage.arrows = data.get('arrows', [])
        return stage


class StageManager:
    """Manages multiple stages in a tactics play"""
    
    def __init__(self):
        """Initialize stage manager"""
        self.stages: List[Stage] = []
        self.current_stage_index = 0
        
    def add_stage(self, stage: Stage):
        """Add a new stage"""
        self.stages.append(stage)
        
    def get_current_stage(self) -> Stage:
        """Get current active stage"""
        if 0 <= self.current_stage_index < len(self.stages):
            return self.stages[self.current_stage_index]
        return None
    
    def next_stage(self) -> bool:
        """Move to next stage"""
        if self.current_stage_index < len(self.stages) - 1:
            self.current_stage_index += 1
            return True
        return False
    
    def previous_stage(self) -> bool:
        """Move to previous stage"""
        if self.current_stage_index > 0:
            self.current_stage_index -= 1
            return True
        return False
    
    def create_new_stage(self, players, basketball, arrows) -> Stage:
        """
        Create a new stage from current state
        
        Args:
            players: List of Player objects
            basketball: Basketball object
            arrows: List of Arrow objects
            
        Returns:
            Newly created Stage
        """
        stage_number = len(self.stages) + 1
        stage = Stage(stage_number)
        stage.capture_state(players, basketball, arrows)
        self.add_stage(stage)
        self.current_stage_index = len(self.stages) - 1
        return stage
    
    def update_current_stage(self, players, basketball, arrows):
        """Update current stage with current state"""
        current_stage = self.get_current_stage()
        if current_stage:
            current_stage.capture_state(players, basketball, arrows)
            
    def delete_current_stage(self) -> bool:
        """Delete current stage"""
        if len(self.stages) > 0 and 0 <= self.current_stage_index < len(self.stages):
            self.stages.pop(self.current_stage_index)
            if self.current_stage_index >= len(self.stages) and self.current_stage_index > 0:
                self.current_stage_index -= 1
            return True
        return False
    
    def get_stage_count(self) -> int:
        """Get total number of stages"""
        return len(self.stages)
    
    def to_dict(self) -> Dict:
        """Serialize stage manager to dictionary"""
        return {
            'stages': [stage.to_dict() for stage in self.stages],
            'current_stage_index': self.current_stage_index,
        }
    
    @staticmethod
    def from_dict(data: Dict) -> 'StageManager':
        """Deserialize stage manager from dictionary"""
        manager = StageManager()
        manager.stages = [Stage.from_dict(s) for s in data.get('stages', [])]
        manager.current_stage_index = data.get('current_stage_index', 0)
        return manager
    
    def clear(self):
        """Clear all stages"""
        self.stages.clear()
        self.current_stage_index = 0
