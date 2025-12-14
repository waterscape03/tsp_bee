"""
Crazyflie TSP Controller
Loads optimized waypoints from JSON and navigates through them using PID control
Implements error handling with immediate landing if waypoints are missing/malformed
"""

from controller import Robot, GPS, InertialUnit, Motor
import json
import os
import sys
import math


class CrazyflieController:
    """High-accuracy waypoint navigation for Crazyflie drone"""
    
    def __init__(self):
        """Initialize robot and sensors"""
        self.robot = Robot()
        self.timestep = int(self.robot.getBasicTimeStep())
        
        # Flight parameters (tuned for accuracy)
        self.target_velocity = 0.6  # m/s - slow for accuracy
        self.waypoint_threshold = 0.15  # m - tight threshold
        self.hover_motor_speed = 380.0  # rad/s
        self.takeoff_altitude = 0.3  # m above waypoint z
        
        # PID gains (conservative for stability)
        self.kp_xy = 5.0
        self.kd_xy = 8.0
        self.kp_z = 10.0
        self.kd_z = 5.0
        self.kp_yaw = 2.0
        
        # State tracking
        self.current_waypoint_idx = 0
        self.waypoints = []
        self.state = "INIT"  # INIT, TAKEOFF, NAVIGATE, LAND, ERROR
        self.last_position = [0, 0, 0]
        
        # Initialize sensors
        try:
            self.gps = self.robot.getDevice("gps")
            self.gps.enable(self.timestep)
            
            self.imu = self.robot.getDevice("inertial_unit")
            self.imu.enable(self.timestep)
            
            self.gyro = self.robot.getDevice("gyro")
            self.gyro.enable(self.timestep)
        except Exception as e:
            print(f"ERROR: Failed to initialize sensors: {e}")
            self.state = "ERROR"
            return
        
        # Initialize motors
        try:
            self.motor_names = ["m1_motor", "m2_motor", "m3_motor", "m4_motor"]
            self.motors = []
            for name in self.motor_names:
                motor = self.robot.getDevice(name)
                motor.setPosition(float('inf'))
                motor.setVelocity(0.0)
                self.motors.append(motor)
        except Exception as e:
            print(f"ERROR: Failed to initialize motors: {e}")
            self.state = "ERROR"
            return
        
        print("Crazyflie controller initialized successfully")
    
    def load_waypoints(self, filepath):
        """
        Load waypoints from JSON file with error handling
        
        Args:
            filepath: Path to waypoints.json
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            if not os.path.exists(filepath):
                print(f"ERROR: Waypoints file not found: {filepath}")
                print("Please run Stage 1 (python src/main.py) first to generate waypoints.")
                return False
            
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            # Validate data structure
            if 'waypoints' not in data:
                print("ERROR: Invalid waypoints file - missing 'waypoints' key")
                return False
            
            self.waypoints = data['waypoints']
            
            if len(self.waypoints) == 0:
                print("ERROR: No waypoints found in file")
                return False
            
            # Validate waypoint structure
            required_keys = ['id', 'x', 'y', 'z', 'order']
            for wp in self.waypoints:
                for key in required_keys:
                    if key not in wp:
                        print(f"ERROR: Waypoint missing required key: {key}")
                        return False
            
            # Sort by order
            self.waypoints.sort(key=lambda wp: wp['order'])
            
            print(f"Successfully loaded {len(self.waypoints)} waypoints")
            if 'metadata' in data:
                metadata = data['metadata']
                print(f"Tour distance: {metadata.get('total_distance', 'N/A'):.2f}m")
                print(f"Closed loop: {metadata.get('closed_loop', False)}")
            
            return True
            
        except json.JSONDecodeError as e:
            print(f"ERROR: Invalid JSON format: {e}")
            return False
        except Exception as e:
            print(f"ERROR: Failed to load waypoints: {e}")
            return False
    
    def get_position(self):
        """Get current GPS position"""
        gps_values = self.gps.getValues()
        return [gps_values[0], gps_values[1], gps_values[2]]
    
    def get_orientation(self):
        """Get current orientation (roll, pitch, yaw)"""
        return self.imu.getRollPitchYaw()
    
    def set_motor_speeds(self, m1, m2, m3, m4):
        """Set motor velocities"""
        self.motors[0].setVelocity(m1)
        self.motors[1].setVelocity(m2)
        self.motors[2].setVelocity(m3)
        self.motors[3].setVelocity(m4)
    
    def calculate_distance(self, pos1, pos2):
        """Calculate 3D Euclidean distance"""
        dx = pos2[0] - pos1[0]
        dy = pos2[1] - pos1[1]
        dz = pos2[2] - pos1[2]
        return math.sqrt(dx*dx + dy*dy + dz*dz)
    
    def pid_control(self, target_pos):
        """
        PID controller for waypoint navigation
        
        Args:
            target_pos: [x, y, z] target position
        """
        current_pos = self.get_position()
        roll, pitch, yaw = self.get_orientation()
        
        # Position errors
        error_x = target_pos[0] - current_pos[0]
        error_y = target_pos[1] - current_pos[1]
        error_z = target_pos[2] - current_pos[2]
        
        # Velocity (derivative)
        dt = self.timestep / 1000.0
        vel_x = (current_pos[0] - self.last_position[0]) / dt
        vel_y = (current_pos[1] - self.last_position[1]) / dt
        vel_z = (current_pos[2] - self.last_position[2]) / dt
        
        self.last_position = current_pos.copy()
        
        # PID for altitude
        altitude_control = self.kp_z * error_z - self.kd_z * vel_z
        
        # PID for horizontal position (transformed to body frame)
        # Simplified control - rotate errors to drone frame
        cos_yaw = math.cos(yaw)
        sin_yaw = math.sin(yaw)
        
        error_forward = error_x * cos_yaw + error_y * sin_yaw
        error_lateral = -error_x * sin_yaw + error_y * cos_yaw
        
        vel_forward = vel_x * cos_yaw + vel_y * sin_yaw
        vel_lateral = -vel_x * sin_yaw + vel_y * cos_yaw
        
        pitch_control = -(self.kp_xy * error_forward - self.kd_xy * vel_forward)
        roll_control = self.kp_xy * error_lateral - self.kd_xy * vel_lateral
        
        # Limit control outputs
        max_angle_rate = 1.0
        pitch_control = max(-max_angle_rate, min(max_angle_rate, pitch_control))
        roll_control = max(-max_angle_rate, min(max_angle_rate, roll_control))
        
        # Convert to motor speeds
        # Base speed + altitude + pitch/roll adjustments
        base_speed = self.hover_motor_speed + altitude_control
        
        m1_speed = base_speed - roll_control - pitch_control
        m2_speed = base_speed - roll_control + pitch_control
        m3_speed = base_speed + roll_control + pitch_control
        m4_speed = base_speed + roll_control - pitch_control
        
        # Safety limits
        max_speed = 600.0
        min_speed = 0.0
        
        m1_speed = max(min_speed, min(max_speed, m1_speed))
        m2_speed = max(min_speed, min(max_speed, m2_speed))
        m3_speed = max(min_speed, min(max_speed, m3_speed))
        m4_speed = max(min_speed, min(max_speed, m4_speed))
        
        self.set_motor_speeds(m1_speed, m2_speed, m3_speed, m4_speed)
    
    def land(self):
        """Execute landing sequence"""
        current_pos = self.get_position()
        
        # Gradually decrease altitude
        if current_pos[2] > 0.1:
            target = [current_pos[0], current_pos[1], 0.05]
            self.pid_control(target)
        else:
            # Stop motors
            self.set_motor_speeds(0, 0, 0, 0)
            return True
        
        return False
    
    def run(self):
        """Main control loop"""
        # Load waypoints
        controller_dir = os.path.dirname(os.path.abspath(__file__))
        waypoints_file = os.path.join(controller_dir, "waypoints.json")
        
        if not self.load_waypoints(waypoints_file):
            print("CRITICAL ERROR: Cannot load waypoints. Executing emergency landing.")
            self.state = "ERROR"
        
        print("\nStarting flight controller...")
        print(f"State: {self.state}")
        
        # Wait for GPS to initialize
        for _ in range(10):
            self.robot.step(self.timestep)
        
        self.last_position = self.get_position()
        
        if self.state == "INIT" and len(self.waypoints) > 0:
            self.state = "NAVIGATE"
            print(f"Beginning navigation through {len(self.waypoints)} waypoints")
        
        # Main loop
        while self.robot.step(self.timestep) != -1:
            
            if self.state == "ERROR":
                # Emergency landing
                if self.land():
                    print("Emergency landing complete. Shutting down.")
                    break
            
            elif self.state == "NAVIGATE":
                if self.current_waypoint_idx < len(self.waypoints):
                    # Get current target waypoint
                    wp = self.waypoints[self.current_waypoint_idx]
                    target_pos = [wp['x'], wp['y'], wp['z']]
                    
                    # Navigate to waypoint
                    current_pos = self.get_position()
                    distance = self.calculate_distance(current_pos, target_pos)
                    
                    if distance < self.waypoint_threshold:
                        print(f"Reached waypoint {self.current_waypoint_idx} "
                              f"(City {wp['id']}) at [{wp['x']:.2f}, {wp['y']:.2f}, {wp['z']:.2f}]")
                        self.current_waypoint_idx += 1
                        
                        if self.current_waypoint_idx >= len(self.waypoints):
                            print("\nAll waypoints reached! Landing...")
                            self.state = "LAND"
                    else:
                        self.pid_control(target_pos)
                
                else:
                    self.state = "LAND"
            
            elif self.state == "LAND":
                if self.land():
                    print("Landing complete. Mission successful!")
                    break


if __name__ == "__main__":
    controller = CrazyflieController()
    controller.run()
