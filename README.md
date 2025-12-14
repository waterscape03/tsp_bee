# Bee Algorithm for TSP with Crazyflie Drone

A complete implementation of the Bee Colony Optimization algorithm for solving the 3D Traveling Salesman Problem, with visualization and deployment to a Webots Crazyflie quadcopter drone simulation.

## Project Structure

```
tsp/
├── src/
│   ├── bee_algorithm.py      # Bee Colony Optimization implementation
│   ├── tsp_solver.py          # 3D city generation on grid
│   ├── visualization.py       # Matplotlib 3D plotting
│   └── main.py                # Main orchestrator script
├── worlds/
│   └── tsp_crazyflie.wbt      # Webots world file
├── controllers/
│   └── crazyflie_tsp/
│       ├── crazyflie_tsp.py   # Drone flight controller
│       └── waypoints.json     # Generated waypoints (after Stage 1)
├── config/
│   └── params.yaml            # Configuration parameters
├── output/                    # Generated plots (created by Stage 1)
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Features

- **Bee Colony Optimization**: Implemented with employed bees (local search), onlooker bees (probabilistic selection), and scout bees (exploration)
- **3D TSP**: Cities placed on a 4x4 grid with varying altitudes (1-3m)
- **Closed-loop tour**: Drone returns to starting position
- **High-accuracy navigation**: Conservative PID control with tight waypoint thresholds
- **Comprehensive visualization**: 3D tour plots and convergence graphs
- **Error handling**: Immediate landing if waypoints are missing or malformed

## Algorithm Parameters

- **Colony size**: 40 bees
- **Iterations**: 100
- **Cities**: 10-15 randomly placed on grid
- **Grid spacing**: 2.5m with ±0.3m random jitter
- **Altitude range**: 1.0-3.0m (uniform random)

## Two-Stage Workflow

### Stage 1: Python Simulation & Optimization

Run the Bee Algorithm to optimize the TSP tour and generate waypoints:

```bash
# Install dependencies
pip install -r requirements.txt

# Run optimization
python src/main.py

# Optional: specify random seed for reproducibility
python src/main.py --seed 42

# Optional: save plots without displaying
python src/main.py --no-plot
```

**Output:**
- `output/tsp_tour_3d.png` - 3D visualization of the optimized tour
- `output/convergence.png` - Algorithm convergence plot
- `output/tsp_combined.png` - Combined visualization
- `controllers/crazyflie_tsp/waypoints.json` - Waypoints for Webots

### Stage 2: Webots Simulation

Load the Webots world and watch the Crazyflie drone execute the optimized tour:

1. Open Webots
2. Open world file: `worlds/tsp_crazyflie.wbt`
3. Click the "Play" button to start simulation
4. The drone will automatically:
   - Navigate to each city in optimized order
   - Return to the starting position
   - Land safely

**Note**: The city markers in the Webots world have placeholder positions. For perfect alignment, you can manually update their positions in `tsp_crazyflie.wbt` to match the generated coordinates, or simply observe the drone's path.

## Configuration

Edit `config/params.yaml` to adjust:

### TSP Parameters
- `num_cities`: Number of cities (10-15)
- `grid_size`: Grid dimension (4 = 4x4 grid)
- `spacing`: Distance between grid points
- `altitude_range`: [min, max] altitude for cities

### Bee Algorithm
- `colony_size`: Number of bees (30-50)
- `max_iterations`: Optimization iterations (100-500)
- `limit`: Abandonment limit for scout bees

### Flight Control
- `target_velocity`: Flight speed (0.5-1.0 m/s)
- `waypoint_threshold`: Arrival distance (0.1-0.3m)
- PID gains for tuning control stability

## Flight Controller Details

The Crazyflie controller implements:

- **GPS-based navigation**: Uses GPS sensor for position feedback
- **PID control**: Separate controllers for altitude and horizontal position
- **Conservative tuning**: Low velocity and tight thresholds for accuracy
- **Error handling**: Immediate emergency landing if waypoints are missing
- **Closed-loop execution**: Visits all cities and returns to start

### Control Parameters
- **Target velocity**: 0.6 m/s (slow for precision)
- **Waypoint threshold**: 0.15m (tight tolerance)
- **Hover speed**: 380 rad/s (motor base speed)
- **Physics timestep**: 16ms (improved accuracy)

## Troubleshooting

### Stage 1 Issues

**Import errors:**
```bash
pip install --upgrade -r requirements.txt
```

**No plots displayed:**
- Use `--no-plot` flag and check `output/` directory
- Or ensure matplotlib backend is configured correctly

### Stage 2 Issues

**Waypoints not found error:**
- Ensure Stage 1 completed successfully
- Check that `controllers/crazyflie_tsp/waypoints.json` exists

**Drone unstable/oscillating:**
- Reduce PID gains in `config/params.yaml`
- Decrease `target_velocity` for more stability

**Drone not reaching waypoints:**
- Increase `waypoint_threshold` in `config/params.yaml`
- Check that city markers match generated coordinates

## Example Output

```
[1/4] Generating cities...
Generated 12 cities on 4x4 grid
X range: [0.12, 7.38]
Y range: [0.25, 7.42]
Z range: [1.15, 2.89]

[2/4] Running Bee Algorithm optimization...
Initial best distance: 35.2418
Iteration 10/100: Best distance = 28.3421
Iteration 20/100: Best distance = 26.1234
...
Iteration 100/100: Best distance = 24.5632

Optimization complete!
Final best distance: 24.5632

[3/4] Creating visualizations...
3D tour plot saved to: output/tsp_tour_3d.png
Convergence plot saved to: output/convergence.png
Combined plot saved to: output/tsp_combined.png

[4/4] Exporting waypoints for Webots...
Waypoints exported to: controllers/crazyflie_tsp/waypoints.json
Total waypoints (including return): 13

OPTIMIZATION COMPLETE - SUMMARY
Number of cities: 12
Colony size: 40 bees
Iterations: 100
Best tour distance: 24.5632 meters
```

## Algorithm Details

### Bee Colony Optimization Phases

1. **Employed Bee Phase**
   - Each bee performs local search on its solution
   - Uses 2-opt swap for neighborhood exploration
   - Greedy selection: accept if fitness improves

2. **Onlooker Bee Phase**
   - Selects solutions probabilistically based on fitness
   - Better solutions have higher selection probability
   - Performs local search on selected solutions

3. **Scout Bee Phase**
   - Abandons solutions that haven't improved after `limit` trials
   - Generates new random tours (exploration)
   - Prevents premature convergence

### 2-Opt Local Search

The algorithm uses 2-opt swaps to improve tours:
- Select two edges in the tour
- Reverse the segment between them
- Accept if total distance decreases

## Requirements

- Python 3.7+
- NumPy
- Matplotlib
- PyYAML
- Webots R2025a or later

## License

This project is provided as-is for educational purposes.

## References

- Karaboga, D., & Gorkemli, B. (2014). "A quick artificial bee colony (qABC) algorithm and its performance on optimization problems"
- Crazyflie 2.X Quadcopter: https://www.bitcraze.io/
- Webots Robot Simulator: https://cyberbotics.com/

## Author

Created for robotics course at TUKE (Technical University of Košice)
