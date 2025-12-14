"""
Visualization for TSP solution and algorithm convergence
Creates 3D plots of cities, tour path, and convergence graphs
"""

import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from typing import List, Optional


class TSPVisualizer:
    """Visualization utilities for TSP solutions"""
    
    def __init__(self, cities: np.ndarray):
        """
        Initialize visualizer
        
        Args:
            cities: Array of city coordinates [[x1, y1, z1], ...]
        """
        self.cities = cities
        self.n_cities = len(cities)
    
    def plot_3d_tour(self, tour: List[int], distance: float, 
                     save_path: Optional[str] = None, show: bool = True):
        """
        Plot 3D visualization of cities and tour path
        
        Args:
            tour: List of city indices in visit order
            distance: Total tour distance
            save_path: Path to save figure (optional)
            show: Whether to display the plot
        """
        fig = plt.figure(figsize=(12, 8))
        ax = fig.add_subplot(111, projection='3d')
        
        # Plot cities as scatter points
        ax.scatter(self.cities[:, 0], 
                  self.cities[:, 1], 
                  self.cities[:, 2],
                  c='red', s=200, marker='o', 
                  edgecolors='black', linewidths=2,
                  label='Cities', alpha=0.8)
        
        # Add city labels
        for i in range(self.n_cities):
            ax.text(self.cities[i, 0], 
                   self.cities[i, 1], 
                   self.cities[i, 2] + 0.1,
                   str(i), fontsize=10, fontweight='bold')
        
        # Plot tour path
        tour_coords = self.cities[tour]
        
        # Add lines between consecutive cities
        for i in range(len(tour)):
            start = tour_coords[i]
            end = tour_coords[(i + 1) % len(tour)]  # Wrap to start
            
            ax.plot([start[0], end[0]], 
                   [start[1], end[1]], 
                   [start[2], end[2]],
                   'b-', linewidth=2, alpha=0.6)
        
        # Highlight start city
        start_city = self.cities[tour[0]]
        ax.scatter([start_city[0]], [start_city[1]], [start_city[2]],
                  c='green', s=300, marker='*', 
                  edgecolors='black', linewidths=2,
                  label='Start/End', zorder=5)
        
        # Labels and title
        ax.set_xlabel('X (meters)', fontsize=12)
        ax.set_ylabel('Y (meters)', fontsize=12)
        ax.set_zlabel('Z (meters)', fontsize=12)
        ax.set_title(f'3D TSP Tour - Total Distance: {distance:.2f}m', 
                    fontsize=14, fontweight='bold')
        ax.legend()
        
        # Set equal aspect ratio for better visualization
        max_range = np.array([
            self.cities[:, 0].max() - self.cities[:, 0].min(),
            self.cities[:, 1].max() - self.cities[:, 1].min(),
            self.cities[:, 2].max() - self.cities[:, 2].min()
        ]).max() / 2.0
        
        mid_x = (self.cities[:, 0].max() + self.cities[:, 0].min()) * 0.5
        mid_y = (self.cities[:, 1].max() + self.cities[:, 1].min()) * 0.5
        mid_z = (self.cities[:, 2].max() + self.cities[:, 2].min()) * 0.5
        
        ax.set_xlim(mid_x - max_range, mid_x + max_range)
        ax.set_ylim(mid_y - max_range, mid_y + max_range)
        ax.set_zlim(mid_z - max_range, mid_z + max_range)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"3D tour plot saved to: {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_convergence(self, convergence_history: List[float],
                        save_path: Optional[str] = None, show: bool = True):
        """
        Plot convergence history of the algorithm
        
        Args:
            convergence_history: List of best distances per iteration
            save_path: Path to save figure (optional)
            show: Whether to display the plot
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        iterations = range(len(convergence_history))
        
        ax.plot(iterations, convergence_history, 
               'b-', linewidth=2, label='Best Distance')
        ax.scatter([0], [convergence_history[0]], 
                  c='green', s=100, marker='o', 
                  label='Initial', zorder=5)
        ax.scatter([len(convergence_history)-1], [convergence_history[-1]], 
                  c='red', s=100, marker='*', 
                  label='Final', zorder=5)
        
        ax.set_xlabel('Iteration', fontsize=12)
        ax.set_ylabel('Best Distance (meters)', fontsize=12)
        ax.set_title('Bee Algorithm Convergence', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Add improvement percentage
        initial = convergence_history[0]
        final = convergence_history[-1]
        improvement = ((initial - final) / initial) * 100
        
        ax.text(0.98, 0.95, 
               f'Improvement: {improvement:.2f}%\n'
               f'Initial: {initial:.2f}m\n'
               f'Final: {final:.2f}m',
               transform=ax.transAxes,
               verticalalignment='top',
               horizontalalignment='right',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
               fontsize=10)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Convergence plot saved to: {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
    
    def plot_combined(self, tour: List[int], distance: float, 
                     convergence_history: List[float],
                     save_path: Optional[str] = None, show: bool = True):
        """
        Create combined figure with 3D tour and convergence plot
        
        Args:
            tour: List of city indices in visit order
            distance: Total tour distance
            convergence_history: List of best distances per iteration
            save_path: Path to save figure (optional)
            show: Whether to display the plot
        """
        fig = plt.figure(figsize=(16, 6))
        
        # 3D tour plot
        ax1 = fig.add_subplot(121, projection='3d')
        
        # Plot cities
        ax1.scatter(self.cities[:, 0], 
                   self.cities[:, 1], 
                   self.cities[:, 2],
                   c='red', s=150, marker='o', 
                   edgecolors='black', linewidths=2,
                   label='Cities', alpha=0.8)
        
        # Add city labels
        for i in range(self.n_cities):
            ax1.text(self.cities[i, 0], 
                    self.cities[i, 1], 
                    self.cities[i, 2] + 0.1,
                    str(i), fontsize=9)
        
        # Plot tour
        tour_coords = self.cities[tour]
        for i in range(len(tour)):
            start = tour_coords[i]
            end = tour_coords[(i + 1) % len(tour)]
            ax1.plot([start[0], end[0]], 
                    [start[1], end[1]], 
                    [start[2], end[2]],
                    'b-', linewidth=2, alpha=0.6)
        
        # Start city
        start_city = self.cities[tour[0]]
        ax1.scatter([start_city[0]], [start_city[1]], [start_city[2]],
                   c='green', s=250, marker='*', 
                   edgecolors='black', linewidths=2,
                   label='Start/End', zorder=5)
        
        ax1.set_xlabel('X (m)')
        ax1.set_ylabel('Y (m)')
        ax1.set_zlabel('Z (m)')
        ax1.set_title(f'3D TSP Tour\nDistance: {distance:.2f}m', fontweight='bold')
        ax1.legend()
        
        # Convergence plot
        ax2 = fig.add_subplot(122)
        
        iterations = range(len(convergence_history))
        ax2.plot(iterations, convergence_history, 
                'b-', linewidth=2, label='Best Distance')
        ax2.scatter([0], [convergence_history[0]], 
                   c='green', s=100, marker='o', label='Initial', zorder=5)
        ax2.scatter([len(convergence_history)-1], [convergence_history[-1]], 
                   c='red', s=100, marker='*', label='Final', zorder=5)
        
        ax2.set_xlabel('Iteration')
        ax2.set_ylabel('Best Distance (m)')
        ax2.set_title('Bee Algorithm Convergence', fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.legend()
        
        # Improvement stats
        initial = convergence_history[0]
        final = convergence_history[-1]
        improvement = ((initial - final) / initial) * 100
        
        ax2.text(0.98, 0.95, 
                f'Improvement: {improvement:.2f}%\n'
                f'Initial: {initial:.2f}m\n'
                f'Final: {final:.2f}m',
                transform=ax2.transAxes,
                verticalalignment='top',
                horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                fontsize=9)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"Combined plot saved to: {save_path}")
        
        if show:
            plt.show()
        else:
            plt.close()
