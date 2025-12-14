"""
TSP Problem Definition and City Generation
Generates 3D city coordinates on a grid with varying altitudes
"""

import numpy as np
from typing import Tuple


class TSPSolver:
    """Traveling Salesman Problem setup with 3D city generation"""
    
    def __init__(self, num_cities: int = 12, grid_size: int = 4, 
                 spacing: float = 2.5, altitude_range: Tuple[float, float] = (1.0, 3.0),
                 xy_jitter: float = 0.3, seed: int = None):
        """
        Initialize TSP solver with city generation parameters
        
        Args:
            num_cities: Number of cities to generate (10-15 recommended)
            grid_size: Grid dimensions (e.g., 4 for 4x4 grid)
            spacing: Distance between grid points in meters
            altitude_range: (min, max) altitude in meters
            xy_jitter: Random offset in x,y directions (meters)
            seed: Random seed for reproducibility
        """
        self.num_cities = num_cities
        self.grid_size = grid_size
        self.spacing = spacing
        self.altitude_range = altitude_range
        self.xy_jitter = xy_jitter
        self.seed = seed
        
        if seed is not None:
            np.random.seed(seed)
        
        self.cities = None
        
    def generate_cities(self) -> np.ndarray:
        """
        Generate city coordinates on a grid with random altitude variation
        
        Returns:
            Array of shape (num_cities, 3) with [x, y, z] coordinates
        """
        cities = []
        
        # Generate grid positions
        max_grid_positions = self.grid_size * self.grid_size
        
        if self.num_cities > max_grid_positions:
            raise ValueError(f"Cannot place {self.num_cities} cities on a "
                           f"{self.grid_size}x{self.grid_size} grid")
        
        # Create all possible grid positions
        grid_positions = []
        for i in range(self.grid_size):
            for j in range(self.grid_size):
                x = i * self.spacing
                y = j * self.spacing
                grid_positions.append([x, y])
        
        # Randomly select positions for cities
        selected_indices = np.random.choice(
            len(grid_positions), 
            size=self.num_cities, 
            replace=False
        )
        
        # Create cities with jitter and random altitude
        for idx in selected_indices:
            base_x, base_y = grid_positions[idx]
            
            # Add random jitter to x, y
            x = base_x + np.random.uniform(-self.xy_jitter, self.xy_jitter)
            y = base_y + np.random.uniform(-self.xy_jitter, self.xy_jitter)
            
            # Random altitude within range
            z = np.random.uniform(self.altitude_range[0], self.altitude_range[1])
            
            cities.append([x, y, z])
        
        self.cities = np.array(cities)
        
        print(f"Generated {self.num_cities} cities on {self.grid_size}x{self.grid_size} grid")
        print(f"X range: [{self.cities[:, 0].min():.2f}, {self.cities[:, 0].max():.2f}]")
        print(f"Y range: [{self.cities[:, 1].min():.2f}, {self.cities[:, 1].max():.2f}]")
        print(f"Z range: [{self.cities[:, 2].min():.2f}, {self.cities[:, 2].max():.2f}]")
        
        return self.cities
    
    def get_cities(self) -> np.ndarray:
        """
        Get generated cities
        
        Returns:
            Array of city coordinates
        """
        if self.cities is None:
            raise ValueError("Cities not generated. Call generate_cities() first.")
        return self.cities
    
    def get_city_bounds(self) -> Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float]]:
        """
        Get bounding box of all cities
        
        Returns:
            ((x_min, x_max), (y_min, y_max), (z_min, z_max))
        """
        if self.cities is None:
            raise ValueError("Cities not generated. Call generate_cities() first.")
        
        x_bounds = (self.cities[:, 0].min(), self.cities[:, 0].max())
        y_bounds = (self.cities[:, 1].min(), self.cities[:, 1].max())
        z_bounds = (self.cities[:, 2].min(), self.cities[:, 2].max())
        
        return x_bounds, y_bounds, z_bounds
