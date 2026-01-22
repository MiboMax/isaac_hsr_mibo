# Copyright (c) 2020-2024, NVIDIA CORPORATION. All rights reserved.
#
# NVIDIA CORPORATION and its licensors retain all intellectual property
# and proprietary rights in and to this software, related documentation
# and any modifications thereto. Any use, reproduction, disclosure or
# distribution of this software and related documentation without an express
# license agreement from NVIDIA CORPORATION is strictly prohibited.
#

from isaacsim.examples.interactive.base_sample import BaseSample
from isaacsim.core.api.robots import Robot
from isaacsim.core.api.objects import DynamicCuboid
from isaacsim.core.utils.types import ArticulationAction
import carb
import numpy as np
import os
import omni.usd


class HSRTask(BaseSample):
    def __init__(self) -> None:
        super().__init__()
        
        # ========== Configurable Path Parameters ==========
        # 1. HSR robot USD file path (use absolute path)
        self._usd_path = "/mnt/data/isaac_hsr/usd/hsrb4s/hsrb4s.usd"
        
        # 2. Robot prim path in the scene (after opening the stage, the path is determined by the USD internal structure)
        # You need to check the actual robot root path in Isaac Sim's Stage panel
        self._hsr_prim_path = "/hsrb"  # Could be /hsrb or /World/hsrb, needs confirmation
        
        # 3. Cube prim path
        self._cube_prim_path = "/World/Cube"
        
        # ========== Internal Variables ==========
        self._hsr_robot = None
        self._articulation_controller = None
        self._cube = None
        return

    def setup_scene(self):
        world = self.get_world()
        
        # Verify USD file exists
        if not os.path.exists(self._usd_path):
            carb.log_error(f"USD file not found: {self._usd_path}")
            return
        
        carb.log_info(f"Loading USD file: {self._usd_path}")
        
        # Use omni.usd to directly open the stage, so material paths are correctly resolved
        usd_context = omni.usd.get_context()
        success = usd_context.open_stage(self._usd_path)
        
        if success:
            carb.log_info(f"Successfully opened USD stage: {self._usd_path}")
            
            # Check materials directory
            usd_dir = os.path.dirname(self._usd_path)
            materials_dir = os.path.join(usd_dir, "materials")
            if os.path.exists(materials_dir):
                material_files = [f for f in os.listdir(materials_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
                carb.log_info(f"Materials directory found: {materials_dir}")
                carb.log_info(f"   Found {len(material_files)} texture files: {material_files}")
        else:
            carb.log_error(f"Failed to open USD stage: {self._usd_path}")
            return
        
        # Add robot to scene management
        # Note: After opening the stage, the robot is already in the scene, just need to wrap it with Robot
        self._hsr_robot = world.scene.add(
            Robot(
                prim_path=self._hsr_prim_path,
                name="hsr_robot",
            )
        )
        carb.log_info(f"HSR robot registered: {self._hsr_prim_path}")
        
        # Add a cube for testing grasping
        self._cube = world.scene.add(
            DynamicCuboid(
                prim_path=self._cube_prim_path,
                name="target_cube",
                position=np.array([0.6, 0.0, 0.5]),  # x: forward, y: left/right, z: height
                scale=np.array([0.04, 0.04, 0.04]),   # 4cm cube
                color=np.array([1.0, 0.2, 0.2]),      # red color
                mass=0.05,
            )
        )
        carb.log_info("Target cube added to scene")
        
        return

    async def setup_post_load(self):
        self._world = self.get_world()
        self._hsr_robot = self._world.scene.get_object("hsr_robot")
        self._cube = self._world.scene.get_object("target_cube")
        
        if self._hsr_robot is not None:
            # Get articulation controller
            self._articulation_controller = self._hsr_robot.get_articulation_controller()
            
            # Print robot information
            joint_names = self._hsr_robot.dof_names
            carb.log_info(f"HSR Robot DOF: {self._hsr_robot.num_dof}")
            carb.log_info("=== HSR Joint Names ===")
            for i, name in enumerate(joint_names):
                carb.log_info(f"  {i:02d}: {name}")
            
            # Find gripper joints (by keywords)
            gripper_joints = self._find_gripper_joints(joint_names)
            carb.log_info(f"Potential gripper joints: {gripper_joints}")
            
            carb.log_info("HSR Task loaded successfully")
        else:
            carb.log_error("Failed to get HSR robot from scene")
        
        return

    async def setup_pre_reset(self):
        return

    async def setup_post_reset(self):
        if self._hsr_robot is not None:
            # Get current joint positions
            current_positions = self._hsr_robot.get_joint_positions()
            carb.log_info(f"Current joint positions: {current_positions}")
        return

    def world_cleanup(self):
        self._hsr_robot = None
        self._articulation_controller = None
        self._cube = None
        return

    # ========== Helper Functions ==========
    
    def _find_gripper_joints(self, joint_names):
        """Find potential gripper joints"""
        keywords = ["gripper", "hand", "finger", "mimic"]
        hits = []
        for i, name in enumerate(joint_names):
            for kw in keywords:
                if kw.lower() in name.lower():
                    hits.append((i, name))
                    break
        return hits

    # ========== Robot Control Functions ==========
    
    def move_joints(self, joint_positions):
        """
        Move robot joints to specified positions
        
        Args:
            joint_positions: numpy array containing target positions for all joints (in radians)
        """
        if self._articulation_controller is not None:
            action = ArticulationAction(joint_positions=joint_positions)
            self._articulation_controller.apply_action(action)
        else:
            carb.log_warn("Articulation controller not initialized")
    
    def move_joints_smooth(self, target_positions, steps=180):
        """
        Smoothly move joints to target positions
        
        Args:
            target_positions: numpy array of target joint positions
            steps: number of interpolation steps
        """
        if self._hsr_robot is None or self._articulation_controller is None:
            carb.log_warn("Robot or controller not initialized")
            return
        
        current = np.array(self._hsr_robot.get_joint_positions())
        target = np.array(target_positions)
        
        if len(current) != len(target):
            carb.log_error(f"Joint number mismatch: current={len(current)}, target={len(target)}")
            return
        
        for i in range(steps):
            t = (i + 1) / steps
            interpolated = current * (1 - t) + target * t
            self.move_joints(interpolated)
            # This should be paired with physics steps, should be called in physics callback in actual use
    
    def set_joint_velocities(self, joint_velocities):
        """Set robot joint velocities"""
        if self._articulation_controller is not None:
            action = ArticulationAction(joint_velocities=joint_velocities)
            self._articulation_controller.apply_action(action)
        else:
            carb.log_warn("Articulation controller not initialized")
    
    def set_joint_efforts(self, joint_efforts):
        """Set robot joint efforts (torques)"""
        if self._articulation_controller is not None:
            action = ArticulationAction(joint_efforts=joint_efforts)
            self._articulation_controller.apply_action(action)
        else:
            carb.log_warn("Articulation controller not initialized")
    
    def get_joint_positions(self):
        """Get current joint positions"""
        if self._hsr_robot is not None:
            return self._hsr_robot.get_joint_positions()
        return None
    
    def get_joint_velocities(self):
        """Get current joint velocities"""
        if self._hsr_robot is not None:
            return self._hsr_robot.get_joint_velocities()
        return None
    
    def get_cube_position(self):
        """Get cube position"""
        if self._cube is not None:
            position, _ = self._cube.get_world_pose()
            return position
        return None
