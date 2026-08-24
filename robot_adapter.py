#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""robot_adapter.py — 机器人适配层接口模板（无具体实现，不依赖任何 SDK）

适配新平台时：实现本接口（保持签名不变），其余框架（framework/ + 前端面板）即可复用。
推荐做法：新建 robot_<型号>.py 实现 RobotAdapter，并把机器人特定参数（关节限位/FK 模型/URDF 路径）放在同一文件。
"""
import time


class RobotAdapter:
    """机器人硬件接口（模板）

    属性（全局单例，接入方在 init() 中赋值）：
      rd   — 本体控制器（关节/传感器/运动指令）
      rc   — 运控控制器（模式切换/流式控制）
      slam — 导航/底盘定位
      cam  — 相机（多路 RGB/深度）
    """

    rd = None
    rc = None
    slam = None
    cam = None

    # ---------- 初始化 ----------
    @classmethod
    def init(cls):
        """连接并初始化机器人硬件（DDS/SDK/相机等）。
        示例：创建 rd/rc/slam/cam，切换到 SERVO 模式。失败时应置 None 并打印原因。"""
        raise NotImplementedError("接入方实现：连接机器人硬件")

    # ---------- 状态读取（保持这些签名） ----------
    @classmethod
    def get_joints(cls):
        """读取全部主动关节弧度（如双臂 14 关节 [l1..l7, r1..r7]）。失败返回 None。"""
        raise NotImplementedError

    @classmethod
    def get_force(cls):
        """读取末端六维力，返回 {"left": {"force": [fx,fy,fz,mx,my,mz], "coord": int},
        "right": {...}} 或 {"error": "..."}"""
        raise NotImplementedError

    @classmethod
    def get_pose(cls):
        """读取末端位姿（可选），返回 {"left": {...}, "right": {...}} 或 None"""
        return None

    @classmethod
    def get_battery(cls):
        """读取电量/电压（可选）"""
        return {"energy": None, "voltage": None}

    # ---------- 运动指令（接入方实现；供业务层调用） ----------
    @classmethod
    def move_joint(cls, side, jid, deg, dur, rel=False):
        """单关节运动。side: 'left'/'right'，jid: 1-7，deg: 目标角度，dur: 秒"""
        raise NotImplementedError

    @classmethod
    def move_joints(cls, side, positions, dur, confirm_large=False):
        """整臂 7 关节运动"""
        raise NotImplementedError

    @classmethod
    def move_head(cls, yaw, pitch, dur, rel=False):
        """头部运动（yaw/pitch 度）"""
        raise NotImplementedError

    @classmethod
    def move_waist(cls, pitch, lift, dur, rel=False):
        """腰部运动（pitch 度 + lift 米）"""
        raise NotImplementedError

    @classmethod
    def move_gripper(cls, left, right):
        """夹爪控制（0-1）"""
        raise NotImplementedError

    @classmethod
    def move_chassis(cls, linear, angular):
        """底盘速度控制（m/s, rad/s）"""
        raise NotImplementedError

    @classmethod
    def emergency_stop(cls):
        """急停（切断动力）"""
        raise NotImplementedError

    @classmethod
    def set_motion_mode(cls, mode):
        """运控模式：0=STOP 1=SERVO 2=PLANNING"""
        raise NotImplementedError

    @classmethod
    def get_camera_frame(cls, name):
        """取相机最新帧（RGB numpy 数组或 None）"""
        raise NotImplementedError


# ========== 建议的接入流程 ==========
# 1. 新建 robot_<型号>.py：
#      import robot_adapter
#      class MyRobot(robot_adapter.RobotAdapter):
#          @classmethod
#          def init(cls): ...        # 连接硬件
#          @classmethod
#          def get_joints(cls): ...  # 读关节
#          ... 其余按需实现
# 2. 业务层（web_apis_* 等）只调用 RobotAdapter 接口，不直接接触 SDK
# 3. 适配新平台 = 新增一个 robot_<型号>.py，业务层与前端零修改
