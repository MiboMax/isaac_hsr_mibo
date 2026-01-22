# HSR Robot Simulation with Tactile Sensor

A simulation environment for the Toyota HSR (Human Support Robot) with contact sensors using NVIDIA Isaac Sim 4.5.

## Overview

This project provides USD (Universal Scene Description) files and demo scripts for simulating the Toyota HSR robot with tactile/contact sensors in Isaac Sim. The simulation includes a fully articulated HSR robot model with meshes, materials, and a sample task demonstrating robot control and object interaction.

## Features

- **Complete HSR Robot Model**: Full URDF and USD representation of Toyota HSR (HSRB4S model)
- **Contact Sensors**: Integrated tactile/contact sensor capabilities for robot interaction
- **Demo Task**: Sample implementation showing robot control, joint manipulation, and object grasping
- **Material Support**: Complete texture and material files for realistic visualization
- **Modular Design**: Easy-to-extend Python API for custom tasks

## Requirements

### System Requirements
- **OS**: Ubuntu 20.04
- **Isaac Sim**: Version 4.5
- **Python**: 3.10+ (bundled with Isaac Sim)

### Hardware Requirements
- NVIDIA GPU with RTX capabilities (recommended)
- Minimum 16GB RAM
- 20GB free disk space

## Installation

1. **Install Isaac Sim 4.5**
   
   Download and install from [NVIDIA Omniverse](https://developer.nvidia.com/isaac-sim)

2. **Clone this repository**
   ```bash
   git clone https://github.com/yourusername/isaac_hsr_mibo.git
   cd isaac_hsr_mibo
   ```

3. **Verify file structure**
   ```
   isaac_hsr_mibo/
   ├── robots/hsr/          # Robot meshes and URDF files
   ├── usd/                 # USD scene files
   ├── scripts/             # Python demo scripts
   └── README.md
   ```

## Quick Start

### Method 1: Using Isaac Sim GUI

1. Launch Isaac Sim 4.5

2. Open the USD file directly:
   ```
   File → Open → Navigate to usd/hsr_robot.usd
   ```

3. Press the Play button to start the simulation

### Method 2: Running the Demo Script

1. Open Isaac Sim and navigate to the Examples Browser

2. The HSR Task example should appear under "MyExamples" category

3. Click "Load" to load the demo, then click "Play" to run

### Method 3: Running via Command Line

```bash
# Navigate to Isaac Sim installation directory
cd ~/.local/share/ov/pkg/isaac-sim-4.5.0

# Run the demo script
./python.sh /path/to/isaac_hsr_mibo/scripts/hsr_task.py
```

## Project Structure

```
isaac_hsr_mibo/
│
├── robots/hsr/
│   ├── meshes/              # 3D meshes for all robot parts
│   │   ├── arm_v0/          # Arm components
│   │   ├── base_v2/         # Mobile base
│   │   ├── hand_v0/         # Gripper/hand
│   │   ├── head_v1/         # Head with sensors
│   │   ├── sensors/         # Camera and LIDAR
│   │   ├── torso_v0/        # Torso
│   │   └── wrist_v0/        # Wrist
│   └── urdf/
│       └── hsrb4s.urdf      # Robot URDF description
│
├── usd/
│   ├── hsr_robot.usd        # Main robot USD file
│   ├── cube_contact_sensor.usd  # Contact sensor demo object
│   └── hsrb4s/
│       └── materials/       # Texture files (PNG)
│
└── scripts/
    ├── hsr_task.py          # Main demo task implementation
    └── hsr_task_extension.py   # Isaac Sim extension wrapper
```

## Usage

### Basic Robot Control

The `HSRTask` class provides several control methods:

```python
from scripts.hsr_task import HSRTask

# Initialize task
task = HSRTask()

# Move joints to specific positions
joint_positions = np.array([...])  # Array of joint angles
task.move_joints(joint_positions)

# Get current joint positions
current_pos = task.get_joint_positions()

# Set joint velocities
velocities = np.array([...])
task.set_joint_velocities(velocities)

# Get cube position (for grasping tasks)
cube_pos = task.get_cube_position()
```

### Customizing the Task

Edit `scripts/hsr_task.py` to customize:

1. **USD File Path**: Update `self._usd_path` to point to your USD file
2. **Robot Prim Path**: Adjust `self._hsr_prim_path` based on your scene hierarchy
3. **Object Placement**: Modify cube position in `setup_scene()`

### Contact Sensor Usage

The contact sensor USD file (`cube_contact_sensor.usd`) demonstrates tactile sensing capabilities. You can:

- Attach sensors to robot links (gripper, palm, etc.)
- Read contact forces and locations
- Implement force-based control strategies
![示例图片](images/sensor_action_graph.png)

## API Reference

### HSRTask Class

**Key Methods:**

- `setup_scene()`: Initialize the simulation scene
- `move_joints(joint_positions)`: Command joint positions
- `set_joint_velocities(velocities)`: Command joint velocities
- `set_joint_efforts(efforts)`: Command joint torques
- `get_joint_positions()`: Read current joint positions
- `get_joint_velocities()`: Read current joint velocities
- `get_cube_position()`: Get target object position

## Troubleshooting

### Common Issues

**1. USD file not found**
- Verify the absolute path in `hsr_task.py` line 26
- Update `self._usd_path` to match your installation

**2. Materials not loading**
- Ensure `materials/` folder contains PNG files
- Check that USD references use relative paths

**3. Robot not moving**
- Check joint names with `get_joint_positions()`
- Verify articulation controller is initialized
- Ensure physics is running (Play button pressed)

**4. Import errors**
- Use Isaac Sim's bundled Python interpreter
- Don't use system Python for running scripts

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project contains materials from:
- NVIDIA Isaac Sim (proprietary license)
- Toyota HSR robot models (check Toyota's licensing terms)

Please ensure compliance with all applicable licenses before using in production.

## Acknowledgments

- NVIDIA Isaac Sim team for the simulation platform
- Toyota for the HSR robot design
- Contributors to this project

---

**Note**: This is a simulation environment for research and development purposes. Always test thoroughly before deploying on real hardware.
