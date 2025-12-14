"""
Bee Colony Optimization Algorithm for 3D TSP
Implements employed bees, onlooker bees, and scout bees phases
"""

import numpy as np
from typing import List, Tuple, Dict
import json
from datetime import datetime


class BeeAlgorithm:
    """Bee Colony Optimization for solving the Traveling Salesman Problem"""
    
    def __init__(self, cities: np.ndarray, colony_size: int = 40, 
                 max_iterations: int = 100, limit: int = 20):
        """
        Initialize the Bee Algorithm
        
        Args:
            cities: Array of city coordinates [[x1, y1, z1], [x2, y2, z2], ...]
            colony_size: Number of bees in the colony
            max_iterations: Maximum number of optimization iterations
            limit: Limit for abandonment (scout bee activation)
        """
        self.cities = cities
        self.n_cities = len(cities)
        self.colony_size = colony_size
        self.max_iterations = max_iterations
        self.limit = limit
        
        # Calculate distance matrix for closed-loop TSP
        self.distance_matrix = self._calculate_distance_matrix()
        
        # Initialize solutions (food sources)
        self.solutions = []
        self.fitness = []
        self.trial_counter = []
        
        # Best solution tracking
        self.best_solution = None
        self.best_fitness = float('-inf')
        self.best_distance = float('inf')
        
        # Convergence history
        self.convergence_history = []
        
    def _calculate_distance_matrix(self) -> np.ndarray:
        """Calculate 3D Euclidean distance matrix between all cities"""
        n = self.n_cities
        distances = np.zeros((n, n))
        
        for i in range(n):
            for j in range(i + 1, n):
                dist = np.linalg.norm(self.cities[i] - self.cities[j])
                distances[i, j] = dist
                distances[j, i] = dist
                
        return distances
    
    def _calculate_tour_distance(self, tour: List[int]) -> float:
        """
        Calculate total distance of a tour (closed loop)
        
        Args:
            tour: List of city indices representing the tour order
            
        Returns:
            Total distance including return to start
        """
        total_distance = 0.0
        
        for i in range(len(tour)):
            current_city = tour[i]
            next_city = tour[(i + 1) % len(tour)]  # Wrap around to start
            total_distance += self.distance_matrix[current_city, next_city]
            
        return total_distance
    
    def _calculate_fitness(self, distance: float) -> float:
        """
        Convert distance to fitness (higher is better)
        
        Args:
            distance: Tour distance
            
        Returns:
            Fitness value
        """
        return 1.0 / (distance + 1e-10)
    
    def _initialize_solutions(self):
        """Initialize random solutions for the colony"""
        self.solutions = []
        self.fitness = []
        self.trial_counter = []
        
        for _ in range(self.colony_size):
            # Create random tour (permutation of cities)
            tour = np.random.permutation(self.n_cities).tolist()
            distance = self._calculate_tour_distance(tour)
            fit = self._calculate_fitness(distance)
            
            self.solutions.append(tour)
            self.fitness.append(fit)
            self.trial_counter.append(0)
            
            # Track best solution
            if distance < self.best_distance:
                self.best_distance = distance
                self.best_fitness = fit
                self.best_solution = tour.copy()
    
    def _two_opt_swap(self, tour: List[int], i: int, j: int) -> List[int]:
        """
        Perform 2-opt swap on tour
        
        Args:
            tour: Current tour
            i, j: Swap indices
            
        Returns:
            New tour after 2-opt swap
        """
        new_tour = tour[:i] + tour[i:j+1][::-1] + tour[j+1:]
        return new_tour
    
    def _employed_bee_phase(self):
        """Employed bees exploit current solutions with local search"""
        for i in range(self.colony_size):
            # Perform 2-opt local search
            current_tour = self.solutions[i].copy()
            
            # Select random indices for 2-opt
            idx1, idx2 = sorted(np.random.choice(self.n_cities, 2, replace=False))
            
            if idx2 - idx1 > 1:  # Valid swap
                new_tour = self._two_opt_swap(current_tour, idx1, idx2)
                new_distance = self._calculate_tour_distance(new_tour)
                new_fitness = self._calculate_fitness(new_distance)
                
                # Greedy selection
                if new_fitness > self.fitness[i]:
                    self.solutions[i] = new_tour
                    self.fitness[i] = new_fitness
                    self.trial_counter[i] = 0
                    
                    # Update global best
                    if new_distance < self.best_distance:
                        self.best_distance = new_distance
                        self.best_fitness = new_fitness
                        self.best_solution = new_tour.copy()
                else:
                    self.trial_counter[i] += 1
    
    def _onlooker_bee_phase(self):
        """Onlooker bees select and improve solutions based on fitness probability"""
        # Calculate selection probabilities
        fitness_sum = sum(self.fitness)
        probabilities = [f / fitness_sum for f in self.fitness]
        
        for _ in range(self.colony_size):
            # Select solution based on fitness probability
            selected_idx = np.random.choice(self.colony_size, p=probabilities)
            current_tour = self.solutions[selected_idx].copy()
            
            # Perform local search
            idx1, idx2 = sorted(np.random.choice(self.n_cities, 2, replace=False))
            
            if idx2 - idx1 > 1:
                new_tour = self._two_opt_swap(current_tour, idx1, idx2)
                new_distance = self._calculate_tour_distance(new_tour)
                new_fitness = self._calculate_fitness(new_distance)
                
                # Greedy selection
                if new_fitness > self.fitness[selected_idx]:
                    self.solutions[selected_idx] = new_tour
                    self.fitness[selected_idx] = new_fitness
                    self.trial_counter[selected_idx] = 0
                    
                    # Update global best
                    if new_distance < self.best_distance:
                        self.best_distance = new_distance
                        self.best_fitness = new_fitness
                        self.best_solution = new_tour.copy()
                else:
                    self.trial_counter[selected_idx] += 1
    
    def _scout_bee_phase(self):
        """Scout bees replace abandoned solutions with random exploration"""
        for i in range(self.colony_size):
            if self.trial_counter[i] >= self.limit:
                # Abandon solution and generate new random tour
                new_tour = np.random.permutation(self.n_cities).tolist()
                new_distance = self._calculate_tour_distance(new_tour)
                new_fitness = self._calculate_fitness(new_distance)
                
                self.solutions[i] = new_tour
                self.fitness[i] = new_fitness
                self.trial_counter[i] = 0
                
                # Check if new solution is better
                if new_distance < self.best_distance:
                    self.best_distance = new_distance
                    self.best_fitness = new_fitness
                    self.best_solution = new_tour.copy()
    
    def optimize(self) -> Tuple[List[int], float]:
        """
        Run the Bee Algorithm optimization
        
        Returns:
            best_tour: Best tour found
            best_distance: Distance of best tour
        """
        # Initialize colony
        self._initialize_solutions()
        self.convergence_history.append(self.best_distance)
        
        print(f"Initial best distance: {self.best_distance:.4f}")
        
        # Main optimization loop
        for iteration in range(self.max_iterations):
            # Three phases of Bee Algorithm
            self._employed_bee_phase()
            self._onlooker_bee_phase()
            self._scout_bee_phase()
            
            # Record convergence
            self.convergence_history.append(self.best_distance)
            
            if (iteration + 1) % 10 == 0:
                print(f"Iteration {iteration + 1}/{self.max_iterations}: "
                      f"Best distance = {self.best_distance:.4f}")
        
        print(f"\nOptimization complete!")
        print(f"Final best distance: {self.best_distance:.4f}")
        
        return self.best_solution, self.best_distance
    
    def export_to_json(self, output_path: str):
        """
        Export optimized tour to JSON format for Webots controller
        
        Args:
            output_path: Path to save JSON file
        """
        if self.best_solution is None:
            raise ValueError("No solution found. Run optimize() first.")
        
        # Create waypoints with coordinates
        waypoints = []
        for order, city_idx in enumerate(self.best_solution):
            waypoint = {
                "id": int(city_idx),
                "x": float(self.cities[city_idx][0]),
                "y": float(self.cities[city_idx][1]),
                "z": float(self.cities[city_idx][2]),
                "order": order
            }
            waypoints.append(waypoint)
        
        # Add return to start (close the loop)
        first_city_idx = self.best_solution[0]
        waypoints.append({
            "id": int(first_city_idx),
            "x": float(self.cities[first_city_idx][0]),
            "y": float(self.cities[first_city_idx][1]),
            "z": float(self.cities[first_city_idx][2]),
            "order": len(self.best_solution)
        })
        
        # Create metadata
        metadata = {
            "total_distance": float(self.best_distance),
            "num_cities": self.n_cities,
            "colony_size": self.colony_size,
            "iterations": self.max_iterations,
            "convergence_history": [float(d) for d in self.convergence_history],
            "closed_loop": True,
            "timestamp": datetime.now().isoformat()
        }
        
        # Complete data structure
        data = {
            "waypoints": waypoints,
            "metadata": metadata
        }
        
        # Write to file
        with open(output_path, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"\nWaypoints exported to: {output_path}")
        print(f"Total waypoints (including return): {len(waypoints)}")
