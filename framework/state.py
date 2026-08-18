#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""web_state.py — 跨模块共享可变状态（v155 阶段2）

被多个模块读写的面板状态集中于此（模块属性访问，跨模块同步）。
"""
_motion_mode = 1          # 运控模式 0=STOP 1=SERVO 2=PLANNING（面板级）
_nav_mode = 1             # 面板级导航模式（SDK 无查询接口，以面板状态为准，初始手动）

_chassis_target = [0.0, 0.0]   # 底盘目标速度（move 域写入，主文件/API 读取）
_chassis_actual = [0.0, 0.0]   # 底盘实际速度（move 域线程更新）
