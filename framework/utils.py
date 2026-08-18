#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""framework/utils.py — 通用数值与几何工具（纯函数，零外部依赖，跨机器人复用）

从具体项目提取的通用部分：数值容错 / 限幅 / 旋转矩阵 / 四元数-欧拉转换。
机器人特定参数（URDF 路径、关节限位、FK 模型常量）不属于本文件——由接入方在适配层提供。
"""
import math


def clamp(v, lo, hi):
    """数值限幅"""
    return max(lo, min(hi, v))


def safe_num(v, default=0.0):
    """安全转 float：NaN/Inf/异常 → default"""
    try:
        x = float(v)
        if x != x or x in (float('inf'), float('-inf')):
            return default
        return x
    except Exception:
        return default


# ========== 旋转工具 ==========
def mat_to_quat(R):
    """旋转矩阵 → 四元数（{qx,qy,qz,qw}）"""
    tr = R[0][0] + R[1][1] + R[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1.0) * 2
        w = 0.25 * s; x = (R[2][1] - R[1][2]) / s
        y = (R[0][2] - R[2][0]) / s; z = (R[1][0] - R[0][1]) / s
    elif R[0][0] > R[1][1] and R[0][0] > R[2][2]:
        s = math.sqrt(1.0 + R[0][0] - R[1][1] - R[2][2]) * 2
        w = (R[2][1] - R[1][2]) / s; x = 0.25 * s
        y = (R[0][1] + R[1][0]) / s; z = (R[0][2] + R[2][0]) / s
    elif R[1][1] > R[2][2]:
        s = math.sqrt(1.0 + R[1][1] - R[0][0] - R[2][2]) * 2
        w = (R[0][2] - R[2][0]) / s; x = (R[0][1] + R[1][0]) / s
        y = 0.25 * s; z = (R[1][2] + R[2][1]) / s
    else:
        s = math.sqrt(1.0 + R[2][2] - R[0][0] - R[1][1]) * 2
        w = (R[1][0] - R[0][1]) / s; x = (R[0][2] + R[2][0]) / s
        y = (R[1][2] + R[2][1]) / s; z = 0.25 * s
    return {"qx": x, "qy": y, "qz": z, "qw": w}


def quat_to_euler(q):
    """四元数 → 欧拉（XYZ 序）"""
    x, y, z, w = q['qx'], q['qy'], q['qz'], q['qw']
    t0 = 2.0 * (w * x + y * z); t1 = 1.0 - 2.0 * (x * x + y * y)
    rx = math.atan2(t0, t1)
    t2 = 2.0 * (w * y - z * x); t2 = max(-1.0, min(1.0, t2))
    ry = math.asin(t2)
    t3 = 2.0 * (w * z + x * y); t4 = 1.0 - 2.0 * (y * y + z * z)
    rz = math.atan2(t3, t4)
    return [rx, ry, rz]


def euler_to_q(rx, ry, rz):
    """欧拉（XYZ 序）→ 四元数"""
    cx, cy, cz = math.cos(rx / 2), math.cos(ry / 2), math.cos(rz / 2)
    sx, sy, sz = math.sin(rx / 2), math.sin(ry / 2), math.sin(rz / 2)
    return {"qx": sx * cy * cz - cx * sy * sz, "qy": cx * sy * cz + sx * cy * sz,
            "qz": cx * cy * sz - sx * sy * cz, "qw": cx * cy * cz + sx * sy * sz}


# ========== 通用 FK 计算器 ==========
def _rx(a):
    return [[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]


def _ry(a):
    return [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]


def _rz(a):
    return [[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]


def _m3(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def fk_forward(fixed_segments, joint_segments, joint_rads):
    """通用正运动学：链式 fixed(固定段) + joint(旋转段) → 末端位置 + 旋转矩阵

    参数（由接入方按机器人模型提供）：
      fixed_segments : [(xyz, rpy), ...]   固定变换段（base 到第一个关节）
      joint_segments : [(xyz, rpy, axis), ...]  关节段（axis: [1,0,0]=x, [0,1,0]=y, [0,0,1]=z）
      joint_rads     : 各关节当前弧度
    返回：([x,y,z], R3x3)
    """
    def rr(rpy):
        return _m3(_m3(_rz(rpy[2]), _ry(rpy[1])), _rx(rpy[0]))

    T = None
    t = [0, 0, 0]
    for xyz, rpy in fixed_segments:
        R = rr(rpy)
        if T is None:
            T = R
            t = list(xyz)
        else:
            t = [t[i] + sum(T[i][j] * xyz[j] for j in range(3)) for i in range(3)]
            T = _m3(T, R)
    pos = [0, 0, 0]
    Rtot = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    for i, (xyz, rpy, axis) in enumerate(joint_segments):
        th = joint_rads[i]
        R0 = rr(rpy)
        if axis[2]:
            Ra = _rz(th)
        elif axis[1]:
            Ra = _ry(th)
        else:
            Ra = _rx(th)
        pos = [pos[j] + sum(Rtot[j][k] * xyz[k] for k in range(3)) for j in range(3)]
        Rtot = _m3(Rtot, _m3(R0, Ra))
    pos_w = [t[i] + sum(T[i][j] * pos[j] for j in range(3)) for i in range(3)]
    R_w = _m3(T, Rtot)
    return pos_w, R_w
