"""
Main script to run the complete TSP Bee Algorithm pipeline
Stage 1: Generate cities, optimize tour, visualize, export to JSON
Stage 2: Load Webots world to execute the tour with Crazyflie drone
"""

import os
import yaml
import argparse
from tsp_solver import TSPSolver
from bee_algorithm import BeeAlgorithm
from visualization import TSPVisualizer


def load_config(config_path: str) -> dict:
    """Load configuration from YAML file"""
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    return config


def main():
    """Main execution pipeline"""
    parser = argparse.ArgumentParser(
        description='Bee Algorithm for 3D TSP - Stage 1: Python Simulation'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config/params.yaml',
        help='Path to configuration file'
    )
    parser.add_argument(
        '--seed',
        type=int,
        default=None,
        help='Random seed for reproducibility'
    )
    parser.add_argument(
        '--no-plot',
        action='store_true',
        help='Skip plot display (save only)'
    )
    
    args = parser.parse_args()
    
    # Get absolute path to project root
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    # Load configuration
    config_path = os.path.join(project_root, args.config)
    print(f"Loading configuration from: {config_path}")
    config = load_config(config_path)
    
    tsp_config = config['tsp']
    bee_config = config['bee_algorithm']
    output_config = config['output']
    
    print("\n" + "="*60)
    print("STAGE 1: BEE ALGORITHM TSP OPTIMIZATION")
    print("="*60)
    
    # Step 1: Generate cities
    print("\n[1/4] Generating cities...")
    tsp_solver = TSPSolver(
        num_cities=tsp_config['num_cities'],
        grid_size=tsp_config['grid_size'],
        spacing=tsp_config['spacing'],
        altitude_range=tuple(tsp_config['altitude_range']),
        xy_jitter=tsp_config['xy_jitter'],
        seed=args.seed
    )
    cities = tsp_solver.generate_cities()
    
    # Step 2: Run Bee Algorithm optimization
    print("\n[2/4] Running Bee Algorithm optimization...")
    bee_algo = BeeAlgorithm(
        cities=cities,
        colony_size=bee_config['colony_size'],
        max_iterations=bee_config['max_iterations'],
        limit=bee_config['limit']
    )
    best_tour, best_distance = bee_algo.optimize()
    
    # Step 3: Visualize results
    print("\n[3/4] Creating visualizations...")
    visualizer = TSPVisualizer(cities)
    
    # Create output directory if it doesn't exist
    output_dir = os.path.join(project_root, output_config.get('plot_dir', 'output'))
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate plots
    tour_plot_path = os.path.join(output_dir, 'tsp_tour_3d.png')
    convergence_plot_path = os.path.join(output_dir, 'convergence.png')
    combined_plot_path = os.path.join(output_dir, 'tsp_combined.png')
    
    show_plots = not args.no_plot
    
    visualizer.plot_3d_tour(
        best_tour, 
        best_distance,
        save_path=tour_plot_path,
        show=show_plots
    )
    
    visualizer.plot_convergence(
        bee_algo.convergence_history,
        save_path=convergence_plot_path,
        show=show_plots
    )
    
    visualizer.plot_combined(
        best_tour,
        best_distance,
        bee_algo.convergence_history,
        save_path=combined_plot_path,
        show=show_plots
    )
    
    # Step 4: Export waypoints to JSON for Webots
    print("\n[4/4] Exporting waypoints for Webots...")
    waypoints_path = os.path.join(
        project_root, 
        'controllers', 
        'crazyflie_tsp',
        'waypoints.json'
    )
    bee_algo.export_to_json(waypoints_path)
    
    # Summary
    print("\n" + "="*60)
    print("OPTIMIZATION COMPLETE - SUMMARY")
    print("="*60)
    print(f"Number of cities: {tsp_config['num_cities']}")
    print(f"Colony size: {bee_config['colony_size']} bees")
    print(f"Iterations: {bee_config['max_iterations']}")
    print(f"Best tour distance: {best_distance:.4f} meters")
    print(f"Tour order: {best_tour}")
    print(f"\nWaypoints exported to: {waypoints_path}")
    print(f"Plots saved to: {output_dir}")
    
    print("\n" + "="*60)
    print("STAGE 2: WEBOTS SIMULATION")
    print("="*60)
    print("Next steps:")
    print("1. Open Webots")
    print("2. Load world file: worlds/tsp_crazyflie.wbt")
    print("3. Run simulation to watch Crazyflie execute the optimized tour")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
