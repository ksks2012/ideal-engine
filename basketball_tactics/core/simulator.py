#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Simulation engine for playing out tactics"""

import random
from typing import List, Tuple
from .player import Player
from .tactics import Arrow


class SimulationStats:
    """Track simulation statistics"""
    
    def __init__(self):
        self.score_offense = 0
        self.score_defense = 0
        self.possessions = 0
        self.turnovers = 0
        self.shots_taken = 0
        self.shots_made = 0
        self.pace = 0.0  # Possessions per 48 minutes
        
    def reset(self):
        """Reset all statistics"""
        self.__init__()
        
    def calculate_pace(self, time_elapsed: float):
        """Calculate pace (possessions per 48 minutes)"""
        if time_elapsed > 0:
            self.pace = (self.possessions / time_elapsed) * (48 * 60)
        else:
            self.pace = 0.0


class Simulator:
    """Simulates basketball tactics execution"""
    
    def __init__(self, players: List[Player]):
        """
        Initialize simulator
        
        Args:
            players: List of players in the simulation
        """
        self.players = players
        self.stats = SimulationStats()
        self.running = False
        self.current_step = 0
        self.max_steps = 100
        self.time_elapsed = 0.0  # Simulated time in seconds
        
        # Animation state
        self.player_targets: dict = {}  # player_id -> (target_x, target_y)
        self.animation_speed = 2.0  # Pixels per frame
        
    def start(self):
        """Start the simulation"""
        self.running = True
        self.current_step = 0
        
    def stop(self):
        """Stop the simulation"""
        self.running = False
        
    def reset(self):
        """Reset simulation state"""
        self.current_step = 0
        self.time_elapsed = 0.0
        self.stats.reset()
        self.player_targets.clear()
        
    def execute_arrows(self, arrows: List[Arrow]):
        """
        Set up player movement targets based on arrows
        
        Args:
            arrows: List of arrows to execute
        """
        self.player_targets.clear()
        for arrow in arrows:
            if arrow.player_id is not None and arrow.arrow_type == 'move':
                self.player_targets[arrow.player_id] = arrow.end
                
    def update(self, delta_time: float = 0.016) -> bool:
        """
        Update simulation state
        
        Args:
            delta_time: Time step in seconds (default ~60fps)
            
        Returns:
            True if simulation is still running, False if completed
        """
        if not self.running:
            return False
            
        self.time_elapsed += delta_time
        self.current_step += 1
        
        # Move players toward their targets
        for player in self.players:
            if player.id in self.player_targets:
                target_x, target_y = self.player_targets[player.id]
                
                # Calculate direction
                dx = target_x - player.x
                dy = target_y - player.y
                distance = (dx**2 + dy**2) ** 0.5
                
                if distance > self.animation_speed:
                    # Move toward target
                    speed_factor = player.attributes.get('Speed', 70) / 70.0
                    move_speed = self.animation_speed * speed_factor
                    
                    player.x += (dx / distance) * move_speed
                    player.y += (dy / distance) * move_speed
                else:
                    # Reached target
                    player.x = target_x
                    player.y = target_y
                    del self.player_targets[player.id]
        
        # Check if simulation should end
        if self.current_step >= self.max_steps or len(self.player_targets) == 0:
            self.running = False
            return False
            
        return True
    
    def simulate_shot(self, player: Player, shot_type: str = '2PT') -> bool:
        """
        Simulate a shot attempt
        
        Args:
            player: Player taking the shot
            shot_type: '2PT' or '3PT'
            
        Returns:
            True if shot made, False if missed
        """
        self.stats.shots_taken += 1
        
        base_probability = 0.45 if shot_type == '2PT' else 0.35
        modifier = player.get_shooting_modifier(shot_type)
        
        probability = base_probability + modifier
        probability = max(0.0, min(1.0, probability))  # Clamp to [0, 1]
        
        made = random.random() < probability
        
        if made:
            self.stats.shots_made += 1
            points = 2 if shot_type == '2PT' else 3
            self.stats.score_offense += points
            
        return made
    
    def simulate_turnover(self, player: Player) -> bool:
        """
        Simulate potential turnover
        
        Args:
            player: Player with possession
            
        Returns:
            True if turnover occurred
        """
        base_turnover_rate = 0.15
        ball_handling = player.attributes.get('Dribble', 70)
        
        # Better ball handling reduces turnover rate
        modifier = -(ball_handling - 70) / 200.0
        turnover_probability = base_turnover_rate + modifier
        turnover_probability = max(0.0, min(0.3, turnover_probability))
        
        if random.random() < turnover_probability:
            self.stats.turnovers += 1
            return True
            
        return False
    
    def next_possession(self):
        """Advance to next possession"""
        self.stats.possessions += 1
        self.stats.calculate_pace(self.time_elapsed)
