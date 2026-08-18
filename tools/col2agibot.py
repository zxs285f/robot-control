#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""col2agibot.py：web 采集数据 → AgiBot World 标准数据集目录
用法:
    python3 col2agibot.py               # 转换全部采集数据
    python3 col2agibot.py name1 name2   # 转换指定采集数据
输出: <web 同目录>/agibot_out/<name>/   （proprio_stats.h5 + cameras/ + meta_info.json）

说明（2026-08-18）：
- raw_joints.h5 结构已与 AgiBot World proprio_stats.h5 同构（state/action ×
  joint14/head2/waist2/left_effector/right_effector/robot/end，v154 起 action/vr 为真实 VR 手柄操作）
- cameras/ 目录重命名为官方风格（head→head_color 等）
- meta_info.json 补充官方字段（robot_type/task_mode 等）
"""
import os
import sys
import json
import shutil

COLLECT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'collections')
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'agibot_out')

# web 相机名 → AgiBot World 官方风格名
CAM_MAP = {
    'head': 'head_color',
    'hand_left': 'hand_left',
    'hand_right': 'hand_right',
    'head_depth': 'head_depth',
}


def _fmt_size(b):
    for u in ('B', 'KB', 'MB', 'GB'):
        if b < 1024 or u == 'GB':
            return "%.1f%s" % (b, u)
        b /= 1024.0
    return "%.1fB" % b


def convert(name):
    src = os.path.join(COLLECT_DIR, name)
    if not os.path.isdir(src):
        return False, "采集不存在: " + name
    dst = os.path.join(OUT_DIR, name)
    if os.path.exists(dst):
        shutil.rmtree(dst)
    os.makedirs(dst)

    # 1. proprio_stats.h5（raw_joints.h5 已同构，复制重命名）
    rj = os.path.join(src, 'raw_joints.h5')
    n = 0
    if os.path.exists(rj):
        shutil.copy2(rj, os.path.join(dst, 'proprio_stats.h5'))
        try:
            import h5py
            with h5py.File(rj, 'r') as f:
                n = int(f['state/joint/position'].shape[0])
        except Exception as e:
            print("    [warn] h5 统计失败: %s" % e, file=sys.stderr)

    # 2. cameras/（复制帧 + 官方风格重命名）
    src_cam = os.path.join(src, 'cameras')
    cam_n = {}
    if os.path.isdir(src_cam):
        for cam in sorted(os.listdir(src_cam)):
            sc = os.path.join(src_cam, cam)
            if not os.path.isdir(sc):
                continue
            oc = os.path.join(dst, 'cameras', CAM_MAP.get(cam, cam))
            os.makedirs(oc, exist_ok=True)
            cnt = 0
            for f in sorted(os.listdir(sc)):
                shutil.copy2(os.path.join(sc, f), os.path.join(oc, f))
                cnt += 1
            cam_n[cam] = cnt

    # 3. meta_info.json（保留原字段 + 补官方字段）
    meta = {}
    mi = os.path.join(src, 'meta_info.json')
    if os.path.exists(mi):
        try:
            with open(mi, 'r') as fh:
                meta = json.load(fh)
        except Exception:
            pass
    meta.setdefault('robot_type', 'A2D')
    meta.setdefault('task_mode', 'web_collect')
    meta.setdefault('episode_id', 0)
    meta['converted_by'] = 'col2agibot'
    with open(os.path.join(dst, 'meta_info.json'), 'w') as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2)

    sz = sum(os.path.getsize(os.path.join(r, f))
             for r, _d, fs in os.walk(dst) for f in fs)
    cam_txt = ', '.join("%s=%d" % (k, v) for k, v in cam_n.items()) or '无相机'
    return True, "%s: %d 帧 · %s · 相机[%s] → %s" % (name, n, _fmt_size(sz), cam_txt, dst)


def main():
    names = sys.argv[1:] if len(sys.argv) > 1 else sorted(os.listdir(COLLECT_DIR))
    if not names:
        print("collections 目录为空或不存在: %s" % COLLECT_DIR)
        return
    os.makedirs(OUT_DIR, exist_ok=True)
    ok = 0
    for name in names:
        okk, msg = convert(name)
        print(("[OK] " if okk else "[SKIP] ") + msg)
        if okk:
            ok += 1
    print("完成：%d/%d（输出目录 %s）" % (ok, len(names), OUT_DIR))


if __name__ == '__main__':
    main()
