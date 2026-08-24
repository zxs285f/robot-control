#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""web_page.py — 前端面板资产（v155 模块化提取）

通用复用的浏览器 UI（INDEX_HTML：3D/操作/状态/检测/建图/遥控/轨迹/采集等页签 + 全部前端 JS）。
render_page(motion_mode, nav_mode, dev) 输出最终页面（占位符替换 + DEV 简化）。
本文件不依赖具体硬件。
"""

PAGE_HTML = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>智元 G1 机器人控制面板</title>
    <style>
        :root {
            /* ===== 主题变量（v105 换肤架构：改这里即可整体换主题） ===== */
            --bg: #0f1115;
            --card-a: rgba(31,35,44,0.92);
            --card-b: rgba(26,29,36,0.95);
            --card-border: #2a2f3a;
            --card-hi: rgba(255,255,255,0.05);
            --field: #242833;
            --border: #2a2f3a;
            --border2: #374151;
            --text: #e6e6e6;
            --text2: #9ca3af;
            --text3: #6b7280;
            --primary: #7c3aed;
            --primary-dk: #6d28d9;
            --primary-lt: #a78bfa;
            --primary-soft: rgba(124,58,237,0.2);
            --blue: #2563eb;
            --blue-dk: #1d4ed8;
            --danger: #dc2626;
            --danger-dk: #b91c1c;
            --danger-lt: #f87171;
            --ok: #059669;
            --ok-brd: #16a34a;
            --ok-lt: #86efac;
            --ok-bg: #14532d;
            --warn: #d97706;
            --info-bg: #1e3a5f;
            --info-lt: #93c5fd;
            --gray: #4b5563;
            --radius: 14px;
            --radius-sm: 8px;
            --shadow: 0 4px 24px rgba(0,0,0,0.25);
            /* ===== 字体体系（v106）：正文/标题/数字三档区分 ===== */
            --font-ui: system-ui, -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
            --font-display: system-ui, -apple-system, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
            --font-mono: ui-monospace, "SF Mono", "Cascadia Mono", Consolas, "Liberation Mono", monospace;
        }
        * { margin:0; padding:0; box-sizing:border-box; font-family:var(--font-ui); }
        body { background:radial-gradient(1200px 800px at 85% -10%, rgba(124,58,237,0.07), transparent 60%), var(--bg); color:var(--text); display:flex; min-height:100vh; }
        ::-webkit-scrollbar { width:10px; height:10px; }
        ::-webkit-scrollbar-track { background:var(--bg); }
        ::-webkit-scrollbar-thumb { background:#2f3440; border-radius:5px; }
        ::-webkit-scrollbar-thumb:hover { background:var(--border2); }
        .top-actions {
            position:fixed; top:0; left:72px; right:0; z-index:99;
            display:flex; justify-content:flex-end; align-items:center; gap:10px;
            padding:8px 18px; background:rgba(15,17,21,0.85); backdrop-filter:blur(10px); -webkit-backdrop-filter:blur(10px);
            border-bottom:1px solid var(--border); pointer-events:none;
        }
        .top-actions button { pointer-events:auto; }
        .battery-info { pointer-events:auto; background:var(--card-b); border:1px solid var(--border); border-radius:var(--radius-sm); padding:5px 12px; }
        .battery-info .low { color:var(--danger-lt); }
        .main { flex:1; margin-left:72px; padding:88px 18px 18px; overflow-y:auto; }
        .btn-estop-big {
            background:var(--danger); color:#fff; font-size:16px; font-weight:700;
            padding:14px 32px; border:none; border-radius:10px; cursor:pointer;
            animation:pulse 1.5s infinite; box-shadow:0 0 24px rgba(220,38,38,0.3);
            letter-spacing:1px;
        }
        .btn-estop-big:hover { background:var(--danger-dk); }
        .btn-reset-big {
            background:var(--blue); color:#fff; font-size:16px; font-weight:600;
            padding:14px 32px; border:none; border-radius:10px; cursor:pointer; transition:filter .2s, transform .1s;
        }
        .btn-reset-big:hover { background:var(--blue-dk); }
        .btn-reset-big:active { transform:translateY(1px); }
        .btn-status-big {
            background:var(--ok); color:#fff; font-size:15px; font-weight:600;
            padding:14px 24px; border:none; border-radius:10px; cursor:pointer;
            transition:background .2s;
        }
        .btn-status-big.err { background:var(--danger); }
        .btn-status-big:hover { filter:brightness(1.12); }
        @keyframes pulse { 0%,100% { box-shadow:0 0 0 0 rgba(220,38,38,0.6); } 50% { box-shadow:0 0 0 22px rgba(220,38,38,0); } }
        .sidebar {
            position:fixed; left:0; top:0; bottom:0; z-index:98;
            width:72px; background:var(--card-b); border-right:1px solid var(--border);
            display:flex; flex-direction:column; align-items:center; padding:10px 0; gap:4px; flex-shrink:0;
        }
        .sidebar .logo { font-family:var(--font-display); color:var(--primary-lt); font-size:18px; font-weight:800; margin-bottom:8px; letter-spacing:3px; text-shadow:0 0 12px rgba(124,58,237,0.45); }
        .sidebar button {
            width:60px; height:56px; border:none; border-radius:10px; background:transparent;
            color:var(--text3); font-size:13px; cursor:pointer; display:flex; flex-direction:column;
            align-items:center; justify-content:center; gap:3px; transition:all .2s;
        }
        .sidebar button:hover { background:var(--field); color:var(--text2); }
        .sidebar button.active { background:linear-gradient(135deg, rgba(124,58,237,0.28), rgba(124,58,237,0.12)); color:var(--primary-lt); box-shadow:inset 0 0 0 1px rgba(124,58,237,0.35); }
        .sidebar button .icon { font-size:22px; }

        .tab-content { display:none; }
        .tab-content.active { display:block; }
        .card { background:linear-gradient(180deg, var(--card-a), var(--card-b)); border-radius:var(--radius); padding:16px; border:1px solid var(--card-border); box-shadow:var(--shadow); margin-bottom:8px; }
        .view-row { display:grid; gap:10px; }
        .urdf-notice { background:var(--card-b); border:2px dashed var(--border2); border-radius:12px; padding:18px; text-align:center; color:var(--text3); font-size:14px; }
.hand-switch .hs-btn.on{ background:var(--primary); color:#fff !important; }
        .video-grid { display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; }
        .video-box { border-radius:var(--radius-sm); overflow:hidden; background:#000; cursor:pointer; position:relative; border:1px solid var(--ac,var(--border)); }
        .video-box .title { background:var(--field); padding:6px 10px; font-size:13px; color:var(--text2); text-align:center; border-bottom:1px solid var(--ac,var(--border)); }
        .video-box img { width:100%; aspect-ratio:4/3; object-fit:cover; display:block; }
        .video-box .zoom-hint { position:absolute; bottom:8px; right:8px; background:rgba(0,0,0,0.65); color:#fff; font-size:12px; padding:4px 10px; border-radius:4px; pointer-events:none; }

        .ctrl-grid { display:grid; grid-template-columns:2fr 1fr 1fr; gap:10px; }
        .ctrl-grid .ctrl-section.arm { grid-column:1; grid-row:1/3; }
        .ctrl-grid .ctrl-section.head { grid-column:2; grid-row:1; }
        .ctrl-grid .ctrl-section.waist { grid-column:3; grid-row:1; }
        .ctrl-grid .ctrl-section.gripper { grid-column:2; grid-row:2; }
        .ctrl-grid .ctrl-section.chassis { grid-column:3; grid-row:2; }
        .ctrl-grid .ctrl-section.nav { grid-column:1; grid-row:3; }
        .ctrl-grid .ctrl-section.ee { grid-column:2/-1; grid-row:3; }
        .ctrl-section h3 { font-family:var(--font-display); color:var(--ac,#8b5cf6); font-size:15px; font-weight:700; letter-spacing:0.5px; margin-bottom:6px; border-left:3px solid var(--ac,#8b5cf6); padding-left:8px; }
        .control-group { margin-bottom:6px; }
        label { display:block; margin-bottom:3px; font-size:12px; color:var(--text2); }
        input,select { width:100%; padding:6px 8px; border:1px solid var(--border2); border-radius:5px; background:var(--field); color:#fff; font-size:13px; outline:none; transition:border-color .15s, box-shadow .15s; }
        input:focus,select:focus { border-color:var(--primary); box-shadow:0 0 0 3px rgba(124,58,237,0.12); }
        .btn { width:100%; padding:8px 10px; border:none; border-radius:5px; background:linear-gradient(135deg, var(--primary), var(--primary-dk)); color:#fff; font-weight:600; cursor:pointer; font-size:13px; transition:filter .2s, transform .1s, box-shadow .2s; box-shadow:0 2px 8px rgba(124,58,237,0.22); }
        .btn:hover { filter:brightness(1.1); }
        .btn:active { transform:translateY(1px); box-shadow:0 1px 4px rgba(124,58,237,0.2); }
        .cls-chip { background:var(--field); border:1px solid var(--border2); color:var(--text2); padding:5px 12px; border-radius:14px; font-size:12px; cursor:grab; transition:all .15s; user-select:none; }
        .cls-chip:active { cursor:grabbing; }
        .cls-chip.dragging { opacity:0.5; }
        .cls-chip:hover { border-color:var(--ac,#f59e0b); color:var(--ac,#fbbf24); }
        .cls-chip.on { background:var(--ac,#f59e0b); border-color:var(--ac,#f59e0b); color:#fff; }
        .track-drop-active { border-color:var(--ac,#f59e0b) !important; box-shadow:0 0 0 3px rgba(245,158,11,0.25); }
        .card-tool-btn { background:var(--field); border:1px solid var(--border2); color:var(--text2); border-radius:6px; padding:3px 9px; font-size:11px; cursor:pointer; white-space:nowrap; transition:all .15s; }
        .card-tool-btn:hover { border-color:var(--ac,#8b5cf6); color:var(--ac,#8b5cf6); }
        .card-tool-select { background:var(--field); border:1px solid var(--border2); color:var(--text2); border-radius:6px; padding:3px 6px; font-size:11px; width:auto; }
        kbd { background:var(--field); border:1px solid var(--border2); border-bottom-width:2px; border-radius:3px; padding:1px 5px; font-family:var(--font-mono); font-size:10px; color:var(--text); }
        .drag-legend { position:absolute; right:10px; bottom:10px; background:rgba(10,12,16,0.82); border:1px solid var(--border2); border-radius:6px; padding:8px 10px; font-size:11px; color:var(--text2); line-height:1.9; pointer-events:none; user-select:none; }
        .inline-row { display:flex; gap:6px; }
        .inline-row .control-group { flex:1; }
        .mode-toggle { display:flex; gap:0; }
        .mode-toggle button { flex:1; padding:5px; border:1px solid var(--border2); background:var(--field); color:var(--text2); font-size:12px; cursor:pointer; transition:all .15s; }
        .mode-toggle button:first-child { border-radius:5px 0 0 5px; }
        .mode-toggle button:last-child { border-radius:0 5px 5px 0; }
        .mode-toggle button.active { background:var(--primary); color:#fff; border-color:var(--primary); }
        .mode-toggle button.active.mm0 { background:var(--danger); border-color:var(--danger); }
        .mode-toggle button.active.mm1 { background:var(--ok); border-color:var(--ok); }
        .mode-toggle button.active.mm2 { background:var(--warn); border-color:var(--warn); }
        .joint-grid { display:grid; grid-template-columns:repeat(8,1fr); gap:2px; margin-bottom:6px; }
        .joint-grid .control-group { margin-bottom:0; }
        .joint-grid label { font-size:9px; text-align:center; }
        .joint-grid input { padding:2px 2px; font-size:10px; text-align:center; font-family:var(--font-mono); }
        .divider { border-top:1px solid var(--border); margin:5px 0; }

        .status-grid { display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; }
        .status-item { background:var(--field); padding:10px 12px; border-radius:var(--radius-sm); border:1px solid var(--border); }
        .status-item .lbl { color:var(--text2); font-size:13px; }
        .status-item .val { font-family:var(--font-mono); font-size:15px; margin-top:6px; }
        .mono, #armCur, #waistCur, #waistCur2, #batteryTop { font-family:var(--font-mono); }

        .toast-container { position:fixed; top:16px; left:88px; z-index:200; display:flex; flex-direction:column; gap:8px; }
        .toast { padding:10px 16px; border-radius:6px; font-size:14px; animation:toastIn .3s ease; max-width:380px; word-break:break-word; box-shadow:var(--shadow); }
        .toast-info { background:var(--info-bg); color:var(--info-lt); border:1px solid var(--blue); }
        .toast-success { background:var(--ok-bg); color:var(--ok-lt); border:1px solid var(--ok-brd); }
        .toast-error { background:#450a0a; color:#fca5a5; border:1px solid var(--danger); }
        .toast-out { animation:toastOut .3s ease forwards; }
        @keyframes toastIn { from{opacity:0;transform:translateX(-16px);} to{opacity:1;transform:translateX(0);} }
        @keyframes toastOut { from{opacity:1;} to{opacity:0;transform:translateX(-16px);} }

        .modal-overlay { display:none; position:fixed; inset:0; z-index:300; background:rgba(0,0,0,0.92); justify-content:center; align-items:center; }
        .modal-overlay.active { display:flex; }
        .modal-overlay img { max-width:92vw; max-height:92vh; border-radius:10px; }
        .modal-overlay .close-btn { position:absolute; top:20px; right:28px; color:#fff; font-size:36px; cursor:pointer; background:none; border:none; }

        @media(max-width:1100px) {
            .op-top-grid { grid-template-columns:1fr !important; }
            .ctrl-grid { grid-template-columns:1fr 1fr; }
            .ctrl-grid .ctrl-section.arm { grid-column:1; grid-row:1/3; }
            .ctrl-grid .ctrl-section.nav { grid-column:1; grid-row:3; }
            .ctrl-grid .ctrl-section.ee { grid-column:2; grid-row:3; }
        }
        @media(max-width:800px) {
            .ctrl-grid { grid-template-columns:1fr; }
            .ctrl-grid .ctrl-section.arm { grid-column:1; grid-row:auto; }
            .ctrl-grid .ctrl-section.nav { grid-column:1; grid-row:auto; }
            .ctrl-grid .ctrl-section.ee { grid-column:1; grid-row:auto; }
            .status-grid { grid-template-columns:1fr 1fr; }
        }
        @media(max-width:600px) {
            .sidebar { width:56px; }
            .sidebar button { width:48px; height:48px; font-size:12px; }
            .sidebar button .icon { font-size:18px; }
            .video-grid { grid-template-columns:1fr; }
            .ctrl-grid { grid-template-columns:1fr; }
            .status-grid { grid-template-columns:1fr; }
        }
    </style>
</head>
<body>
    <script>
    // ===== Core functions — defined upfront, no stubs needed =====
    window._panelNavMode = /*__PANEL_NAVMODE__*/;
    function syncNavModeBtn(){
        var a1=document.getElementById('navMode1'),a2=document.getElementById('navMode2');
        var m=window._panelNavMode||1;
        if(a1)a1.classList.toggle('active',m==1);
        if(a2)a2.classList.toggle('active',m==2);
    }
    function switchTab(b,i){
        document.querySelectorAll('.sidebar button').forEach(function(x){x.classList.toggle('active',x==b);});
        document.querySelectorAll('.tab-content').forEach(function(x){x.classList.toggle('active',x.id==i);});
        if(i=='tab-view'){try{init3DView();}catch(e){}}
    }
    function openModal(s){document.getElementById('modalImg').src=s;document.getElementById('modalOverlay').classList.add('active');}
    function closeModal(){document.getElementById('modalOverlay').classList.remove('active');document.getElementById('modalImg').src='';}
    function toast(t,e){
        var c=document.getElementById('toastContainer');
        if(!c)return;
        var el=document.createElement('div');
        el.className='toast toast-'+(e||'info');
        el.textContent=t;
        c.appendChild(el);
        setTimeout(function(){el.classList.add('toast-out');setTimeout(function(){el.remove();},300);},3000);
    }
    </script>
    <div class="sidebar">
        <div class="logo">G1</div>
        <button class="active" onclick="switchTab(this,'tab-view')">
            <span class="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg></span>首页
        </button>
        <button onclick="switchTab(this,'tab-control')">
            <span class="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="4" y1="7" x2="20" y2="7"/><circle cx="9" cy="7" r="2.5"/><line x1="4" y1="17" x2="20" y2="17"/><circle cx="15" cy="17" r="2.5"/></svg></span>操作
        </button>
        <button onclick="switchTab(this,'tab-status')">
            <span class="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12h4l2-5 4 10 2-5h6"/></svg></span>状态
        </button>
        <button onclick="switchTab(this,'tab-detect')">
            <span class="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2"/><line x1="12" y1="1.5" x2="12" y2="5"/><line x1="12" y1="19" x2="12" y2="22.5"/><line x1="1.5" y1="12" x2="5" y2="12"/><line x1="19" y1="12" x2="22.5" y2="12"/></svg></span>检测
        </button>
        <button onclick="switchTab(this,'tab-mapping')">
            <span class="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14"/><path d="M15 6v14"/></svg></span>建图
        </button>
        <button onclick="switchTab(this,'tab-remote')">
            <span class="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="10" rx="5"/><line x1="7.5" y1="9.5" x2="7.5" y2="14.5"/><line x1="5" y1="12" x2="10" y2="12"/><circle cx="15.5" cy="11" r="0.6" fill="currentColor"/><circle cx="18" cy="13" r="0.6" fill="currentColor"/></svg></span>遥控
        </button>
        <button onclick="switchTab(this,'tab-traj')">
            <span class="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17c4-7 6 4 9-2 2.5-5 4-1 9-6"/><circle cx="3" cy="17" r="1.3"/><circle cx="12" cy="15" r="1.3"/><circle cx="21" cy="9" r="1.3"/></svg></span>轨迹
        </button>
        <button onclick="switchTab(this,'tab-collect')">
            <span class="icon"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.66 3.58 3 8 3s8-1.34 8-3V5"/><path d="M4 12c0 1.66 3.58 3 8 3s8-1.34 8-3"/></svg></span>采集
        </button>
    </div>
    <div class="top-actions">
        <div class="battery-info" id="batteryInfo" style="margin-right:auto;font-size:13px;color:#9ca3af;display:flex;align-items:center;gap:8px;pointer-events:auto">
            <span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="2" y="7" width="17" height="10" rx="2"/><line x1="22" y1="10" x2="22" y2="14"/></svg> <span id="batteryTop">--</span></span>
        </div>
        <button class="btn-status-big" id="wholeBodyBtn" onclick="wholeBodyDetail()">&#9679; 整机:--</button>
        <span id="wholeBodyDetail" style="font-size:11px;color:#9ca3af;background:#1a1d24;border:1px solid #2a2f3a;border-radius:6px;padding:6px 10px;max-width:430px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;pointer-events:auto">--</span>
        <button class="btn-status-big" id="rcPanelBtn" onclick="toggleRcPanel()" style="background:#4b5563" title="悬浮遥控：WASD 底盘 + 方向键头部">悬浮遥控</button>
        <button class="btn-status-big" id="colPanelBtn" onclick="toggleColPanel()" style="background:#4b5563" title="悬浮采集：任意页面开始/停止数据采集">悬浮采集</button>
        <button class="btn-estop-big" onclick="emergencyStop()">&#9632; 急停</button>
    </div>

<div class="main">
<div class="toast-container" id="toastContainer"></div>
<!-- v139 悬浮遥控面板（可拖动，任意页面可用：WASD 底盘 + 方向键头部） -->
<div id="rcPanel" style="display:none;position:fixed;right:16px;top:64px;width:300px;z-index:180;background:linear-gradient(160deg,#1d2130,#171a26);border:1px solid #2a2f3a;border-radius:12px;box-shadow:0 8px 30px rgba(0,0,0,0.5);overflow:hidden;user-select:none">
    <div id="rcPanelBar" style="display:flex;align-items:center;gap:8px;padding:8px 12px;background:rgba(124,58,237,0.12);cursor:move;font-size:13px;color:var(--ac,#a78bfa);font-weight:700;border-bottom:1px solid #2a2f3a">
        <span>悬浮遥控</span>
        <span style="font-size:10px;color:#6b7280;font-weight:400;flex:1">拖动标题栏移动</span>
        <button onclick="toggleRcPanel()" style="border:none;background:none;color:#f87171;font-size:16px;cursor:pointer">×</button>
    </div>
    <div style="padding:10px 12px;display:grid;gap:8px">
        <button class="btn rc-enable-btn" style="padding:9px;background:#4b5563;font-size:13px" onclick="rcToggleEnable()">未启用</button>
        <div style="background:#242833;border-radius:8px;padding:10px;font-size:12px;color:#e6e6e6;line-height:1.9;text-align:center">
            <div><b style="color:#34d399">W</b>/<b style="color:#f87171">S</b> 前后 &nbsp; <b style="color:#fbbf24">A</b>/<b style="color:#60a5fa">D</b> 转向</div>
            <div><b>←→</b> 头部左右 &nbsp; <b>↑↓</b> 头部俯仰 &nbsp; <b>空格</b> 急停</div>
        </div>
        <div style="display:flex;gap:6px">
            <div class="control-group" style="margin:0;flex:1"><label>线速</label><input type="range" id="rcLinP" min="5" max="80" value="20" step="5" style="width:100%;padding:0"></div>
            <div class="control-group" style="margin:0;flex:1"><label>角速</label><input type="range" id="rcAngP" min="5" max="150" value="40" step="5" style="width:100%;padding:0"></div>
        </div>
        <div style="display:flex;gap:6px">
            <button class="btn" style="flex:1;padding:7px;background:#4b5563;font-size:12px" onclick="rcStopChassis()">停止底盘</button>
            <button class="btn" style="flex:1;padding:7px;background:#dc2626;font-size:12px" onclick="motionStop()">急停</button>
        </div>
        <div id="rcStatusP" style="font-size:11px;color:#6b7280;text-align:center">未启用</div>
    </div>
</div>
<!-- v153 悬浮采集面板（可拖动，任意页面可用：开始/停止数据采集 + 实时状态） -->
<div id="colPanel" style="display:none;position:fixed;right:16px;top:64px;width:280px;z-index:180;background:linear-gradient(160deg,#1d2130,#171a26);border:1px solid #2a2f3a;border-radius:12px;box-shadow:0 8px 30px rgba(0,0,0,0.5);overflow:hidden;user-select:none">
    <div id="colPanelBar" style="display:flex;align-items:center;gap:8px;padding:8px 12px;background:rgba(34,211,238,0.12);cursor:move;font-size:13px;color:var(--ac,#22d3ee);font-weight:700;border-bottom:1px solid #2a2f3a">
        <span>悬浮采集</span>
        <span style="font-size:10px;color:#6b7280;font-weight:400;flex:1">拖动标题栏移动</span>
        <button onclick="toggleColPanel()" style="border:none;background:none;color:#f87171;font-size:16px;cursor:pointer">×</button>
    </div>
    <div style="padding:10px 12px;display:grid;gap:8px">
        <div style="display:flex;gap:6px;align-items:center">
            <input type="text" id="colPanelName" value="episode1" placeholder="数据名" style="flex:1;background:#242833;border:1px solid #2a2f3a;border-radius:6px;padding:6px 8px;color:#e6e6e6;font-size:12px;outline:none">
            <select id="colPanelFps" style="width:70px;background:#242833;border:1px solid #2a2f3a;border-radius:6px;padding:6px;color:#e6e6e6;font-size:12px;outline:none"><option value="10" selected>10Hz</option><option value="20">20Hz</option><option value="30">30Hz</option></select>
        </div>
        <div style="display:flex;gap:10px;flex-wrap:wrap;font-size:11px;color:#9ca3af">
            <label style="display:flex;align-items:center;gap:3px"><input type="checkbox" name="colCamP" value="head" checked style="vertical-align:middle"> 头部</label>
            <label style="display:flex;align-items:center;gap:3px"><input type="checkbox" name="colCamP" value="hand_left" checked style="vertical-align:middle"> 左手</label>
            <label style="display:flex;align-items:center;gap:3px"><input type="checkbox" name="colCamP" value="hand_right" checked style="vertical-align:middle"> 右手</label>
            <label style="display:flex;align-items:center;gap:3px"><input type="checkbox" name="colCamP" value="head_depth" style="vertical-align:middle"> 深度</label>
        </div>
        <div id="colPanelStatus" style="font-size:12px;color:#6b7280;text-align:center;min-height:18px">未录制</div>
        <div style="display:flex;gap:6px">
            <button class="btn" id="colPanelStartBtn" style="flex:1;padding:7px;background:#059669;font-size:12px" onclick="collectStart(true)">开始采集</button>
            <button class="btn" id="colPanelStopBtn" style="flex:1;padding:7px;background:#dc2626;font-size:12px" onclick="collectStop()" disabled>停止并保存</button>
        </div>
    </div>
</div>
<div class="modal-overlay" id="modalOverlay" onclick="closeModal()">
    <button class="close-btn" onclick="closeModal()">&times;</button>
    <img id="modalImg" src="" alt="enlarged">
</div>

    <div id="tab-view" class="tab-content active" style="--ac:#a78bfa">
    <div class="view-row" style="display:grid;grid-template-columns:1fr 1fr;gap:10px;">
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">3D 机器人姿态 <span style="font-size:10px;color:#6b7280;font-weight:400">实时 · 完整操作请到「操作」页</span></div>
            <div style="position:relative;">
                <div id="robot-view" style="width:100%;height:480px;border-radius:8px;overflow:hidden;background:#0a0c10;"></div>
                <div id="eeCoord" style="position:absolute;left:10px;bottom:34px;background:rgba(10,12,16,0.78);color:#60a5fa;font-size:11px;padding:3px 8px;border-radius:6px;border:1px solid #374151;pointer-events:none;user-select:none;">末端: --</div>
                <div id="dragInfo" style="position:absolute;left:10px;top:10px;background:rgba(10,12,16,0.78);color:#9ca3af;font-size:11px;padding:5px 10px;border-radius:6px;border:1px solid #374151;pointer-events:none;user-select:none;">3D 实时姿态</div>
                <div style="position:absolute;left:10px;bottom:10px;background:rgba(10,12,16,0.78);color:#9ca3af;font-size:11px;padding:5px 10px;border-radius:6px;border:1px solid #374151;pointer-events:none;user-select:none;">左键旋转 · 滚轮缩放 · Ctrl+左键平移 · 双击复位</div>
            </div>
        </div>
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">相机画面 <span style="font-size:10px;color:#6b7280;font-weight:400">实时</span></div>
            <div class="video-grid">
                <div class="video-box" onclick="openModal('/video/hand_left')">
                    <div class="title">左腕</div>
                    <img data-video="/video/hand_left" src="/video/hand_left" alt="hand_left">
                    <div class="zoom-hint">点击放大</div>
                </div>
                <div class="video-box" onclick="openModal('/video/head')">
                    <div class="title">头部</div>
                    <img data-video="/video/head" src="/video/head" alt="head">
                    <div class="zoom-hint">点击放大</div>
                </div>
                <div class="video-box" onclick="openModal('/video/hand_right')">
                    <div class="title">右腕</div>
                    <img data-video="/video/hand_right" src="/video/hand_right" alt="hand_right">
                    <div class="zoom-hint">点击放大</div>
                </div>
            </div>
            <div style="margin-top:12px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
                <button id="detectBtn" class="btn" style="flex:0;padding:8px 20px;width:auto;background:#4b5563;display:inline-flex;align-items:center;gap:8px;font-size:13px;white-space:nowrap" onclick="toggleDetect()">
                    <span id="detectIcon">○</span>
                    <span>检测: <span id="detectStatus">关</span></span>
                </button>
                <select id="detectCamSel" style="width:auto;padding:8px 10px;font-size:13px" onchange="setDetectCam()">
                    <option value="head">头部相机</option>
                    <option value="hand_left">左腕相机</option>
                    <option value="hand_right">右腕相机</option>
                </select>
                <span style="font-size:12px;color:#6b7280">YOLOv4-tiny</span>
            </div>
        </div>
    </div>
        <div class="card">
        <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">操作说明</div>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:10px;font-size:13px;color:#9ca3af;line-height:1.9">
            <div>
                <div style="color:#e6e6e6;font-weight:700;margin-bottom:4px">页面导航</div>
                <div><b style="color:var(--ac,#a78bfa)">首页</b>：3D 模型 + 三路相机 + 检测开关</div>
                <div><b style="color:var(--ac,#a78bfa)">操作</b>：运控模式 + 手臂/头部/腰部/夹爪/底盘/导航/末端控制</div>
                <div><b style="color:var(--ac,#a78bfa)">状态</b>：关节实时数据与六维力</div>
                <div><b style="color:var(--ac,#a78bfa)">检测</b>：YOLO 物体检测 + 视觉跟踪</div>
                <div><b style="color:var(--ac,#a78bfa)">建图</b>：SLAM 建图与地图管理</div>
            </div>
            <div>
                <div style="color:#e6e6e6;font-weight:700;margin-bottom:4px">3D 模型操作</div>
                <div>左键旋转 · 滚轮缩放 · Ctrl+左键平移</div>
                <div><b>双击画面</b> 或"复位视角"：恢复默认视角</div>
                <div>夹爪/灵巧手切换，开合随真机同步</div>
                <div style="margin-top:6px;color:#e6e6e6;font-weight:700">安全提示</div>
                <div>操作前确认运控模式为 <b style="color:#34d399">SERVO</b></div>
                <div>STOP 模式下面板所有运动操作会被锁定</div>
                <div>顶部<b style="color:#f87171">急停</b> = 真急停，触发后需手动切回 SERVO</div>
            </div>
        </div>
    </div>
</div>

<div id="tab-collect" class="tab-content" style="--ac:#22d3ee">
    <style>
        .col-cam-chip{display:inline-flex;align-items:center;gap:4px;padding:5px 12px;border-radius:20px;border:1px solid #2a2f3a;background:#242833;color:#9ca3af;font-size:12px;cursor:pointer;transition:all .15s}
        .col-cam-chip.active{border-color:var(--ac,#22d3ee);background:rgba(34,211,238,0.12);color:#67e8f9}
        .col-cam-chip .dot{width:6px;height:6px;border-radius:50%;background:currentColor;opacity:.5}
        #colRecDot{width:10px;height:10px;border-radius:50%;background:#6b7280;flex:none;transition:background .2s}
        #colRecDot.rec{background:#ef4444;animation:colPulse 1s ease-in-out infinite}
        @keyframes colPulse{0%,100%{opacity:1}50%{opacity:.25}}
        .col-ep-item{background:#1a1d24;border:1px solid #2a2f3a;border-radius:8px;padding:8px 10px;font-size:12px;transition:border-color .15s}
        .col-ep-item:hover{border-color:var(--ac,#22d3ee)}
    </style>
    <div style="display:grid;grid-template-columns:1fr 340px;gap:10px">
        <div>
            <div class="card">
                <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">数据采集 <span style="font-size:10px;color:#6b7280;font-weight:400">关节/力/相机帧/深度同步录制，输出 AgiBot World 同构数据集</span></div>
                <div style="display:flex;align-items:center;gap:10px;background:#1a1d24;border:1px solid #2a2f3a;border-radius:8px;padding:10px 12px;margin-bottom:10px">
                    <span id="colRecDot"></span>
                    <span id="colRecLabel" style="font-size:13px;color:#9ca3af">待机</span>
                    <span id="colRecStats" style="margin-left:auto;font-size:12px;color:#6b7280"></span>
                </div>
                <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
                    <div class="control-group" style="margin:0"><label>名称</label><input type="text" id="colName" value="episode1" style="width:110px"></div>
                    <div class="control-group" style="margin:0"><label>采样率</label><select id="colFps" style="width:80px"><option value="10" selected>10Hz</option><option value="20">20Hz</option><option value="30">30Hz</option></select></div>
                    <button class="btn" id="colStartBtn" style="width:auto;background:#059669" onclick="collectStart()">开始采集</button>
                    <button class="btn" id="colStopBtn" style="width:auto;background:#dc2626" onclick="collectStop()" disabled>停止并保存</button>
                </div>
                <div style="margin-top:12px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                    <span style="font-size:12px;color:#9ca3af">相机</span>
                    <span class="col-cam-chip active" data-cam="head" onclick="colCamToggle(this)"><span class="dot"></span>头部</span>
                    <span class="col-cam-chip active" data-cam="hand_left" onclick="colCamToggle(this)"><span class="dot"></span>左手</span>
                    <span class="col-cam-chip active" data-cam="hand_right" onclick="colCamToggle(this)"><span class="dot"></span>右手</span>
                    <span class="col-cam-chip" data-cam="head_depth" onclick="colCamToggle(this)"><span class="dot"></span>深度</span>
                    <span style="font-size:11px;color:#6b7280">深度 16bit PNG 体积大，开启后默认 5Hz 降频存储</span>
                </div>
                <div style="font-size:11px;color:#6b7280;margin-top:10px;line-height:1.7">录制中切到「遥控」/「操作」页操控真机，本页或顶部「悬浮采集」自动同步采样；停止后生成 <b style="color:#9ca3af">raw_joints.h5</b>（state/action × 关节14/头2/腰2/夹爪/底盘/六维力）+ cameras/ 帧目录 + meta_info.json</div>
            </div>
            <div class="card">
                <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">使用说明 <span style="font-size:10px;color:#6b7280;font-weight:400">模仿学习数据采集流程</span></div>
                <div style="font-size:12px;color:#9ca3af;line-height:2">
                    <div>1. 确认运控 SERVO 模式 + 环境安全，起好数据名</div>
                    <div>2. 点「开始采集」→ 切到遥控页操控机器人执行任务</div>
                    <div>3. 操作完点「停止并保存」→ 自动写 h5 + 相机帧 + 元信息</div>
                    <div>4. 在右侧列表下载 zip（含全部模态），或后续用转换工具对齐 AgiBot World 标准目录</div>
                    <div style="color:#6b7280">安全：采集只读不运动，STOP 模式也可用；帧间无任何控制指令下发</div>
                </div>
            </div>
        </div>
        <div>
            <div class="card">
                <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">采集列表 <span style="font-size:10px;color:#6b7280;font-weight:400">episode 数据集</span></div>
                <div style="display:flex;gap:6px;margin-bottom:8px">
                    <button class="card-tool-btn" onclick="refreshCollectList()">刷新</button>
                    <span id="colListInfo" style="font-size:11px;color:#6b7280;align-self:center"></span>
                </div>
                <div id="collectList" style="display:grid;gap:6px;max-height:560px;overflow-y:auto"></div>
            </div>
        </div>
    </div>
</div>

<div id="tab-remote" class="tab-content" style="--ac:#f472b6">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">键盘遥控底盘 <span style="font-size:10px;color:#6b7280;font-weight:400">按住移动，松开停止</span></div>
            <button id="rcEnableBtn" class="btn rc-enable-btn" style="width:100%;padding:12px;background:#4b5563;font-size:14px;margin-bottom:8px" onclick="rcToggleEnable()">遥控未启用</button>
            <button class="btn" style="width:100%;padding:10px;background:#7c3aed;font-size:13px;margin-bottom:8px" onclick="mcRestart()">开启运控</button>
            <div style="background:#242833;border-radius:10px;padding:16px;font-size:14px;color:#e6e6e6;line-height:2;text-align:center">
                <div><b style="color:#34d399">W</b> 前进 &nbsp;&nbsp; <b style="color:#f87171">S</b> 后退 &nbsp;&nbsp; <b style="color:#fbbf24">A</b> 左转 &nbsp;&nbsp; <b style="color:#60a5fa">D</b> 右转</div>
                <div style="font-size:12px;color:#9ca3af;margin-top:4px"><b style="color:var(--ac,#a78bfa)">←→</b> 头部左右 &nbsp;&nbsp; <b style="color:var(--ac,#a78bfa)">↑↓</b> 头部俯仰</div>
                <div style="font-size:12px;color:#9ca3af;margin-top:6px"><b>空格</b> 或 <b>X</b> = 立即停止</div>
                <div style="font-size:11px;color:#fbbf24;margin-top:6px">⚠ 请先切换英文输入法</div>
            </div>
            <div class="control-group" style="margin-top:10px">
                <label>线速度上限 <span id="rcLinVal" style="color:var(--ac,#a78bfa)">0.20</span> m/s</label>
                <input type="range" id="rcLin" min="5" max="80" value="20" step="5" style="width:100%;padding:0" oninput="document.getElementById('rcLinVal').textContent=(this.value/100).toFixed(2)">
            </div>
            <div class="control-group">
                <label>角速度上限 <span id="rcAngVal" style="color:var(--ac,#a78bfa)">0.40</span> rad/s</label>
                <input type="range" id="rcAng" min="5" max="150" value="40" step="5" style="width:100%;padding:0" oninput="document.getElementById('rcAngVal').textContent=(this.value/100).toFixed(2)">
            </div>
            <div style="display:flex;gap:10px;margin-top:6px">
                <button class="btn" style="flex:1;background:#4b5563" onclick="rcStopChassis()">停止底盘</button>
                <button class="btn" style="flex:1;background:#dc2626" onclick="motionStop()">急停</button>
            </div>
            <div id="rcStatus" style="font-size:12px;color:#6b7280;margin-top:10px;text-align:center">遥控未激活</div>
        </div>
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">鼠标控制头部 <span style="font-size:10px;color:#6b7280;font-weight:400">在画面上移动鼠标</span></div>
            <div id="remote-mouse-area" style="position:relative;height:300px;background:#0a0c10;border-radius:10px;overflow:hidden;cursor:crosshair;border:1px solid #374151">
                <img id="remoteVideo" data-video="/video/head" src="" alt="head" style="width:100%;height:100%;object-fit:cover;display:block">
                <div id="remoteCrosshair" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);color:#34d399;font-size:22px;text-shadow:0 0 6px #000;pointer-events:none">+</div>
                <div id="remoteHeadInfo" style="position:absolute;bottom:8px;left:8px;background:rgba(0,0,0,0.6);color:#fff;font-size:12px;padding:4px 10px;border-radius:6px;pointer-events:none">yaw: 0° pitch: 0°</div>
            </div>
            <div class="control-group" style="margin-top:10px">
                <label>头部灵敏度 <span id="rcHeadVal" style="color:var(--ac,#a78bfa)">1.0</span></label>
                <input type="range" id="rcHeadSens" min="20" max="200" value="100" step="10" style="width:100%;padding:0" oninput="document.getElementById('rcHeadVal').textContent=(this.value/100).toFixed(1)">
            </div>
            <div style="font-size:11px;color:#6b7280;margin-top:6px">点击画面激活 · 移回中心回正 · STOP 模式锁定</div>
        </div>
        <div class="card" style="margin-top:10px">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">手臂遥操作 <span style="font-size:10px;color:#6b7280;font-weight:400">流式控制 · 按住微调</span></div>
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
                <span style="font-size:12px;color:#9ca3af">侧</span>
                <button id="armSideL" class="hs-btn" onclick="armSel('side','left')" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">左臂</button>
                <button id="armSideR" class="hs-btn" onclick="armSel('side','right')" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">右臂</button>
                <span style="font-size:12px;color:#9ca3af;margin-left:12px">步长</span>
                <button id="armStep1" class="hs-btn" onclick="armSel('step',1)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">1°</button>
                <button id="armStep5" class="hs-btn" onclick="armSel('step',5)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">5°</button>
                <span style="font-size:12px;color:#9ca3af;margin-left:12px">方向</span>
                <button id="armDirF" class="hs-btn" onclick="armSel('dir',1)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">正向</button>
                <button id="armDirR" class="hs-btn" onclick="armSel('dir',-1)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">反向</button>
            </div>
            <div style="display:flex;gap:6px;margin-bottom:10px">
                <span style="font-size:12px;color:#9ca3af;align-self:center">关节</span>
                <button id="armJ1" class="hs-btn" onclick="armSel('joint',1)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 10px;cursor:pointer;border-radius:6px;">J1</button>
                <button id="armJ2" class="hs-btn" onclick="armSel('joint',2)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 10px;cursor:pointer;border-radius:6px;">J2</button>
                <button id="armJ3" class="hs-btn" onclick="armSel('joint',3)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 10px;cursor:pointer;border-radius:6px;">J3</button>
                <button id="armJ4" class="hs-btn" onclick="armSel('joint',4)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 10px;cursor:pointer;border-radius:6px;">J4</button>
                <button id="armJ5" class="hs-btn" onclick="armSel('joint',5)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 10px;cursor:pointer;border-radius:6px;">J5</button>
                <button id="armJ6" class="hs-btn" onclick="armSel('joint',6)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 10px;cursor:pointer;border-radius:6px;">J6</button>
                <button id="armJ7" class="hs-btn" onclick="armSel('joint',7)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 10px;cursor:pointer;border-radius:6px;">J7</button>
            </div>
            <div style="display:flex;align-items:center;gap:10px">
                <button class="btn" style="flex:1;background:#4b5563" onmousedown="armStart(-1)" onmouseup="armStop()" ontouchstart="armStart(-1)" ontouchend="armStop()">F 减</button>
                <button class="btn" style="flex:1;background:#2563eb" onmousedown="armStart(1)" onmouseup="armStop()" ontouchstart="armStart(1)" ontouchend="armStop()">G 加</button>
                <span id="armCur" style="font-size:12px;color:#34d399;min-width:130px;text-align:center">J1 = --</span>
            </div>
            <div style="font-size:11px;color:#6b7280;margin-top:6px">按键 1-7 切换关节；按住 F/G 或鼠标按住按钮持续微调，松开即停，0.5s 无指令自动停止；建议 1° 步长 + SERVO 模式使用</div>
            <div style="font-size:11px;color:#f87171;margin-top:4px">⚠ 流控有碰撞风险：目标受关节硬限位保护，J2 ≤85° 等，请保持手臂前方无障碍物，随时准备按顶部急停</div>
        </div>
        <div class="card" style="margin-top:10px">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">腰部遥操作 <span style="font-size:10px;color:#6b7280;font-weight:400">点动 · 按住微调</span> <span style="font-size:10px;color:#f87171;font-weight:400">⚠ 俯仰已禁用，机械卡点 0.95°</span></div>
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:10px">
                <button class="btn" style="flex:1;background:#4b5563" disabled title="腰部俯仰已禁用，机械卡点 0.95°">[ pitch 减，禁用</button>
                <button class="btn" style="flex:1;background:#2563eb" disabled title="腰部俯仰已禁用，机械卡点 0.95°">] pitch 加，禁用</button>
                <span id="waistCur" style="font-size:12px;color:#34d399;min-width:120px;text-align:center">pitch --</span>
            </div>
            <div style="display:flex;align-items:center;gap:8px">
                <button class="btn" style="flex:1;background:#4b5563" onmousedown="waistStart('lift',-1)" onmouseup="waistStop('lift')" ontouchstart="waistStart('lift',-1)" ontouchend="waistStop('lift')">; lift 降</button>
                <button class="btn" style="flex:1;background:#2563eb" onmousedown="waistStart('lift',1)" onmouseup="waistStop('lift')" ontouchstart="waistStart('lift',1)" ontouchend="waistStop('lift')">' lift 升</button>
                <span id="waistCur2" style="font-size:12px;color:#34d399;min-width:120px;text-align:center">lift --</span>
            </div>
            <button class="btn" style="width:100%;margin-top:8px;background:#dc2626" onclick="waistStop('pitch');waistStop('lift');armStop()">■ 全部停止</button>
            <div style="font-size:11px;color:#6b7280;margin-top:6px">按键 [ ] 俯仰 / ; ' 升降，点动，松开即停；范围 pitch 0~90° / lift 20~500mm</div>
        </div>
        <div class="card" style="margin-top:10px;grid-column:1/-1">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">末端遥操作 <span style="font-size:10px;color:#6b7280;font-weight:400">IK 联动 · 滚轮 / 键盘</span> <span style="font-size:10px;color:#34d399;font-weight:400">7 关节联动控制末端</span></div>
            <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
                <span style="font-size:12px;color:#9ca3af">末端侧</span>
                <button id="eeSideL" class="hs-btn" onclick="eeSel('side','left')" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">左臂</button>
                <button id="eeSideR" class="hs-btn" onclick="eeSel('side','right')" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">右臂</button>
                <span style="font-size:12px;color:#9ca3af;margin-left:12px">灵敏度</span>
                <button id="eeSens1" class="hs-btn" onclick="eeSel('sens',1)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">1×</button>
                <button id="eeSens2" class="hs-btn" onclick="eeSel('sens',2)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">2×</button>
                <button id="eeSens3" class="hs-btn" onclick="eeSel('sens',3)" style="border:1px solid #374151;background:none;color:#9ca3af;font-size:12px;padding:4px 12px;cursor:pointer;border-radius:6px;">3×</button>
                <button id="eeEnableBtn" class="btn rc-enable-btn" style="padding:8px 14px;background:#2563eb;font-size:12px;margin-left:12px" onclick="eeToggleEnable()">启用末端</button>
                <span id="eeStatus" style="font-size:12px;color:#6b7280;margin-left:auto">未启用</span>
            </div>
            <div style="display:flex;gap:10px;align-items:stretch">
                <div id="ee-mouse-area" style="position:relative;flex:1;height:260px;background:#0a0c10;border-radius:10px;overflow:hidden;cursor:crosshair;border:1px solid #374151">
                    <img id="eeVideo" data-video="/video/hand_left" src="" alt="ee" style="width:100%;height:100%;object-fit:cover;display:block">
                    <div id="eeCrosshair" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);color:#34d399;font-size:22px;text-shadow:0 0 6px #000;pointer-events:none">+</div>
                    <div id="eeCoord" style="position:absolute;bottom:8px;left:8px;background:rgba(0,0,0,0.6);color:#fff;font-size:12px;padding:4px 10px;border-radius:6px;pointer-events:none">末端: --</div>
                </div>
                <div style="width:200px;display:flex;flex-direction:column;gap:6px;font-size:12px;color:#9ca3af">
                    <div style="background:#242833;border-radius:8px;padding:10px;line-height:1.9">
                        <div><b style="color:#34d399">滚轮</b> 末端升降</div>
                        <div><b style="color:#fbbf24">Q/E</b> 末端左右转</div>
                        <div><b style="color:#f472b6">R/T</b> 末端俯仰</div>
                        <div><b style="color:#a78bfa">C</b> 夹爪闭合 <b style="color:#f87171">V</b> 张开</div>
                        <div><b style="color:#f87171">X/空格</b> 急停</div>
                    </div>
                    <button class="btn" style="background:#dc2626" onclick="eeStopAll()">■ 停止末端</button>
                </div>
            </div>
            <div style="font-size:11px;color:#f87171;margin-top:6px">⚠ 末端 IK 联动控制：增量自动限幅，2cm/3.4°，工作空间 clamp 保护，松开/失焦/切页自动停止；保持手臂前方无障碍物，随时可急停</div>
        </div>
    </div>
</div>

<div id="tab-traj" class="tab-content" style="--ac:#fbbf24">
    <div style="display:grid;grid-template-columns:1fr 320px;gap:10px">
        <div>
            <div class="card">
                <div style="color:var(--ac,#a78bfa);font-size:14px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;margin-bottom:10px;display:flex;flex-wrap:wrap;align-items:center;gap:6px;">
                    <span style="margin-right:auto">3D 轨迹编辑器 <span style="font-size:10px;color:#6b7280;font-weight:400">拖拽调姿态 → 捕获关键帧 → 生成 → 预览</span></span>
                    <button id="trajDragBtn" class="card-tool-btn drag-btn" onclick="setDragMode(!_dragMode)">拖拽: 关</button>
                    <button class="card-tool-btn" onclick="addTrajKey()">+ 捕获关键帧</button>
                    <button class="card-tool-btn" onclick="genTraj()">生成轨迹</button>
                    <button class="card-tool-btn" onclick="playTrajPreview()">3D 预览</button>
                    <button class="card-tool-btn" onclick="stopTrajPreview()">停止预览</button>
                    <button class="card-tool-btn" onclick="clearTrajKeys()">清空关键帧</button>
                    <button class="card-tool-btn" onclick="reset3DCamera()">复位视角</button>
                </div>
                <div style="position:relative">
                    <div id="traj-robot-view" style="width:100%;height:480px;border-radius:8px;overflow:hidden;background:#0a0c10;"></div>
                    <div id="trajEditInfo" style="position:absolute;left:10px;top:10px;background:rgba(10,12,16,0.78);color:#9ca3af;font-size:11px;padding:5px 10px;border-radius:6px;border:1px solid #374151;pointer-events:none;">拖拽调整姿态，点「捕获关键帧」</div>
                </div>
                <div style="margin-top:10px">
                    <div style="font-size:12px;color:#9ca3af;margin-bottom:6px">关键帧 <span style="font-size:10px;color:#6b7280">点击可跳转 3D 预览对应姿态 · × 删除</span></div>
                    <div id="trajKeys" style="display:flex;gap:6px;flex-wrap:wrap;min-height:34px"></div>
                </div>
                <div style="margin-top:10px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
                    <div class="control-group" style="margin:0"><label>段时长(s)</label><input type="number" id="trajSegDur" value="1.0" step="0.5" min="0.2" style="width:70px"></div>
                    <div class="control-group" style="margin:0"><label>名称</label><input type="text" id="trajName" value="traj1" style="width:120px"></div>
                    <button class="btn" style="width:auto;background:#059669" onclick="trajSave()">保存轨迹</button>
                    <span id="trajGenInfo" style="font-size:12px;color:#6b7280"></span>
                </div>
                <div style="margin-top:8px;padding-top:8px;border-top:1px solid #2a2f3a;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
                    <span style="font-size:12px;color:#34d399">底盘位置</span>
                    <div class="control-group" style="margin:0"><label>X m</label><input type="number" id="trajChX" value="0" step="0.1" style="width:70px"></div>
                    <div class="control-group" style="margin:0"><label>Y m</label><input type="number" id="trajChY" value="0" step="0.1" style="width:70px"></div>
                    <div class="control-group" style="margin:0"><label>朝向°</label><input type="number" id="trajChTh" value="0" step="5" style="width:70px"></div>
                    <button class="card-tool-btn" onclick="setChassisPos3D()">设底盘位置</button>
                    <button class="card-tool-btn" onclick="resetChassis3D()">底盘回原点</button>
                    <span style="font-size:11px;color:#6b7280">设位置后捕获的关键帧会记录底盘位；3D 生成轨迹自带底盘路径</span>
                </div>
            </div>
            <div class="card">
                <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">回放控制 <span style="font-size:10px;color:#6b7280;font-weight:400">真机执行，需 SERVO 模式</span></div>
                <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
                    <div class="control-group" style="margin:0"><label>轨迹</label><select id="trajSel" style="width:140px"></select></div>
                    <div class="control-group" style="margin:0"><label>模式</label>
                        <div class="mode-toggle" id="trajMode" style="max-width:220px">
                            <button class="active" onclick="trajSetMode('frame',this)">逐帧</button>
                            <button onclick="trajSetMode('batch',this)">整条</button>
                        </div>
                    </div>
                    <div class="control-group" style="margin:0"><label>倍速</label><input type="number" id="trajSpeed" value="1.0" step="0.5" min="0.2" max="3" style="width:70px"></div>
                    <label style="font-size:12px;color:#9ca3af"><input type="checkbox" id="trajChassis" style="vertical-align:middle"> 底盘回放</label>
                    <label style="font-size:12px;color:#9ca3af"><input type="checkbox" id="trajHomeAuto" style="vertical-align:middle"> 回放后回原位</label>
                    <button class="btn" style="width:auto;background:#2563eb" onclick="trajPlay()">播放</button>
                    <button class="btn" style="width:auto;background:#4b5563" onclick="trajPause()">暂停/继续</button>
                    <button class="btn" style="width:auto;background:#dc2626" onclick="trajStop()">停止</button>
                    <button class="btn" style="width:auto;background:#7c3aed" onclick="trajHome()">回原位</button>
                    <button class="btn" style="width:auto;background:#d97706" onclick="trajAlign()" title="把真机移动到所选轨迹首帧姿态（官方/仿真轨迹回放前用；大幅运动，需人在场确认）">对齐初始姿态</button>
                </div>
                <div style="margin-top:10px;display:flex;align-items:center;gap:10px">
                    <div style="flex:1;height:6px;background:#1a1d24;border-radius:3px;overflow:hidden"><div id="trajProgressBar" style="height:100%;width:0%;background:#7c3aed"></div></div>
                    <span id="trajPlayInfo" style="font-size:12px;color:#9ca3af;min-width:150px;text-align:right">未播放</span>
                </div>
                <div style="margin-top:10px;padding-top:8px;border-top:1px solid #2a2f3a;display:flex;gap:10px;align-items:center;flex-wrap:wrap">
                    <span style="font-size:12px;color:#22d3ee">同步相机 <span style="font-size:10px;color:#6b7280;font-weight:400">采集数据预览时显示当时画面，点采集列表「预览」自动开启</span></span>
                    <select id="trajSyncSel" onchange="trajSyncCamSet(this.value)" style="width:110px;background:#242833;border:1px solid #2a2f3a;border-radius:6px;padding:4px 6px;color:#e6e6e6;font-size:12px;outline:none"><option value="head">头部</option><option value="hand_left">左手</option><option value="hand_right">右手</option></select>
                    <img id="trajSyncImg" src="" alt="相机" style="height:56px;border-radius:6px;border:1px solid #2a2f3a;background:#0a0c10;object-fit:cover;display:none">
                    <span id="trajSyncInfo" style="font-size:11px;color:#6b7280">未预览采集数据</span>
                </div>
                <div style="font-size:11px;color:#f87171;margin-top:6px">⚠ 回放是真机运动：播放前确认环境安全与 SERVO 模式；首帧距当前姿态 >30° 或帧间增量 >10° 需页面确认；整条模式不可暂停；底盘回放为速度差分配置；3D 预览/回放同步会显示底盘移动与路径线</div>
            </div>
            <div class="card">
                <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">真机示教录制 <span style="font-size:10px;color:#6b7280;font-weight:400">录制时切到「遥控」页操作真机</span></div>
                <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
                    <div class="control-group" style="margin:0"><label>轨迹名</label><input type="text" id="teachName" value="teach1" style="width:120px"></div>
                    <button class="btn" id="teachStartBtn" style="width:auto;background:#059669" onclick="teachStart()">开始录制</button>
                    <button class="btn" id="teachStopBtn" style="width:auto;background:#dc2626" onclick="teachStop()" disabled>停止并保存</button>
                    <span id="teachStatus" style="font-size:12px;color:#6b7280">未录制</span>
                </div>
                <div style="font-size:11px;color:#6b7280;margin-top:6px">100ms/帧连续采样真机姿态，录制中切到遥控页用 WASD/鼠标/键盘操作；停止后自动存入轨迹库</div>
            </div>
            <div class="card">
                <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">仿真轨迹生成 <span style="font-size:10px;color:#6b7280;font-weight:400">PC 物理仿真 → 自动导入轨迹库，可 3D 预览</span></div>
                <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-bottom:8px">
                    <div class="control-group" style="margin:0"><label>轨迹名</label><input type="text" id="simName" value="sim_traj1" style="width:110px"></div>
                    <span style="font-size:11px;color:#6b7280">动作从零位开始；每段可切「关节」角度或「末端」位姿(IK)，点「捕获真机」自动填入实时值，留空=保持上一段</span>
                </div>
                <div id="simSegs" style="display:grid;gap:6px"></div>
                <div style="display:flex;gap:10px;align-items:center;margin-top:8px;flex-wrap:wrap">
                    <span style="font-size:11px;color:#34d399">快捷：在上方 3D 拖出姿态 →「捕获 3D 姿态」；或先捕获多个关键帧 →「用关键帧生成」</span>
                </div>
                <div style="display:flex;gap:10px;align-items:center;margin-top:6px;flex-wrap:wrap">
                    <button class="card-tool-btn" style="border-color:#34d399;color:#34d399" onclick="simSegFrom3D()">捕获 3D 姿态</button>
                    <button class="card-tool-btn" style="border-color:#34d399;color:#34d399" onclick="simSegsFromKeys()">用关键帧生成</button>
                    <button class="card-tool-btn" onclick="simSegZero()">+ 零位段</button>
                    <button class="card-tool-btn" onclick="simAddSeg()">+ 手填段</button>
                    <button class="btn" style="width:auto;background:#7c3aed" onclick="simEnqueue()">生成并导入轨迹库</button>
                    <span id="simHint" style="font-size:12px;color:#6b7280">需 PC（watcher）在线运行</span>
                </div>
                <div style="margin-top:10px">
                    <div style="font-size:12px;color:#9ca3af;margin-bottom:6px">仿真任务 <span style="font-size:10px;color:#6b7280">状态自动刷新</span></div>
                    <div id="simTasks" style="display:grid;gap:6px;max-height:260px;overflow-y:auto"></div>
                </div>
            </div>
        </div>
        <div>
            <div class="card">
                <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">轨迹库 <span style="font-size:10px;color:#6b7280;font-weight:400">已保存轨迹</span></div>
                <div id="trajList" style="display:grid;gap:6px;max-height:420px;overflow-y:auto"></div>
                <button class="btn" style="margin-top:10px;background:#4b5563" onclick="refreshTrajList()">刷新列表</button>
            </div>
        </div>
    </div>
</div>

<div id="tab-control" class="tab-content" style="--ac:#38bdf8">
    <div class="card" style="margin-bottom:10px">
        <div style="display:flex;align-items:center;gap:28px;flex-wrap:wrap">
            <div style="min-width:280px">
                <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">运控模式</div>
                <div class="mode-toggle" style="max-width:300px">
                    <button id="mm0" onclick="setMotionMode(0)" title="STOP：锁定全部运动（安全模式）">STOP</button>
                    <button id="mm1" onclick="setMotionMode(1)" title="SERVO：直接驱动电机（推荐）">SERVO</button>
                    <button id="mm2" onclick="setMotionMode(2)" title="PLANNING：经规划器平滑/避障执行">PLANNING</button>
                </div>
                <div id="motionModeState" style="font-size:12px;color:#6b7280;margin-top:6px">--</div>
            </div>
            <div style="display:flex;gap:10px;align-items:center">
                <button class="btn" style="width:auto;padding:12px 28px;background:#2563eb" onclick="resetRobot()">&#8635; 复位</button>
                <button class="btn" style="width:auto;padding:12px 28px;background:#4b5563" onclick="stopRobot()">&#10073;&#10073; 停止</button>
                <button class="btn" style="width:auto;padding:12px 28px;background:#dc2626;animation:pulse 1.5s infinite" onclick="motionStop()">&#9632; 急停</button>
            </div>
            <div style="margin-top:8px;display:flex;align-items:center;gap:8px;flex-wrap:wrap;border-top:1px solid #2a2f3a;padding-top:8px">
                <span style="font-size:12px;color:#9ca3af">复位位姿预设</span>
                <button class="card-tool-btn" onclick="presetSave()" title="保存当前真机姿态为复位预设（仅保存，无运动）">设为复位位姿</button>
                <button class="btn" style="width:auto;background:#059669" onclick="presetApply()" title="一键把真机移到保存的复位姿态（大幅运动，6s 慢速，需确认）">应用复位</button>
                <span id="presetInfo" style="font-size:11px;color:#6b7280"></span>
            </div>
        </div>
    </div>
    <div class="op-top-grid" style="display:grid;grid-template-columns:2.4fr 1fr;gap:10px;align-items:start">
    <div>
        <div class="card" style="margin-bottom:10px">
            <div style="color:var(--ac,#a78bfa);font-size:14px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;margin-bottom:10px;display:flex;flex-wrap:wrap;align-items:center;gap:6px;">
                <span style="margin-right:auto">3D 模型 <span style="font-size:10px;color:#6b7280;font-weight:400">实时</span></span>
                <span class="hand-switch" style="display:inline-flex;background:#1a1d24;border:1px solid #374151;border-radius:6px;overflow:hidden;">
                    <button data-mode="gripper" class="hs-btn" onclick="setHandMode('gripper')" style="border:none;background:none;color:#9ca3af;font-size:11px;padding:3px 10px;cursor:pointer;">夹爪</button>
                    <button data-mode="hand" class="hs-btn" onclick="setHandMode('hand')" style="border:none;background:none;color:#9ca3af;font-size:11px;padding:3px 10px;cursor:pointer;">灵巧手</button>
                </span>
                <select id="envMapSel" class="card-tool-select" onchange="switchEnvMap()"><option value="">地图…</option></select>
                <button id="envBtn" class="card-tool-btn" onclick="toggleEnv()">环境: 关</button>
                <button id="axesBtn" class="card-tool-btn" onclick="toggleAxes()">坐标轴: 开</button>
                <button id="dragBtn" class="card-tool-btn drag-btn" onclick="setDragMode(!_dragMode)">拖拽: 关</button>
                <button id="applyPoseBtn" class="card-tool-btn" onclick="applyPoseToRobot()" title="拖拽姿态下发真机：SERVO，偏差>30° 拒绝">应用姿态到真机</button>
                <button id="dragResetBtn" class="card-tool-btn" onclick="resetDragManual()">恢复实时</button>
                    <button class="card-tool-btn" onclick="reset3DCamera()">复位视角</button>
                    <button class="card-tool-btn" onclick="rebuild3D()">&#8635; 刷新模型</button>
                    <button id="pickNavBtn" class="card-tool-btn" onclick="togglePickNav()" title="开启后点击 3D 地图任意位置设为导航目标点">选取目标点: 关</button>
            </div>
            <div style="position:relative">
                <div id="op-robot-view" style="width:100%;height:520px;border-radius:8px;overflow:hidden;background:#0a0c10;"></div>
                <div id="dragInfo2" style="position:absolute;left:10px;top:10px;background:rgba(10,12,16,0.78);color:#9ca3af;font-size:11px;padding:5px 10px;border-radius:6px;border:1px solid #374151;pointer-events:none;user-select:none;">开启「拖拽」后拖动关节调整姿态，点「应用姿态到真机」下发执行</div>
                <div id="envInfo" style="position:absolute;right:10px;top:10px;background:rgba(10,12,16,0.78);color:#60a5fa;font-size:11px;padding:5px 10px;border-radius:6px;border:1px solid #374151;pointer-events:none;user-select:none;display:none">位姿: --</div>
                <div id="dragLegend" class="drag-legend" style="display:none">
                    <div><kbd>拖动</kbd> 调整关节</div>
                    <div><kbd>Shift</kbd>+拖动 旋转视角</div>
                    <div><kbd>Ctrl</kbd>+左键 平移视角</div>
                    <div><kbd>Alt</kbd> 反向 <span style="color:#6b7280">·</span> <kbd>滚轮</kbd> 缩放 <span style="color:#6b7280">·</span> <kbd>Esc</kbd> 取消</div>
                </div>
                <div style="position:absolute;left:10px;bottom:10px;background:rgba(10,12,16,0.78);color:#9ca3af;font-size:11px;padding:5px 10px;border-radius:6px;border:1px solid #374151;pointer-events:none;user-select:none;">左键旋转 · 滚轮缩放 · Ctrl+左键平移 · 双击复位</div>
            </div>
        </div>

    </div>
    <div>
        <div class="card" style="margin-bottom:10px">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">相机画面 <span style="font-size:10px;color:#6b7280;font-weight:400">实时</span></div>
            <div class="video-grid" style="grid-template-columns:1fr;gap:8px">
                <div class="video-box" onclick="openModal('/video/head')">
                    <div class="title" style="padding:3px 6px;font-size:11px">头部</div>
                    <img data-video="/video/head" src="/video/head" alt="head" style="height:150px">
                </div>
                <div class="video-box" onclick="openModal('/video/hand_left')">
                    <div class="title" style="padding:3px 6px;font-size:11px">左腕</div>
                    <img data-video="/video/hand_left" src="/video/hand_left" alt="hand_left" style="height:150px">
                </div>
                <div class="video-box" onclick="openModal('/video/hand_right')">
                    <div class="title" style="padding:3px 6px;font-size:11px">右腕</div>
                    <img data-video="/video/hand_right" src="/video/hand_right" alt="hand_right" style="height:150px">
                </div>
            </div>
        </div>
    </div>
</div>
<div class="card">
        <div class="ctrl-grid">
            <div class="ctrl-section arm">
                <h3>手臂 <span style="font-size:10px;color:#6b7280;font-weight:400">±170°</span></h3>
                <div class="control-group"><label>侧</label><select id="armSide"><option value="left">左</option><option value="right">右</option></select></div>
                <div style="font-size:11px;color:#9ca3af;margin-bottom:4px">全部关节 (°) <span style="font-size:10px;color:#6b7280">速度=1/时长</span></div>
                <div class="joint-grid">
                    <div class="control-group"><label>J1</label><input type="number" id="aj1" value="0" step="1"></div>
                    <div class="control-group"><label>J2</label><input type="number" id="aj2" value="0" step="1"></div>
                    <div class="control-group"><label>J3</label><input type="number" id="aj3" value="0" step="1"></div>
                    <div class="control-group"><label>J4</label><input type="number" id="aj4" value="0" step="1"></div>
                    <div class="control-group"><label>J5</label><input type="number" id="aj5" value="0" step="1"></div>
                    <div class="control-group"><label>J6</label><input type="number" id="aj6" value="0" step="1"></div>
                    <div class="control-group"><label>J7</label><input type="number" id="aj7" value="0" step="1"></div>
                    <div class="control-group"><label>时长</label><input type="number" id="ajDur" value="4" min="0.5" step="0.5"></div>
                </div>
                <button class="btn" onclick="setJointsAll()">全部执行</button>
                <div class="divider"></div>
                <div class="inline-row" style="margin-bottom:8px">
                    <div class="control-group"><label>关节</label><input type="number" id="jointId" value="1" min="1" max="7"></div>
                    <div class="control-group"><label id="armLabel">目标</label><input type="number" id="targetAngle" value="0" step="0.5"></div>
                </div>
                <div class="inline-row">
                    <div class="control-group" style="flex:0.5"><label>时长</label><input type="number" id="armDur" value="4" min="0.5" step="0.5"></div>
                    <div class="control-group" style="flex:1.5"><label>模式</label>
                        <div class="mode-toggle" id="armMode">
                            <button class="active" onclick="setMode('armMode',this)">绝对</button>
                            <button onclick="setMode('armMode',this)">相对</button>
                        </div>
                    </div>
                </div>
                <button class="btn" onclick="setJoint()">单关节执行</button>
            </div>
            <div class="ctrl-section head">
                <h3>头部 <span style="font-size:10px;color:#6b7280;font-weight:400">Yaw±90° Pitch±45°</span></h3>
                <div class="mode-toggle" id="headMode">
                    <button class="active" onclick="setMode('headMode',this)">绝对</button>
                    <button onclick="setMode('headMode',this)">相对</button>
                </div>
                <div class="inline-row">
                    <div class="control-group"><label>Yaw °</label><input type="number" id="hYaw" value="0"></div>
                    <div class="control-group"><label>Pitch °</label><input type="number" id="hPitch" value="0"></div>
                </div>
                <div class="control-group"><label>时长 s</label><input type="number" id="hDur" value="3" min="0.5" step="0.5"></div>
                <button class="btn" onclick="setHead()">执行</button>
            </div>
            <div class="ctrl-section waist">
                <h3>腰部 <span style="font-size:10px;color:#6b7280;font-weight:400">Lift:0~500mm</span> <span style="font-size:10px;color:#f87171;font-weight:400">⚠ 俯仰已禁用，机械卡点 0.95°</span></h3>
                <div class="mode-toggle" id="waistMode">
                    <button class="active" onclick="setMode('waistMode',this)">绝对</button>
                    <button onclick="setMode('waistMode',this)">相对</button>
                </div>
                <div class="inline-row">
                    <div class="control-group"><label>Pitch °</label><input type="number" id="wPitch" value="0" step="0.5" disabled title="腰部俯仰已禁用，机械卡点 0.95°"></div>
                    <div class="control-group"><label>Lift mm</label><input type="number" id="wLift" value="0"></div>
                </div>
                <div class="control-group"><label>时长 s</label><input type="number" id="wDur" value="3" min="0.5" step="0.5"></div>
                <button class="btn" onclick="setWaist()">执行</button>
            </div>
            <div class="ctrl-section gripper">
                <h3>夹爪</h3>
                <div class="control-group"><label>开合 (0 全开 ~ 1 夹紧)</label><input type="number" id="gripVal" value="0.5" min="0" max="1" step="0.1"></div>
                <button class="btn" onclick="setGripper()">设置</button>
            </div>
            <div class="ctrl-section chassis">
                <h3>底盘</h3>
                <div class="control-group"><label>线速度 m/s</label><input type="number" id="chLin" value="0.1" step="0.05" min="-0.5" max="0.5"></div>
                <div class="control-group"><label>角速度 rad/s</label><input type="number" id="chAng" value="0" step="0.05" min="-1" max="1"></div>
                <button class="btn" onclick="setChassis()" style="margin-bottom:6px">启动</button>
                <button class="btn" style="background:#4b5563" onclick="stopChassis()">停止</button>
            </div>
            <div class="ctrl-section nav">
                <h3>底盘导航 <span style="font-size:10px;color:#6b7280;font-weight:400">自动模式才能导航</span></h3>
                <div class="mode-toggle" id="navModeToggle" style="margin-bottom:8px">
                    <button id="navMode1" onclick="setNavMode(1)">手动</button>
                    <button id="navMode2" onclick="setNavMode(2)">自动</button>
                </div>
                <div class="inline-row">
                    <div class="control-group"><label>X m</label><input type="number" id="navX" value="0" step="0.1"></div>
                    <div class="control-group"><label>Y m</label><input type="number" id="navY" value="0" step="0.1"></div>
                    <div class="control-group"><label>Theta °</label><input type="number" id="navTheta" value="0" step="1"></div>
                </div>
                <button class="btn" onclick="navigateTo()" style="margin-bottom:6px">导航到目标点</button>
                <div class="inline-row" style="margin-bottom:6px">
                    <button class="btn" style="background:#4b5563" onclick="navRelocation()">重定位</button>
                    <button class="btn" style="background:#57534e" onclick="useCurrentPose()" title="把当前定位坐标填入输入框（坐标不准时先点这个再重定位）">用当前定位</button>
                    <button class="btn" style="background:#4b5563" onclick="navMoveRelative()">相对移动</button>
                </div>
                <div class="inline-row" style="margin-bottom:6px">
                    <button class="btn" style="background:#4b5563" onclick="navPauseWalk(true)">暂停行走</button>
                    <button class="btn" style="background:#4b5563" onclick="navPauseWalk(false)">继续行走</button>
                </div>
                <button class="btn" style="background:#4b5563" onclick="navigateStop()">停止导航</button>
                <div style="border-top:1px solid #2a2f3a;margin-top:10px;padding-top:10px">
                    <div style="font-size:12px;color:#9ca3af;margin-bottom:6px">底盘限制</div>
                    <div class="inline-row">
                        <div class="control-group"><label>线速上限 m/s</label><input type="number" id="chMaxLin" value="1.0" step="0.1" min="0"></div>
                        <div class="control-group"><label>角速上限 rad/s</label><input type="number" id="chMaxAng" value="1.0" step="0.1" min="0"></div>
                        <div class="control-group"><label>避障距离 m</label><input type="number" id="chMinCol" value="0.5" step="0.05" min="0"></div>
                    </div>
                    <button class="btn" style="background:#4b5563" onclick="setChassisInfo()">应用限制</button>
                    <div id="chassisInfoState" style="font-size:11px;color:#6b7280;margin-top:6px">--</div>
                </div>
            </div>
            <div class="ctrl-section ee">
                <h3>末端位姿控制 <span style="font-size:10px;color:#6b7280;font-weight:400">自动逆解</span></h3>
                <div style="margin:6px 0;padding:6px 8px;border:1px solid #f87171;border-radius:6px;background:rgba(248,113,113,0.08);color:#f87171;font-size:11px">⚠ 功能有风险，慎用：逆解误差/关节限位可能导致大幅运动，操作前请确认环境安全</div>
                <div class="control-group"><label>侧</label><select id="eeSide"><option value="left">左</option><option value="right">右</option></select></div>
                <div class="inline-row">
                    <div class="control-group"><label>X</label><input type="number" id="eeX" value="0.5" step="0.05"></div>
                    <div class="control-group"><label>Y</label><input type="number" id="eeY" value="0" step="0.05"></div>
                    <div class="control-group"><label>Z</label><input type="number" id="eeZ" value="0.3" step="0.05"></div>
                </div>
                <div class="inline-row">
                    <div class="control-group"><label>速度 s</label><input type="number" id="eeSpeed" value="5" min="1" step="1"></div>
                    <div class="control-group"><label>时长</label><input type="number" id="eeLifetime" value="5" min="1" step="0.5"></div>
                </div>
                <button class="btn" onclick="moveEndEffector()">末端移动到目标</button>
            </div>
        </div>
    </div>
</div>

<div id="tab-status" class="tab-content" style="--ac:#2dd4bf">
    <div class="card">
        <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">实时状态 <span style="font-size:10px;color:#6b7280;font-weight:400">反馈</span></div>
        <div class="status-grid">
            <div class="status-item"><div class="lbl">左臂</div><div class="val" id="leftArm">--</div></div>
            <div class="status-item"><div class="lbl">右臂</div><div class="val" id="rightArm">--</div></div>
            <div class="status-item"><div class="lbl">头部</div><div class="val" id="headState">--</div></div>
            <div class="status-item"><div class="lbl">腰部 <span style="color:#f87171">⚠ 俯仰已禁用，机械卡点 0.95°</span></div><div class="val" id="waistState">--</div></div>
            <div class="status-item"><div class="lbl">夹爪</div><div class="val" id="gripperState">--</div></div>
            <div class="status-item"><div class="lbl">底盘</div><div class="val" id="chassisState">--</div></div>
            <div class="status-item"><div class="lbl">左臂六维力</div><div class="val" id="forceLeft" style="font-size:12px">--</div></div>
            <div class="status-item"><div class="lbl">右臂六维力</div><div class="val" id="forceRight" style="font-size:12px">--</div></div>
        </div>
        <button class="btn" style="margin-top:10px;max-width:120px" onclick="refreshStatus()">刷新</button>
    </div>
    <div class="card" style="margin-top:10px">
        <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">相机统计 <span style="font-size:10px;color:#6b7280;font-weight:400">帧率/延迟</span></div>
        <div id="camStats" style="display:grid;gap:8px;font-size:12px;color:#9ca3af">加载中…</div>
        <button class="btn" style="margin-top:10px;background:#4b5563" onclick="refreshCamStats()">刷新相机统计</button>
    </div>
    <div class="card" style="margin-top:10px">
        <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">全身/手部状态 <span style="font-size:10px;color:#6b7280;font-weight:400">body_pose + hand_force</span></div>
        <div id="bodyPoseInfo" style="display:grid;gap:8px;font-size:12px;color:#9ca3af">加载中…</div>
        <button class="btn" style="margin-top:10px;background:#4b5563" onclick="refreshBodyPose()">刷新</button>
    </div>
</div>

<div id="tab-detect" class="tab-content" style="--ac:#f59e0b">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">检测画面 <span style="font-size:10px;color:#6b7280;font-weight:400">实时 · 点画面选抓取目标</span></div>
            <div class="video-box" style="aspect-ratio:16/9;position:relative;cursor:crosshair" id="pickVideoBox">
                <img id="detectVideo" data-video="/video/head" src="/video/head" alt="detect" style="width:100%;height:100%;object-fit:cover;display:block">
                <div id="pickCrosshair" style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);color:#34d399;font-size:20px;text-shadow:0 0 6px #000;pointer-events:none;display:none">+</div>
            </div>
            <div style="margin-top:10px;display:flex;align-items:center;gap:10px">
                <span style="font-size:12px;color:#9ca3af">相机</span>
                <select id="detectCamSel3" style="width:auto;flex:1;padding:7px 10px" onchange="setDetectCam(this)">
                    <option value="head">头部相机</option>
                    <option value="hand_left">左腕相机</option>
                    <option value="hand_right">右腕相机</option>
                </select>
                <span style="font-size:11px;color:#6b7280">检测框实时叠加</span>
            </div>
            <div style="margin-top:8px;display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                <button class="btn" style="flex:1;background:#2563eb;min-width:120px" onclick="pickAndMove()" title="末端移动到目标上方 5cm（SERVO 下可用）">📌 定位到目标</button>
                <button class="btn" style="flex:1;background:#4b5563;min-width:120px" onclick="pickAndMove(false)" title="只计算目标坐标，不移动">只测坐标</button>
                <button class="btn" style="flex:1;background:#059669;min-width:120px" onclick="grabPick()" title="自动执行：定位→下降→闭合→抬起→张开（全程低速，可随时停止）">🤖 自动抓取</button>
                <button class="btn" style="flex:1;background:#7c3aed;min-width:120px" onclick="grabSim()" title="同一目标点跑仿真抓取（PC Isaac Sim，约2-4分钟）→ 自动进轨迹库 3D 回放，不动真机">🧪 仿真抓取</button>
                <button class="btn" style="flex:1;background:#dc2626;min-width:100px" onclick="grabStop()" title="中断抓取序列">■ 停止抓取</button>
            </div>
            <div style="margin-top:8px;display:flex;align-items:center;gap:10px">
                <span id="pickInfo" style="font-size:12px;color:#9ca3af">点画面选目标 → 定位 → 滚轮/键盘微调 → C 抓取</span>
            </div>
            <div style="margin-top:6px"><span id="pickGrabInfo" style="font-size:12px;color:#6b7280"></span></div>
        </div>
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">物体检测 <span style="font-size:10px;color:#6b7280;font-weight:400">YOLOv4-tiny</span></div>
            <div style="display:grid;gap:10px">
                <div class="control-group">
                    <label>检测开关</label>
                    <button id="detectBtn2" class="btn" style="padding:10px;background:#4b5563" onclick="toggleDetect()">
                        <span id="detectIcon2">○</span> 检测: <span id="detectStatus2">关</span>
                    </button>
                </div>
                <div class="control-group">
                    <label>检测相机</label>
                    <select id="detectCamSel2" style="width:100%;padding:8px 10px" onchange="setDetectCam()">
                        <option value="head">头部相机</option>
                        <option value="hand_left">左腕相机</option>
                        <option value="hand_right">右腕相机</option>
                    </select>
                </div>
                <div class="control-group">
                    <label>置信度阈值: <span id="confVal" style="color:var(--ac,#a78bfa)">0.40</span></label>
                    <input type="range" id="confSlider" min="5" max="95" value="40" step="5" style="width:100%" oninput="updateConf(this.value)">
                    <div style="display:flex;justify-content:space-between;font-size:10px;color:#6b7280"><span>0.05</span><span>0.95</span></div>
                </div>
                <div class="control-group">
                    <label>检测类别</label>
                    <div style="font-size:12px;color:#6b7280;margin-bottom:6px">点选类别，不选=检测全部</div>
                    <div id="classList" style="display:flex;flex-wrap:wrap;gap:6px;max-height:300px;overflow-y:auto;background:#242833;border-radius:6px;padding:10px"></div>
                    <div style="margin-top:8px">
                        <button class="btn" style="width:auto;padding:6px 14px;background:#4b5563" onclick="selectAllClasses()">全选</button>
                        <button class="btn" style="width:auto;padding:6px 14px;background:#4b5563;margin-left:8px" onclick="clearAllClasses()">清空(全部检测)</button>
                    </div>
                </div>
                <div style="border-top:1px solid #2a2f3a;padding-top:12px;margin-top:6px">
                    <div style="color:var(--ac,#a78bfa);font-size:13px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">视觉跟踪 <span style="font-size:10px;color:#6b7280;font-weight:400">PID闭环</span></div>
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
                        <div class="control-group" style="margin-bottom:0">
                            <label>跟踪开关</label>
                            <button id="trackBtn" class="btn" style="padding:10px;background:#4b5563" onclick="toggleTrack()">
                                <span id="trackIcon">○</span> 跟踪: <span id="trackStatus">关</span>
                            </button>
                        </div>
                        <div class="control-group" style="margin-bottom:0">
                            <label>跟踪相机</label>
                            <select id="trackCamSel">
                                <option value="head">头部相机</option>
                                <option value="hand_left">左腕相机</option>
                                <option value="hand_right">右腕相机</option>
                            </select>
                        </div>
                        <div class="control-group" style="margin-bottom:0">
                            <label>跟踪类别 <span style="font-size:10px;color:#6b7280;font-weight:400">可从左侧检测类别拖入</span></label>
                            <input type="text" id="trackClass" value="person" list="trackClassList">
                            <datalist id="trackClassList">
                                <option value="person"><option value="bottle"><option value="cup"><option value="book"><option value="chair"><option value="tvmonitor"><option value="laptop"><option value="cell phone">
                            </datalist>
                        </div>
                        <div style="display:flex;align-items:flex-end;padding-bottom:4px">
                            <label style="display:flex;align-items:center;gap:6px;font-size:13px;color:#9ca3af;margin-bottom:0;cursor:pointer"><input type="checkbox" id="trackHead" checked> 头部随动</label>
                        </div>
                    </div>
                    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px">
                        <div class="control-group" style="margin-bottom:0">
                            <label>角速度增益 <span id="kpAngVal" style="color:var(--ac,#a78bfa)">0.60</span></label>
                            <input type="range" id="kpAng" min="10" max="200" value="60" step="5" style="width:100%;padding:0" oninput="document.getElementById('kpAngVal').textContent=(this.value/100).toFixed(2)">
                        </div>
                        <div class="control-group" style="margin-bottom:0">
                            <label>线速度增益 <span id="kpLinVal" style="color:var(--ac,#a78bfa)">0.35</span></label>
                            <input type="range" id="kpLin" min="0" max="150" value="35" step="5" style="width:100%;padding:0" oninput="document.getElementById('kpLinVal').textContent=(this.value/100).toFixed(2)">
                        </div>
                        <div class="control-group" style="margin-bottom:0">
                            <label>最大角速度 <span id="maxAngVal" style="color:var(--ac,#a78bfa)">0.60</span></label>
                            <input type="range" id="maxAng" min="10" max="150" value="60" step="5" style="width:100%;padding:0" oninput="document.getElementById('maxAngVal').textContent=(this.value/100).toFixed(2)">
                        </div>
                        <div class="control-group" style="margin-bottom:0">
                            <label>最大线速度 <span id="maxLinVal" style="color:var(--ac,#a78bfa)">0.30</span></label>
                            <input type="range" id="maxLin" min="5" max="80" value="30" step="5" style="width:100%;padding:0" oninput="document.getElementById('maxLinVal').textContent=(this.value/100).toFixed(2)">
                        </div>
                    </div>
                    <div id="trackInfo" style="margin-top:10px;font-size:12px;color:#6b7280;text-align:center;background:#1a1d24;border:1px solid #2a2f3a;border-radius:6px;padding:7px 8px">未启动</div>
                </div>
            </div>
        </div>
    </div>
</div>

<div id="tab-mapping" class="tab-content" style="--ac:#34d399">
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:10px">
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;display:flex;align-items:center;gap:8px;flex-wrap:wrap;">地图视图 <span style="font-size:10px;color:#6b7280;font-weight:400">点击取重定位坐标</span> <span id="curMapName" style="font-size:11px;color:#34d399;font-weight:400"></span><span style="flex:1"></span><button class="card-tool-btn" onclick="flipMap()" title="左右翻转地图显示（与现实方向对比）">翻转</button></div>
            <div style="position:relative;background:#0a0c10;border-radius:8px;overflow:hidden">
                <canvas id="mapCanvas" style="width:100%;display:block;cursor:crosshair" height="200" onclick="pickMapPos(event)" title="点击地图任意位置：该点坐标自动填入重定位输入框"></canvas>
                <div id="mapEmpty" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;color:#6b7280;font-size:13px;pointer-events:none">暂无地图数据，点击"开始建图"后显示</div>
            </div>
        </div>
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:10px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">3D 深度点云 <span style="font-size:10px;color:#6b7280;font-weight:400">头部深度相机扫描</span></div>
            <div style="display:grid;gap:8px">
                <div style="display:flex;gap:6px">
                    <button class="btn" id="cloudBtn" onclick="toggleCloud()" style="flex:1;background:#4b5563">点云: 关</button>
                    <button class="btn" style="flex:1;background:#059669" onclick="cloudSave()" title="同名自动合并追加；保存后自动清空，可继续扫描下一区域">保存点云</button>
                    <button class="btn" style="flex:1;background:#4b5563" onclick="cloudClear()">清空</button>
                </div>
                <div class="control-group">
                    <label>加载已存点云</label>
                    <div style="display:flex;gap:6px">
                        <select id="cloudLoadSel" style="flex:1" onchange="cloudLoadFromSel()"><option value="">选择…</option></select>
                        <button class="btn" style="flex:0 0 auto;width:auto;background:#dc2626" onclick="cloudDelete()" title="删除所选点云文件">删除</button>
                    </div>
                </div>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:4px 10px">
                <div class="control-group">
                    <label>偏航校准 <span id="cloudYawVal" style="color:var(--ac,#a78bfa)">0°</span></label>
                    <input type="range" id="cloudYawCal" min="-90" max="90" value="0" step="1" style="width:100%;padding:0" oninput="setCloudPos()">
                </div>
                <div class="control-group">
                    <label>高低校准 <span id="cloudZVal" style="color:var(--ac,#a78bfa)">0.0m</span></label>
                    <input type="range" id="cloudZCal" min="-150" max="150" value="0" step="1" style="width:100%;padding:0" oninput="setCloudPos()">
                </div>
                <div class="control-group">
                    <label>左右校准 <span id="cloudXVal" style="color:var(--ac,#a78bfa)">0.0m</span>（左右移）</label>
                    <input type="range" id="cloudXCal" min="-300" max="300" value="0" step="1" style="width:100%;padding:0" oninput="setCloudPos()">
                </div>
                <div class="control-group">
                    <label>前后校准 <span id="cloudYVal" style="color:var(--ac,#a78bfa)">0.0m</span>（前后移）</label>
                    <input type="range" id="cloudYCal" min="-300" max="300" value="0" step="1" style="width:100%;padding:0" oninput="setCloudPos()">
                </div>
                <div class="control-group">
                    <label>深度缩放 <span id="cloudScaleVal" style="color:var(--ac,#a78bfa)">1.00×</span>（远近比例）</label>
                    <input type="range" id="cloudScaleCal" min="50" max="150" value="100" step="1" style="width:100%;padding:0" oninput="setCloudPos()">
                </div>
                </div>
                <div style="position:relative;background:#0a0c10;border-radius:8px;overflow:hidden">
                    <div id="cloud-3d-view" style="width:100%;height:300px;"></div>
                    <div style="position:absolute;left:8px;top:8px;background:rgba(10,12,16,0.78);color:#9ca3af;font-size:11px;padding:4px 8px;border-radius:6px;pointer-events:none">点云 3D（滚轮缩放/左键旋转）</div>
                </div>
                <div style="font-size:11px;color:#6b7280">开启 → 扫描 → 保存（同名合并）→ 换区域再扫 → 再保存 · 操作页选地图自动叠加</div>
            </div>
        </div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 1fr 320px;gap:10px;margin-top:10px">
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">建图控制</div>
            <div style="display:grid;gap:10px">
                <div class="control-group">
                    <label>地图名 <span style="font-size:10px;color:#f87171">⚠ 不能与已有地图重名</span></label>
                    <input type="text" id="mapName2" value="">
                </div>
                <button class="btn" id="mapStartBtn" onclick="mapStart()" style="background:#059669">开始建图</button>
                <button class="btn" id="mapStopBtn" style="background:#4b5563" onclick="mapStop()">停止并保存</button>
                <div style="font-size:12px;color:#9ca3af">底盘状态</div>
                <div class="status-item"><div class="lbl">位置 (x,y)</div><div class="val" id="mapRobotPos" style="font-size:12px">--</div></div>
                <div class="status-item"><div class="lbl">朝向</div><div class="val" id="mapRobotAngle" style="font-size:12px">--</div></div>
                <div class="status-item"><div class="lbl">地图尺寸</div><div class="val" id="mapDims" style="font-size:12px">--</div></div>
                <div id="mapStatus2" style="font-size:12px;color:#6b7280;text-align:center">未建图</div>
            </div>
        </div>
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">地图管理</div>
            <div id="mapList" style="display:grid;gap:6px;max-height:200px;overflow-y:auto"></div>
            <button class="btn" style="margin-top:10px;background:#4b5563" onclick="refreshMaps()">刷新地图列表</button>
            <button class="btn" style="margin-top:6px;background:#b45309" onclick="halRestart()" title="地图切换/定位异常时使用：重启 HAL 服务（约 1 分钟恢复）">重启 HAL</button>
        </div>
        <div class="card">
            <div style="color:var(--ac,#a78bfa);font-size:14px;margin-bottom:8px;border-left:2px solid var(--ac,#7c3aed);padding-left:8px;">避障设置</div>
            <div class="control-group">
                <label>底盘避障等级</label>
                <select id="agvColLevel" style="width:100%" onchange="setCollision()">
                    <option value="1">1 - 低灵敏</option>
                    <option value="2" selected>2 - 中等</option>
                    <option value="3">3 - 高灵敏</option>
                </select>
            </div>
            <div class="control-group">
                <label>底盘避障开关</label>
                <select id="agvColCtrl" style="width:100%" onchange="setCollision()">
                    <option value="1" selected>开启</option>
                    <option value="0">关闭</option>
                </select>
            </div>
            <div class="control-group">
                <label>手臂避障等级</label>
                <select id="armColLevel" style="width:100%" onchange="setCollision()">
                    <option value="1">1 - 低灵敏</option>
                    <option value="2" selected>2 - 中等</option>
                    <option value="3">3 - 高灵敏</option>
                </select>
            </div>
        </div>
    </div>
</div>
</div>

<script>
var armRel=false, headRel=false, waistRel=false;
function setMode(g,btn){
    document.getElementById(g).querySelectorAll('button').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    var rel=btn.textContent.trim()==='相对';
    if(g==='armMode'){armRel=rel;document.getElementById('armLabel').textContent=rel?'增量':'目标';}
    if(g==='headMode'){headRel=rel;}
    if(g==='waistMode'){waistRel=rel;}
}
function api(p,b){
    toast('执行中...','info');
    fetch(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)})
    .then(function(r){return r.json();})
    .then(function(d){toast(d.message||d.error,d.error?'error':'success');setTimeout(refreshStatus,800);})
    .catch(function(){toast('请求失败','error');});
}
function switchTab(btn,id){
    document.querySelectorAll('.sidebar button').forEach(b=>b.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(t=>t.classList.remove('active'));
    btn.classList.add('active');
    document.getElementById(id).classList.add('active');
    if(id=='tab-view'){try{init3DView();}catch(e){}}
    if(id=='tab-traj'){try{initTrajView();refreshTrajList();refreshStatus();}catch(e){}}
    if(id=='tab-collect'){try{refreshCollectList();collectPoll();}catch(e){}}
    else { try{stopTrajPreview();}catch(e){} }
    if(id=='tab-mapping'){try{initCloudView();}catch(e){}}
    if(id!='tab-remote'&&!_rcPanel){try{if(_rcKeys){_rcKeys={};_rcMouseOn=false;_rcOn=false;rcSendChassis();}}catch(e){}}
    try{syncNavModeBtn();}catch(e){}
    try{syncTabVideos();}catch(e){}
}
// 视频流按页签懒加载：只有激活页签的视频才建立连接（避免浏览器 6 连接上限耗尽）
function syncTabVideos(){
    document.querySelectorAll('img[data-video]').forEach(function(im){
        var tab=im.closest('.tab-content');
        var on=tab&&tab.classList.contains('active');
        var cur=im.getAttribute('src')||'';
        var want=im.getAttribute('data-video');
        if(on){ if(cur.indexOf('/video/')<0&&want)im.setAttribute('src',want); }
        else { if(cur.indexOf('/video/')>=0)im.removeAttribute('src'); }
    });
}
// ===== 键鼠遥控（v139：方向键=头部控制，悬浮面板支持） =====
var _rcKeys={}, _rcMouseOn=false, _rcHeadTarget=null, _rcLastHeadSent=0, _rcOn=false, _rcLastKey=null, _rcStatusBase='';
var _rcPanel=false, _rcHeadKeys={up:false,down:false,left:false,right:false};
function rcIsActive(){var t=document.getElementById('tab-remote');return (t&&t.classList.contains('active'))||_rcPanel;}
function rcStatus(txt){
    ['rcStatus','rcStatusP'].forEach(function(id){var st=document.getElementById(id);if(st)st.textContent=txt;});
}
function rcToggleEnable(){
    _rcOn=!_rcOn;
    if(!_rcOn){_rcKeys={};_rcMouseOn=false;rcSendChassis();}
    document.querySelectorAll('.rc-enable-btn').forEach(function(b){
        b.textContent=_rcOn?'已启用（再点停用）':'未启用（点击启用）';
        b.style.background=_rcOn?'#2563eb':'#4b5563';
    });
    rcStatus(_rcOn?'遥控已启用：WASD 底盘 / 方向键 头部 / 空格 急停':'遥控未启用');
}
function rcSendChassis(){
    var lin=0,ang=0;
    if(_rcKeys['w'])lin+=1;
    if(_rcKeys['s'])lin-=1;
    if(_rcKeys['a'])ang+=1;
    if(_rcKeys['d'])ang-=1;
    var el=document.getElementById(_rcPanel?'rcLinP':'rcLin');
    var ml=el?+el.value/100:0.2;
    var el2=document.getElementById(_rcPanel?'rcAngP':'rcAng');
    var ma=el2?+el2.value/100:0.4;
    var v1=+(lin*ml).toFixed(3),v2=+(ang*ma).toFixed(3);
    rcStatus('底盘指令: '+v1+'m/s '+(v2>=0?'+':'')+v2+'rad/s（'+Object.keys(_rcKeys).join(',')+'）');
    fetch('/api/chassis',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({linear:v1,angular:v2})}).catch(function(){});
}
var _rcCODE2KEY={'keyw':'w','keys':'s','keya':'a','keyd':'d'};
// 头部键盘控制：方向键按住连续移动（本地累积目标，100ms 节流发 /api/head_direct；勿用 _lastRobotData 做基准——2s 才刷新会拉回目标）
var _rcHeadCur=null;
function rcHeadKeysSend(){
    var dy=(_rcHeadKeys.down?1:0)-(_rcHeadKeys.up?1:0);   // ↑=抬头(pitch-)，↓=低头(pitch+)（2026-08-10 实测反了已反转）
    var dx=(_rcHeadKeys.left?1:0)-(_rcHeadKeys.right?1:0);
    if(dy===0&&dx===0)return;
    var now=Date.now();
    if(now-_rcLastHeadSent<100)return;
    _rcLastHeadSent=now;
    if(!_rcHeadCur){
        var cur=window._lastRobotData?window._lastRobotData.head:[0,0];
        _rcHeadCur=[(cur[0]||0),(cur[1]||0)];
    }
    _rcHeadCur[0]=Math.max(-80,Math.min(80,_rcHeadCur[0]+dx*3));
    _rcHeadCur[1]=Math.max(-40,Math.min(40,_rcHeadCur[1]+dy*2));
    fetch('/api/head_direct',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({yaw:Math.round(_rcHeadCur[0]),pitch:Math.round(_rcHeadCur[1])})}).catch(function(){});
}
document.addEventListener('keydown',function(e){
    _rcLastKey={k:(e.key||''),c:(e.code||'')};
    if(!rcIsActive()||!_rcOn)return;
    var t=e.target;
    if(t&&(t.tagName=='INPUT'||t.tagName=='SELECT'||t.tagName=='TEXTAREA')){
        var st0=document.getElementById('rcStatus');
        if(st0)st0.textContent='⚠ 焦点在输入框('+(t.id||t.tagName)+')，请点击空白处后按键';
        return;
    }
    var k=(e.key||'').toLowerCase();
    if(e.isComposing||k=='process'||k=='unidentified'){
        var st=document.getElementById('rcStatus');
        if(st&&k=='process')st.textContent='⚠ 检测到中文输入法：请按 Shift（或 Alt+Shift）切换英文后再遥控';
        return;
    }
    if(k==' '||k=='x'){e.preventDefault();_rcKeys={};rcSendChassis();return;}
    if(k>='1'&&k<='7'){armSel('joint',+k);return;}
    if(k=='f'){armStart(-1);return;}
    if(k=='g'){armStart(1);return;}
    if(k=='['||k==']'){e.preventDefault();toast('腰部俯仰已禁用（机械卡点 0.95°，2026-08-10）','error');return;}
    if(k==';'){e.preventDefault();_waistDir.lift=-1;waistSend();return;}
    if(k=="'"){e.preventDefault();_waistDir.lift=1;waistSend();return;}
    if(k=='arrowup'||k=='arrowdown'||k=='arrowleft'||k=='arrowright'){
        e.preventDefault();
        _rcHeadKeys[k.replace('arrow','')]=true;
        rcHeadKeysSend();
        return;
    }
    var key=null;
    if(['w','a','s','d'].indexOf(k)>=0)key=k;
    else key=_rcCODE2KEY[(e.code||'').toLowerCase()]||null;
    if(key){e.preventDefault();_rcKeys[key]=true;rcSendChassis();}
});
document.addEventListener('keyup',function(e){
    if(!rcIsActive()||!_rcOn)return;
    var k=(e.key||'').toLowerCase();
    if(k=='f'||k=='g'){armStop();return;}
    if(k==';'||k=="'"){_waistDir.lift=0;waistSend();return;}
    if(k=='arrowup'||k=='arrowdown'||k=='arrowleft'||k=='arrowright'){
        e.preventDefault();
        _rcHeadKeys[k.replace('arrow','')]=false;
        if(!_rcHeadKeys.up&&!_rcHeadKeys.down&&!_rcHeadKeys.left&&!_rcHeadKeys.right)_rcHeadCur=null;
        rcHeadKeysSend();
        return;
    }
    var key=null;
    if(['w','a','s','d'].indexOf(k)>=0)key=k;
    else key=_rcCODE2KEY[(e.code||'').toLowerCase()]||null;
    if(key){delete _rcKeys[key];rcSendChassis();}
});
function rcStopChassis(){_rcKeys={};rcSendChassis();}
// ===== 末端遥操作（P3 v2：速度模式 IK 联动，v149） =====
var _eeSide='left', _eeSens=1, _eeMouseOn=false, _eeKeyQ=false, _eeKeyE=false, _eeKeyR=false, _eeKeyT=false, _eeKeyC=false, _eeKeyV=false, _eeEnabled=false;
var _eeLastSent=0, _eeActive=false;
var _EE_SEND_MS=100;   // 速度设置节流（按住持续时 100ms 刷新速度）
var _EE_HEART_MS=400;  // 心跳维持间隔（服务端 1.5s 超时，400ms 续发安全）
function eeSel(kind,val){
    if(kind=='side'){_eeSide=val;['eeSideL','eeSideR'].forEach(function(id){var b=document.getElementById(id);if(b){b.style.borderColor=(id==('eeSide'+val.toUpperCase())?'#f472b6':'#374151');b.style.color=(id==('eeSide'+val.toUpperCase())?'#f472b6':'#9ca3af');}});}
    if(kind=='sens'){_eeSens=val;['eeSens1','eeSens2','eeSens3'].forEach(function(id){var b=document.getElementById(id);if(b){var on=id==('eeSens'+val);b.style.borderColor=on?'#f472b6':'#374151';b.style.color=on?'#f472b6':'#9ca3af';}});}
    var v=document.getElementById('eeVideo');
    if(v&&kind=='side'){var src=val=='left'?'/video/hand_left':'/video/hand_right';if(v.dataset.video!=src){v.dataset.video=src;v.src=src;}}
    var st=document.getElementById('eeStatus');if(st)st.textContent='已选择 '+(_eeSide=='left'?'左臂':'右臂')+' 灵敏度'+_eeSens+'×';
}
function eeSendVel(v){
    v.side=_eeSide;
    if(v.reset===undefined)v.reset=false;
    fetch('/api/ee_stream',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify(v)}).catch(function(){});
    _eeLastSent=Date.now();_eeActive=true;
    var st=document.getElementById('eeStatus');if(st)st.textContent='控制中 '+(_eeSide=='left'?'左臂':'右臂');
}
function eeStopAll(){
    _eeMouseOn=false;_eeKeyQ=_eeKeyE=_eeKeyR=_eeKeyF=_eeKeyC=_eeKeyV=false;
    _eeEnabled=false;   // 锁定：停止后需重新点「启用末端」才能操控
    fetch('/api/ee_stream',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({side:_eeSide,action:'stop'})}).catch(function(){});
    _eeActive=false;
    var st=document.getElementById('eeStatus');if(st)st.textContent='已停止（点「启用末端」恢复控制）';
    var eb=document.getElementById('eeEnableBtn');if(eb){eb.textContent='启用末端';eb.style.background='#2563eb';}
}
function eeToggleEnable(){
    _eeEnabled=!_eeEnabled;
    if(!_eeEnabled){eeStopAll();return;}
    var st=document.getElementById('eeStatus');if(st)st.textContent='已启用（滚轮升降 / QE 转 / RT 俯仰 / CV 夹爪）';
    var eb=document.getElementById('eeEnableBtn');if(eb){eb.textContent='停用末端';eb.style.background='#4b5563';}
}
function eeComputeVel(){
    // 返回当前应下发的速度（仅键盘：Q/E 左右转、R/F 俯仰；鼠标已降权只保留滚轮升降）
    var v={vx:0,vy:0,vz:0,vyaw:0,vpitch:0};
    if(_eeKeyQ)v.vyaw-=0.05*_eeSens;
    if(_eeKeyE)v.vyaw+=0.05*_eeSens;
    if(_eeKeyR)v.vpitch-=0.05*_eeSens;
    if(_eeKeyT)v.vpitch+=0.05*_eeSens;
    return v;
}
(function(){
    var area=document.getElementById('ee-mouse-area');
    if(!area)return;
    // 点击画面激活（仅用于初始化目标 + 激活滚轮控制）
    area.addEventListener('mousedown',function(e){
        if(!rcIsActive()||!_rcOn||!_eeEnabled)return;
        _eeMouseOn=true;
        eeSendVel({vx:0,vy:0,vz:0,reset:true});   // 初始化目标（强制重读真值，防残留）
    });
    // 滚轮：升降（唯一鼠标控制；始终 preventDefault 不滑页面；未激活自动激活）
    area.addEventListener('wheel',function(e){
        if(!rcIsActive()||!_rcOn)return;
        e.preventDefault();   // 始终阻止页面滚动（遥控页滚轮只控末端升降）
        if(!_eeEnabled)return;
        if(!_eeMouseOn){_eeMouseOn=true;}
        var now=Date.now();
        if(now-_eeLastSent<_EE_SEND_MS)return;
        var vz=(e.deltaY<0?1:-1)*0.02*_eeSens;   // 滚轮上=升
        eeSendVel({vx:0,vy:0,vz:vz});
    },{passive:false});
    function endMouse(){_eeMouseOn=false;}
    area.addEventListener('mouseup',endMouse);
    area.addEventListener('mouseleave',endMouse);
})();
// 键盘：Q/E 末端左右转、R/T 末端俯仰、C 闭合、V 张开（按住持续，需先启用）
document.addEventListener('keydown',function(e){
    if(!rcIsActive()||!_rcOn||!_eeEnabled)return;
    var t=e.target;
    if(t&&(t.tagName=='INPUT'||t.tagName=='SELECT'||t.tagName=='TEXTAREA'))return;
    var k=(e.key||'').toLowerCase();
    if(e.isComposing||k=='process')return;
    if(k=='q'&&!_eeKeyQ){_eeKeyQ=true;e.preventDefault();eeSendVel(eeComputeVel());}
    if(k=='e'&&!_eeKeyE){_eeKeyE=true;e.preventDefault();eeSendVel(eeComputeVel());}
    if(k=='r'&&!_eeKeyR){_eeKeyR=true;e.preventDefault();eeSendVel(eeComputeVel());}
    if(k=='t'&&!_eeKeyT){_eeKeyT=true;e.preventDefault();eeSendVel(eeComputeVel());}
    if(k=='c'&&!_eeKeyC){_eeKeyC=true;e.preventDefault();eeSendVel({vx:0,vy:0,vz:0,grip:true});}
    if(k=='v'&&!_eeKeyV){_eeKeyV=true;e.preventDefault();eeSendVel({vx:0,vy:0,vz:0,grip:false});}
});
document.addEventListener('keyup',function(e){
    if(!rcIsActive()||!_rcOn)return;
    var k=(e.key||'').toLowerCase();
    if(k=='q'){_eeKeyQ=false;e.preventDefault();eeSendVel(eeComputeVel());}
    if(k=='e'){_eeKeyE=false;e.preventDefault();eeSendVel(eeComputeVel());}
    if(k=='r'){_eeKeyR=false;e.preventDefault();eeSendVel(eeComputeVel());}
    if(k=='t'){_eeKeyT=false;e.preventDefault();eeSendVel(eeComputeVel());}
    if(k=='c'){_eeKeyC=false;}
    if(k=='v'){_eeKeyV=false;}
});
// 心跳维持：活动期间每 400ms 续发当前速度（防 1.5s 超时停）；无活动 1.5s 自动停
setInterval(function(){
    if(!rcIsActive()||!_rcOn)return;
    if(!_eeMouseOn&&!_eeKeyQ&&!_eeKeyE&&!_eeKeyR&&!_eeKeyT&&!_eeKeyC&&!_eeKeyV){
        if(_eeActive&&Date.now()-_eeLastSent>1500){eeStopAll();}
        return;
    }
    if(Date.now()-_eeLastSent>=_EE_HEART_MS){
        eeSendVel(eeComputeVel());
    }
},200);
// 防撞提示：服务端检测到碰撞/力突变自动停后，前端轮询 API 状态变化提示
var _eeCollWarned=false;
setInterval(function(){
    fetch('/api/ee_stream',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({side:_eeSide,vx:0,vy:0,vz:0})}).then(function(r){return r.json();}).then(function(d){
        if(d&&d.message&&d.message.indexOf('碰撞检测触发')>=0&&!_eeCollWarned){
            if(typeof toast=='function')toast('⚠ 碰撞检测触发，末端流控已自动停止（检查手臂周围障碍物）','error');
            _eeCollWarned=true;
            setTimeout(function(){_eeCollWarned=false;},5000);
        }
    }).catch(function(){});
},1000);
// ===== 悬浮遥控面板（可拖动，任意页面使用）=====
function toggleRcPanel(){
    var p=document.getElementById('rcPanel');
    var b=document.getElementById('rcPanelBtn');
    if(!p)return;
    _rcPanel=!p.style.display||p.style.display=='none';
    p.style.display=_rcPanel?'block':'none';
    if(b)b.style.background=_rcPanel?'#7c3aed':'#4b5563';
    if(!_rcPanel){_rcKeys={};_rcMouseOn=false;_rcOn=false;rcSendChassis();rcStatus('未启用');}
}
(function(){
    var bar=document.getElementById('rcPanelBar'),p=document.getElementById('rcPanel');
    if(!bar||!p)return;
    var sx=0,sy=0,ox=0,oy=0,drag=false;
    bar.addEventListener('pointerdown',function(e){
        if(e.target&&e.target.tagName=='BUTTON')return;   // 跳过关闭按钮（preventDefault 会吞 click）
        drag=true;sx=e.clientX;sy=e.clientY;
        ox=p.offsetLeft;oy=p.offsetTop;
        try{bar.setPointerCapture(e.pointerId);}catch(err){}
        e.preventDefault();
    });
    bar.addEventListener('pointermove',function(e){
        if(!drag)return;
        p.style.left=Math.max(0,Math.min(window.innerWidth-320,ox+(e.clientX-sx)))+'px';
        p.style.top=Math.max(0,Math.min(window.innerHeight-60,oy+(e.clientY-sy)))+'px';
        p.style.right='auto';
    });
    function endDrag(){drag=false;}
    bar.addEventListener('pointerup',endDrag);
    bar.addEventListener('pointercancel',endDrag);
})();
// 按住期间 20Hz 均匀续发（键盘重复事件不均匀导致顿挫 → 定时器兜底）
setInterval(function(){
    if(!rcIsActive()||!_rcOn)return;
    var any=false;
    for(var k in _rcKeys){if(_rcKeys[k]){any=true;break;}}
    if(any)rcSendChassis();
    if(_rcHeadKeys.up||_rcHeadKeys.down||_rcHeadKeys.left||_rcHeadKeys.right)rcHeadKeysSend();
},50);
// ===== 手臂遥操作（流式控制）=====
var _armSel={side:'left',joint:1,step:1,dir:1}, _armDir=0;
function armSel(k,v){
    _armSel[k]=v;
    var setBg=function(id,on){var b=document.getElementById(id);if(b)b.style.background=on?'#2563eb':'none';};
    if(k=='side'){setBg('armSideL',v=='left');setBg('armSideR',v=='right');}
    if(k=='step'){setBg('armStep1',v==1);setBg('armStep5',v==5);}
    if(k=='dir'){setBg('armDirF',v==1);setBg('armDirR',v==-1);}
    if(k=='joint'){for(var i=1;i<=7;i++)setBg('armJ'+i,i==v);}
}
function armStart(dir){
    _armDir=dir;
    var vel=dir*_armSel.dir*(_armSel.step==1?6:24);
    fetch('/api/arm_stream',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({side:_armSel.side,joint:_armSel.joint,vel:vel})}).catch(function(){});
    armHbStart();
}
function armStop(){
    _armDir=0;
    armHbStop();
    fetch('/api/arm_stream',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({action:'stop'})}).catch(function(){});
}
// 手臂流控心跳（200ms 续命，1.5s 无心跳服务端自动停）
var _armHb=null;
function armHbStart(){if(!_armHb)_armHb=setInterval(armHbSend,200);}
function armHbStop(){if(_armHb){clearInterval(_armHb);_armHb=null;}}
function armHbSend(){
    if(_armDir!==0){
        var v=_armDir*_armSel.dir*(_armSel.step==1?6:24);
        fetch('/api/arm_stream',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({side:_armSel.side,joint:_armSel.joint,vel:v})}).catch(function(){});
    }
}
// ===== 运控开启（VR 遥操后运控常被故障机制停掉；systemd mc 服务拉起）=====
function mcRestart(){
    if(!confirm('确定开启/重启运控？机器人运动中请先停止'))return;
    fetch('/api/mc_restart',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})
    .then(function(r){return r.json();}).then(function(d){
        if(d.message){toast(d.message,'success');setTimeout(mcStatus,30000);}
        else toast(d.error||'失败','error');
    }).catch(function(){toast('请求失败','error');});
}
function mcStatus(){
    fetch('/api/mc_status').then(function(r){return r.json();}).then(function(d){
        if(d.mc)toast('运控状态: '+d.mc,(d.mc==='active'?'success':'warning'));
    }).catch(function(){});
}
setTimeout(mcStatus,1500);
// ===== 腰部遥操作（点动模式：BodyPose 平滑轨迹通道，250ms 心跳）=====
var _waistDir={pitch:0,lift:0};
var _waistHb=null;
function waistSend(){
    if(_waistDir.pitch!==0)fetch('/api/waist_step',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({axis:'pitch',dir:_waistDir.pitch})}).catch(function(){});
    if(_waistDir.lift!==0)fetch('/api/waist_step',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({axis:'lift',dir:_waistDir.lift})}).catch(function(){});
}
function waistStart(axis,dir){_waistDir[axis]=dir;waistSend();if(!_waistHb)_waistHb=setInterval(waistSend,250);}
function waistStop(axis){
    _waistDir[axis]=0;
    if(_waistDir.pitch===0&&_waistDir.lift===0&&_waistHb){clearInterval(_waistHb);_waistHb=null;}
}
window.addEventListener('blur',function(){
    _armDir=0;_waistDir.pitch=0;_waistDir.lift=0;
    if(_waistHb){clearInterval(_waistHb);_waistHb=null;}
    armHbStop();
    _rcKeys={};_rcMouseOn=false;rcSendChassis();
    fetch('/api/arm_stream',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action:'stop'})}).catch(function(){});
});
setInterval(function(){
    var c1=document.getElementById('waistCur'),c2=document.getElementById('waistCur2');
    if(!c1||!rcIsActive())return;
    fetch('/api/status').then(function(r){return r.json();}).then(function(d){
        if(d.waist){c1.textContent='pitch '+Number(d.waist[0]).toFixed(1)+'°';
            c2.textContent='lift '+Number(d.waist[1]*1000).toFixed(0)+'mm';}
    }).catch(function(){});
},1000);
armSel('side','left');armSel('step',1);armSel('dir',1);armSel('joint',1);
setInterval(function(){
    var c=document.getElementById('armCur');
    if(!c||!rcIsActive())return;
    fetch('/api/status').then(function(r){return r.json();}).then(function(d){
        var arm=(_armSel.side=='left')?d.left_arm:d.right_arm;
        if(arm&&arm[_armSel.joint-1]!==undefined)c.textContent='J'+_armSel.joint+' = '+Number(arm[_armSel.joint-1]).toFixed(1)+'°';
    }).catch(function(){});
},1000);
var _rcArea=document.getElementById('remote-mouse-area');
if(_rcArea){
    _rcArea.addEventListener('click',function(){
        if(!_rcOn){if(rcIsActive()){var st2=document.getElementById('rcStatus');if(st2)st2.textContent='请先点击上方按钮启用遥控';}return;}
        _rcMouseOn=!_rcMouseOn;_rcHeadTarget=null;});
    _rcArea.addEventListener('mousemove',function(e){
        if(!rcIsActive()||!_rcOn||!_rcMouseOn)return;
        var r=_rcArea.getBoundingClientRect();
        var rx=(e.clientX-r.left)/r.width;
        var ry=(e.clientY-r.top)/r.height;
        var sens=+document.getElementById('rcHeadSens').value/100;
        _rcHeadTarget={yaw:Math.round((0.5-rx)*2*80*sens),pitch:Math.round((ry-0.5)*2*40*sens)};
        var ci=document.getElementById('remoteCrosshair');
        if(ci){ci.style.left=(rx*100)+'%';ci.style.top=(ry*100)+'%';}
        var hi=document.getElementById('remoteHeadInfo');
        if(hi)hi.textContent='yaw: '+_rcHeadTarget.yaw+'° pitch: '+_rcHeadTarget.pitch+'°';
        var now=Date.now();
        if(now-_rcLastHeadSent>100){
            _rcLastHeadSent=now;
            fetch('/api/head_direct',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(_rcHeadTarget)}).catch(function(){});
        }
    });
}
setInterval(function(){
    var st=document.getElementById('rcStatus');
    if(st){
        if(!rcIsActive())st.textContent='遥控未激活（切换到遥控页后生效）';
        else if(!_rcOn)st.textContent='遥控未启用（点击上方启用按钮）';
        else if(_rcMouseOn)st.textContent='头部控制已激活（点画面取消）';
        else st.textContent='遥控已启用：WASD/方向键控制底盘，点击画面激活头部';
        _rcStatusBase=st.textContent;
        var f=document.hasFocus();
        var dbg=(f?'':'⚠页面失焦请点击页面');
        if(_rcLastKey)dbg+=' | 按键: '+_rcLastKey.k+'/'+_rcLastKey.c;
        if(dbg)st.textContent=st.textContent+' ('+dbg+')';
    }
},500);

function toggleDetect(){
    var btn=document.getElementById('detectBtn');
    var icon=document.getElementById('detectIcon');
    var st=document.getElementById('detectStatus');
    if(!btn)return;
    btn.disabled=true;
    fetch('/api/detect_toggle',{method:'POST'})
    .then(function(r){return r.json();})
    .then(function(d){
        st.textContent=d.enabled?'开':'关';
        icon.textContent=d.enabled?'●':'○';
        btn.style.background=d.enabled?'#059669':'#4b5563';
        btn.disabled=false;
        var b2=document.getElementById('detectBtn2');
        var i2=document.getElementById('detectIcon2');
        var s2=document.getElementById('detectStatus2');
        if(b2){s2.textContent=d.enabled?'开':'关';i2.textContent=d.enabled?'●':'○';b2.style.background=d.enabled?'#059669':'#4b5563';}
    }).catch(function(){
        st.textContent='err';
        btn.style.background='#dc2626';
        btn.disabled=false;
    });
}

function setDetectCam(sel){
    var src=sel?sel.value:null;
    if(!src){
        var s1=document.getElementById('detectCamSel');
        var s3=document.getElementById('detectCamSel3');
        src=(s1&&s1.value)?s1.value:((s3&&s3.value)?s3.value:'head');
    }
    fetch('/api/detect_cam',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({cam:src})})
    .then(function(r){return r.json();})
    .then(function(d){
        var s1=document.getElementById('detectCamSel');
        var s2=document.getElementById('detectCamSel2');
        var s3=document.getElementById('detectCamSel3');
        if(s1)s1.value=d.cam;
        if(s2)s2.value=d.cam;
        if(s3)s3.value=d.cam;
        var v=document.getElementById('detectVideo');
        if(v)v.src='/video/'+d.cam;
    }).catch(function(){});
}

function updateConf(v){
    var conf=(parseInt(v)/100).toFixed(2);
    document.getElementById('confVal').textContent=conf;
    fetch('/api/detect_conf',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({conf:parseFloat(conf)})})
    .then(function(r){return r.json();})
    .then(function(d){document.getElementById('confVal').textContent=d.conf.toFixed(2);})
    .catch(function(){});
}

// ===== 画面点选抓取定位（v149：点击检测画面 → 深度 → base_link 目标 → 末端定位） =====
var _pickUV={u:0.5,v:0.5}, _pickPicked=false;
(function(){
    var box=document.getElementById('pickVideoBox');
    if(!box)return;
    box.addEventListener('click',function(e){
        var r=box.getBoundingClientRect();
        var u=(e.clientX-r.left)/r.width;
        var v=(e.clientY-r.top)/r.height;
        _pickUV={u:u,v:v};_pickPicked=true;
        var ch=document.getElementById('pickCrosshair');
        if(ch){ch.style.display='block';ch.style.left=(u*100)+'%';ch.style.top=(v*100)+'%';}
        var st=document.getElementById('pickInfo');
        if(st)st.textContent='已选目标 ('+(u*100).toFixed(0)+'%,'+(v*100).toFixed(0)+') — 点「定位到目标」';
    });
})();
function pickAndMove(move){
    move=(move===undefined)?true:move;
    if(!_pickPicked){
        if(typeof toast=='function')toast('请先在检测画面上点击目标位置','error');
        return;
    }
    if(typeof toast=='function')toast(move?'定位中（读取深度+末端移动）…':'计算目标坐标中…','info');
    var st=document.getElementById('pickInfo');
    if(st)st.textContent='处理中…';
    fetch('/api/pick_target',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({u:_pickUV.u,v:_pickUV.v,move:move,side:'left'})})
    .then(function(r){return r.json();})
    .then(function(d){
        if(d.error){if(typeof toast=='function')toast(d.error,'error');if(st)st.textContent='失败: '+d.error;return;}
        if(typeof toast=='function')toast(d.message,'success');
        if(st)st.textContent=d.message;
        if(d.message&&d.message.indexOf('目标 base_link')>=0){
            var m=d.message.match(/\\(([-\\d.]+),([-\\d.]+),([-\\d.]+)\\)/);
            if(m){var nx=document.getElementById('navX'),ny=document.getElementById('navY'),nz=document.getElementById('navZ');
                if(nx)nx.value=(+m[1]).toFixed(3);
                if(ny)ny.value=(+m[2]).toFixed(3);
            }
        }
    })
    .catch(function(e){if(typeof toast=='function')toast('定位请求失败: '+e,'error');});
}
// 自动抓取序列（v151 P4：定位→下降→闭合→抬起→张开，服务端线程执行）
var _grabPollTimer=null;
function grabPick(){
    if(!_pickPicked){if(typeof toast=='function')toast('请先在检测画面上点击目标位置','error');return;}
    if(typeof toast=='function')toast('自动抓取序列启动（定位→下降→闭合→抬起）…','info');
    fetch('/api/grab_sequence',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({u:_pickUV.u,v:_pickUV.v,side:'left',release:true})})
    .then(function(r){return r.json();}).then(function(d){
        if(typeof toast=='function')toast(d.message||d.error,d.error?'error':'success');
        if(!d.error)grabPoll();
    }).catch(function(e){if(typeof toast=='function')toast('启动失败: '+e,'error');});
}
function grabStop(){
    fetch('/api/grab_stop',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({})})
    .then(function(r){return r.json();}).then(function(d){
        if(typeof toast=='function')toast(d.message||d.error,d.error?'error':'success');
    }).catch(function(){});
}
function grabSim(){
    if(!_pickPicked){if(typeof toast=='function')toast('请先在检测画面上点击目标位置','error');return;}
    if(typeof toast=='function')toast('仿真抓取任务排队中（PC 约2-4分钟，完成后进轨迹库可 3D 回放，不动真机）…','info');
    fetch('/api/grab_sim',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({u:_pickUV.u,v:_pickUV.v,side:'left'})})
    .then(function(r){return r.json();}).then(function(d){
        if(typeof toast=='function')toast(d.message||d.error,d.error?'error':'success');
        if(!d.error){var st=document.getElementById('pickInfo');if(st)st.textContent='仿真抓取已排队 — 轨迹页「仿真任务」看进度';}
    }).catch(function(e){if(typeof toast=='function')toast('提交失败: '+e,'error');});
}
function grabPoll(){
    var box=document.getElementById('pickGrabInfo');
    if(!box)return;
    fetch('/api/grab_status').then(function(r){return r.json();}).then(function(d){
        if(d.on){
            box.textContent='抓取中：'+d.step;
            box.style.color='#34d399';
            if(!_grabPollTimer)_grabPollTimer=setInterval(grabPoll,1000);
        }else{
            if(_grabPollTimer){clearInterval(_grabPollTimer);_grabPollTimer=null;}
            box.textContent=d.err?('抓取失败：'+d.err):(d.msg||'');
            box.style.color=d.err?'#f87171':'#6b7280';
        }
    }).catch(function(){});
}
// 检测页切相机时清选点
var _pdSel=document.getElementById('detectCamSel3');
if(_pdSel)_pdSel.addEventListener('change',function(){_pickPicked=false;var ch=document.getElementById('pickCrosshair');if(ch)ch.style.display='none';});

function setDetectClasses(){
    var checked=[];
    document.querySelectorAll('#classList .cls-chip.on').forEach(function(c){checked.push(c.dataset.c);});
    fetch('/api/detect_classes',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({classes:checked})})
    .then(function(){})
    .catch(function(){});
}

function selectAllClasses(){
    document.querySelectorAll('#classList .cls-chip').forEach(function(c){c.classList.add('on');});
    setDetectClasses();
}

function clearAllClasses(){
    document.querySelectorAll('#classList .cls-chip').forEach(function(c){c.classList.remove('on');});
    setDetectClasses();
}

function refreshPreset(){
    fetch('/api/preset').then(function(r){return r.json();}).then(function(d){
        var el=document.getElementById('presetInfo');
        if(el)el.textContent=d.has?(d.message||'预设已保存'):(d.message||'');
    }).catch(function(){});
}
function presetSave(){
    if(!confirm('保存当前真机姿态为「复位预设」？（仅保存，不动真机）'))return;
    fetch('/api/preset_save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        refreshPreset();
    }).catch(function(){toast('保存失败','error');});
}
function presetApply(){
    if(!confirm('将真机移动到复位预设姿态（大幅运动，约 6s 慢速）。\\n\\n请确认：SERVO 模式、环境安全、无人员靠近'))return;
    fetch('/api/preset_apply',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({duration:6})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
    }).catch(function(){toast('应用失败','error');});
}
function refreshStatus(){
    fetch('/api/status').then(function(r){return r.json();}).then(function(d){
        if(d.error)return;
        var el=function(id){return document.getElementById(id);};
        try{el('leftArm').textContent=d.left_arm.map(function(v){return v.toFixed(1);}).join(', ');}catch(e){}
        try{el('rightArm').textContent=d.right_arm.map(function(v){return v.toFixed(1);}).join(', ');}catch(e){}
        try{el('headState').textContent=d.head.map(function(v){return v.toFixed(1)+'°';}).join(' / ');}catch(e){}
        try{el('waistState').textContent=d.waist[0].toFixed(1)+'° / '+(d.waist[1]*1000).toFixed(1)+'mm';}catch(e){}
        try{el('gripperState').textContent=d.gripper.map(function(v){return v.toFixed(2);}).join(' / ');}catch(e){}
        try{if(d.chassis)el('chassisState').textContent='线'+d.chassis[0].toFixed(2)+'m/s 角'+d.chassis[1].toFixed(2)+'rad/s';}catch(e){}
        // 3D view and defaults
        try{update3DRobot(d);}catch(e){}
        try{var as=el('armSide');if(as){var ad=as.value=='left'?d.left_arm:d.right_arm;if(ad){for(var i=0;i<7;i++){var ej=el('aj'+(i+1));if(ej&&!ej.getAttribute('data-user'))ej.value=ad[i].toFixed(1);}}}}catch(e){}
        try{if(d.head){var hy=el('hYaw');if(hy&&!hy.getAttribute('data-user'))hy.value=d.head[0].toFixed(1);
        var hp=el('hPitch');if(hp&&!hp.getAttribute('data-user'))hp.value=d.head[1].toFixed(1);}}catch(e){}
        try{if(d.waist){var wp=el('wPitch');if(wp&&!wp.getAttribute('data-user'))wp.value=d.waist[0].toFixed(1);
        var wl=el('wLift');if(wl&&!wl.getAttribute('data-user'))wl.value=(d.waist[1]*1000).toFixed(0);}}catch(e){}
        // 夹爪值同步（mm或0-1 → 0-1）
        try{var gv=el('gripVal');if(gv&&!gv.getAttribute('data-user')&&d.gripper){
            var g=d.gripper[0];gv.value=(g>1.5?(g-35)/85:g).toFixed(2);}}catch(e){}
        // 单关节目标角度同步
        try{var ta=el('targetAngle');if(ta&&!ta.getAttribute('data-user')){
            var as2=el('armSide');var ad2=(as2&&as2.value=='left')?d.left_arm:d.right_arm;
            var jid=el('jointId');var ji=jid?+jid.value:1;
            if(ad2&&ad2[ji-1]!==undefined)ta.value=ad2[ji-1].toFixed(1);}}catch(e){}
    }).catch(function(){});
}
setInterval(refreshStatus,2000); refreshStatus();
refreshSimTasks(); if(document.getElementById('simSegs')&&!document.querySelectorAll('#simSegs > div').length)simAddSeg();
refreshPreset();

// 末端坐标实时显示（base_link 系：x前 y左 z上，单位m）
setInterval(function(){
    var el=document.getElementById('eeCoord');
    if(!el)return;
    fetch('/api/motion_status').then(function(r){return r.json();}).then(function(d){
        var f=d.frames||{};
        var fmt=function(p){return p?'x='+Number(p.x).toFixed(3)+' y='+Number(p.y).toFixed(3)+' z='+Number(p.z).toFixed(3):'--';};
        el.textContent='左端: '+fmt(f.arm_left_link7&&f.arm_left_link7.position)+' | 右端: '+fmt(f.arm_right_link7&&f.arm_right_link7.position);
    }).catch(function(){});
},2000);

function refreshCamStats(){
    var box=document.getElementById('camStats');
    if(!box)return;
    box.textContent='加载中…';
    ['head','hand_left','hand_right'].forEach(function(cn){
        fetch('/api/camera_stats?cam='+cn).then(function(r){return r.json();}).then(function(d){
            if(d.error){box.textContent=cn+': '+d.error;return;}
            var lat=d.latency||{};
            var line=document.createElement('div');
            line.textContent=cn+'  fps='+d.fps+(typeof lat.avg_latency_ms=='number'?'  延迟avg='+lat.avg_latency_ms.toFixed(1)+'ms  最大='+(lat.max_latency_ms||'--')+'ms':'');
            box.appendChild(line);
        }).catch(function(){});
    });
}
function refreshBodyPose(){
    var box=document.getElementById('bodyPoseInfo');
    if(!box)return;
    box.textContent='加载中…';
    fetch('/api/body_pose').then(function(r){return r.json();}).then(function(d){
        if(d.error){box.textContent=d.error;return;}
        var out=[];
        if(d.body_pose&&d.body_pose.length)out.push('全身关节('+d.body_pose.length+'): '+d.body_pose.map(function(v){return Number(v).toFixed(2);}).join(', '));
        if(d.hand&&d.hand.length){
            var hd=d.hand.filter(function(v){return v!==null;}).length;
            out.push('手部12关节: '+(hd>0?d.hand.map(function(v){return v===null?'-':Number(v).toFixed(2);}).join(', '):'未装备灵巧手（真机为夹爪，数据为空）'));
        }
        if(d.hand_force&&d.hand_force.length)out.push('手部力传感器(12): '+d.hand_force.map(function(v){return Number(v).toFixed(1);}).join(', '));
        box.textContent=out.join(' | ')||'无数据';
    }).catch(function(){});
}
setInterval(refreshCamStats,10000);refreshCamStats();
setInterval(refreshBodyPose,10000);refreshBodyPose();

// 整机状态轮询
function wholeBodyDetail(){
    fetch('/api/whole_body_status').then(function(r){return r.json();}).then(function(d){
        if(d.error){toast('整机状态不可用: '+d.error,'error');return;}
        var ERR={'8457':'腰电机失联','20754':'升降初始化失败','4097':'关节通信异常','4098':'目标超限','4099':'奇异点','4104':'内核通信错误','4105':'总线错误','4106':'规划层错误','4107':'关节超速','4109':'超速限制','410A':'超加速限制'};
        var en=function(v){return v!==0?(ERR[v]||v):'OK';};
        var parts=[];
        function add(n,v,extra){if(v!==0)parts.push(n+'['+en(v)+(extra!==undefined?'/'+extra:'')+']');}
        add('左臂',d.left_arm_error);add('右臂',d.right_arm_error);
        add('末端',d.left_end_error,d.right_end_error);
        add('腰',d.waist_error);add('升降',d.lift_error);add('颈',d.neck_error);add('底盘',d.chassis_error);
        if(!d.left_arm_control||!d.right_arm_control)parts.push('电机未使能');
        if(d.left_arm_estop||d.right_arm_estop)parts.push('急停触发');
        toast(parts.length?('异常: '+parts.join(' ')):'整机状态正常，末端型号: '+d.left_end_model,(parts.length?'error':'success'));
    }).catch(function(){});
}
function refreshWholeBody(){
    fetch('/api/whole_body_status').then(function(r){return r.json();}).then(function(d){
        var det=document.getElementById('wholeBodyDetail');
        var btn=document.getElementById('wholeBodyBtn');
        if(d.error){
            if(det)det.textContent='--';
            if(btn){btn.textContent='● 整机:--';btn.className='btn-status-big err';}
            return;}
        var parts=[];
        var ERR={'8457':'腰电机失联','20754':'升降初始化失败','4097':'关节通信异常','4098':'目标超限','4099':'奇异点','4104':'内核通信错误','4105':'总线错误','4106':'规划层错误','4107':'关节超速','4109':'超速限制','410A':'超加速限制'};
        function en(v){return v!==0?(ERR[v]||v):'OK';}
        function fmt(name,v,extra){var s=name+':'+en(v);if(extra!==undefined)s+='/'+extra;parts.push(s);}
        fmt('左臂',d.left_arm_error);fmt('右臂',d.right_arm_error);
        fmt('使能',d.left_arm_control,d.right_arm_control);
        fmt('急停',d.left_arm_estop,d.right_arm_estop);
        fmt('末端',d.left_end_error,d.right_end_error);
        fmt('末端型号',d.left_end_model,d.right_end_model);
        fmt('腰',d.waist_error);fmt('升降',d.lift_error);fmt('颈',d.neck_error);fmt('底盘',d.chassis_error);
        var errs=[d.left_arm_error,d.right_arm_error,d.waist_error,d.lift_error,d.neck_error,d.chassis_error,d.left_end_error,d.right_end_error];
        var anyErr=errs.some(function(v){return v!==0;});
        if(det){det.textContent=parts.join('  ');det.style.color=anyErr?'#f87171':'#34d399';}
        if(btn){
            btn.textContent=anyErr?'● 整机:异常':'● 整机:正常';
            btn.className='btn-status-big'+(anyErr?' err':'');
        }
    }).catch(function(){});
}
setInterval(refreshWholeBody,3000); refreshWholeBody();

// 末端位姿同步（运控状态帧）
function refreshMotionStatus(){
    fetch('/api/motion_status').then(function(r){return r.json();}).then(function(d){
        // 运控模式同步（放最前，不依赖 frames）
        try{
            if(d&&d.mode&&d.mode.value!==undefined){
                for(var i=0;i<3;i++){
                    var b=document.getElementById('mm'+i);
                    if(b){b.className='';if(d.mode.value==i)b.className='active mm'+i;}
                }
                var st=document.getElementById('motionModeState');
                if(st){
                    var mnames=['STOP(停止)','SERVO(伺服)','PLANNING(规划)'];
                    var mcolors={0:'#f87171',1:'#34d399',2:'#fbbf24'};
                    st.textContent='当前模式: '+(mnames[d.mode.value]||d.mode.name);
                    st.style.color=(d.error&&d.error.has_error)?'#f87171':(mcolors[d.mode.value]||'#6b7280');
                }
            }
        }catch(e){}
        // 末端位姿同步
        try{
            if(d.error||!d.frames)return;
            var as=document.getElementById('armSide');
            var side=(as&&as.value=='left')?'arm_left_link7':'arm_right_link7';
            var f=d.frames[side];
            if(!f)return;
            var ex=document.getElementById('eeX'),ey=document.getElementById('eeY'),ez=document.getElementById('eeZ');
            if(ex&&!ex.getAttribute('data-user'))ex.value=f.position.x.toFixed(3);
            if(ey&&!ey.getAttribute('data-user'))ey.value=f.position.y.toFixed(3);
            if(ez&&!ez.getAttribute('data-user'))ez.value=f.position.z.toFixed(3);
        }catch(e){}
    }).catch(function(){});
}
setInterval(refreshMotionStatus,2000); refreshMotionStatus();

// 视觉跟踪控制
function toggleTrack(){
    var on=document.getElementById('trackBtn').getAttribute('data-on')=='1';
    var body={action:on?'stop':'start'};
    if(!on){
        body.cam=document.getElementById('trackCamSel').value;
        body['class']=document.getElementById('trackClass').value||'person';
        body.kp_ang=+document.getElementById('kpAng').value/100;
        body.kp_lin=+document.getElementById('kpLin').value/100;
        body.max_ang=+document.getElementById('maxAng').value/100;
        body.max_lin=+document.getElementById('maxLin').value/100;
        body.head=document.getElementById('trackHead').checked;
    }
    fetch('/api/track',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
        .then(function(r){return r.json();}).then(function(d){
            refreshTrackStatus();
            if(d.message)setInfo(d.message);
        }).catch(function(){});
}
function refreshTrackStatus(){
    fetch('/api/track_status').then(function(r){return r.json();}).then(function(d){
        var btn=document.getElementById('trackBtn');
        if(!btn)return;
        btn.setAttribute('data-on',d.on?'1':'0');
        document.getElementById('trackIcon').textContent=d.on?'●':'○';
        document.getElementById('trackStatus').textContent=d.on?'开':'关';
        btn.style.background=d.on?'#7c3aed':'#4b5563';
        var info=document.getElementById('trackInfo');
        if(info){
            if(d.on)info.textContent='相机='+d.cam+' 目标='+d['class']+' 丢失'+(d.last_seen_age>0?'':'0')+'s'+(d.error?' | '+d.error:'');
            else info.textContent=d.error||'未启动';
            info.style.color=d.error?'#f87171':'#6b7280';
        }
    }).catch(function(){});
}
setInterval(refreshTrackStatus,2000); refreshTrackStatus();

// 检测类别 chip → 跟踪类别输入框 拖入（v107）
(function(){
    var tc=document.getElementById('trackClass');
    if(!tc)return;
    tc.addEventListener('dragover',function(e){
        e.preventDefault();
        e.dataTransfer.dropEffect='copy';
        tc.classList.add('track-drop-active');
    });
    tc.addEventListener('dragleave',function(){tc.classList.remove('track-drop-active');});
    tc.addEventListener('drop',function(e){
        e.preventDefault();
        tc.classList.remove('track-drop-active');
        var v=(e.dataTransfer.getData('text/plain')||'').trim();
        if(v){tc.value=v;toast('跟踪类别已设为: '+v,'success');}
    });
})();

// MJPEG 视频自动重连（首帧慢或连接中断时浏览器不自动重试）
function reloadVideoImg(im){
    var s=im.getAttribute('data-src')||im.src;
    if(s.indexOf('/video/')<0)return;
    im.removeAttribute('src');
    setTimeout(function(){im.setAttribute('data-src',s);im.src=s;},600);
}
document.querySelectorAll('.video-box img[src*="/video/"],#detectVideo').forEach(function(im){
    im.addEventListener('error',function(){reloadVideoImg(im);});
    im._firstFrame=false;
    im.addEventListener('load',function(){im._firstFrame=true;});
});
setInterval(function(){
    document.querySelectorAll('.video-box img[src*="/video/"],#detectVideo').forEach(function(im){
        if(im.complete&&im.naturalWidth===0&&!im._firstFrame)reloadVideoImg(im);
    });
},4000);
setInterval(refreshBattery,5000); refreshBattery();
setInterval(refreshForce,3000); refreshForce();
setInterval(refreshCollision,5000); refreshCollision();
fetch('/api/detect').then(function(r){return r.json();}).then(function(d){
    var s=document.getElementById('detectStatus');
    var i=document.getElementById('detectIcon');
    var sel=document.getElementById('detectCamSel');
    if(s&&i){s.textContent=d.enabled?'开':'关';i.textContent=d.enabled?'●':'○';
    document.getElementById('detectBtn').style.background=d.enabled?'#059669':'#4b5563';}
    if(sel&&d.cam)sel.value=d.cam;
    var s2=document.getElementById('detectStatus2');
    var i2=document.getElementById('detectIcon2');
    var b2=document.getElementById('detectBtn2');
    if(s2&&b2){s2.textContent=d.enabled?'开':'关';i2.textContent=d.enabled?'●':'○';b2.style.background=d.enabled?'#059669':'#4b5563';}
    var sel2=document.getElementById('detectCamSel2');
    if(sel2&&d.cam)sel2.value=d.cam;
    if(d.conf!==undefined){
        document.getElementById('confVal').textContent=d.conf.toFixed(2);
        document.getElementById('confSlider').value=Math.round(d.conf*100);
    }
    if(d.common_classes){
        var cl=document.getElementById('classList');
        if(cl){
            cl.innerHTML='';
            d.common_classes.forEach(function(c){
                var chip=document.createElement('button');
                chip.type='button';
                chip.className='cls-chip';
                chip.dataset.c=c;
                chip.textContent=c;
                if(d.classes&&d.classes.indexOf(c)>=0)chip.classList.add('on');
                chip.addEventListener('click',function(){
                    this.classList.toggle('on');
                    setDetectClasses();
                });
                chip.draggable=true;
                chip.addEventListener('dragstart',function(e){
                    this.classList.add('dragging');
                    e.dataTransfer.setData('text/plain',c);
                    e.dataTransfer.effectAllowed='copy';
                });
                chip.addEventListener('dragend',function(){this.classList.remove('dragging');});
                cl.appendChild(chip);
            });
        }
    }
}).catch(function(){})
setTimeout(init3DView, 600);
async function api(p,b){
    toast('执行中...','info');
    try{const r=await fetch(p,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)});
    const d=await r.json(); toast(d.message||d.error,d.error?'error':'success'); setTimeout(refreshStatus,800);}
    catch(e){toast('请求失败','error');}
}
async function setJoint(){api('/api/joint',{side:document.getElementById('armSide').value,joint_id:+document.getElementById('jointId').value,target:+document.getElementById('targetAngle').value,is_relative:armRel,duration:+document.getElementById('armDur').value||4});}
async function setJointsAll(){
    var side=document.getElementById('armSide').value;
    var pos=[1,2,3,4,5,6,7].map(function(i){return +document.getElementById('aj'+i).value||0;});
    api('/api/joints_all',{side:side,positions:pos,duration:+document.getElementById('ajDur').value||4});
}
async function setHead(){api('/api/head',{yaw:+document.getElementById('hYaw').value||0,pitch:+document.getElementById('hPitch').value||0,is_relative:headRel,duration:+document.getElementById('hDur').value||3});}
async function setWaist(){api('/api/waist',{pitch:+document.getElementById('wPitch').value||0,lift:+document.getElementById('wLift').value||0,is_relative:waistRel,duration:+document.getElementById('wDur').value||3});}async function emergencyStop(){api('/api/emergency_stop',{});}
async function resetRobot(){api('/api/reset',{});}
async function setGripper(){const v=+document.getElementById('gripVal').value;api('/api/gripper',{left:v,right:v});}
async function setChassis(){api('/api/chassis',{linear:+document.getElementById('chLin').value||0,angular:+document.getElementById('chAng').value||0});}
async function stopChassis(){api('/api/chassis',{linear:0,angular:0});}
async function navigateTo(){api('/api/navigate',{x:+document.getElementById('navX').value||0,y:+document.getElementById('navY').value||0,theta:+document.getElementById('navTheta').value||0});}
async function navigateStop(){api('/api/navigate_stop',{});}
async function setNavMode(mode){
    api('/api/nav_mode',{mode:mode});
    window._panelNavMode=mode;
    syncNavModeBtn();
}
async function navRelocation(){
    var bx=+document.getElementById('navX').value||0;
    var by=+document.getElementById('navY').value||0;
    var bt=+document.getElementById('navTheta').value||0;
    if(typeof toast=='function')toast('重定位中（激光匹配约需 5 秒）…','info');
    try{
        var r=await fetch('/api/relocation',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({x:bx,y:by,theta:bt})});
        var d=await r.json();
        if(d.error){if(typeof toast=='function')toast(d.error,'error');return;}
        if(typeof toast=='function')toast(d.message,'success');
        if(d.matched&&d.matched.conf<50){
            setTimeout(function(){if(typeof toast=='function')toast('置信度低：确认输入坐标=机器人实际位置、清场后重试，仍无效可建图页「重启 HAL」','error');},4000);
        }
    }catch(e){if(typeof toast=='function')toast('重定位请求失败: '+e,'error');}
}
// 手动输入坐标时标记 data-user，防止 refreshMap 2s 轮询把输入覆盖为机器人当前位置
(function(){
    ['navX','navY','navTheta'].forEach(function(id){
        var el=document.getElementById(id);
        if(el&&!el.dataset.autoGuard){
            el.dataset.autoGuard='1';
            el.addEventListener('input',function(){this.setAttribute('data-user','1');});
        }
    });
})();
function useCurrentPose(){
    fetch('/api/map').then(function(r){return r.json();}).then(function(d){
        if(d&&!d.error&&d.robot){
            var nx=document.getElementById('navX'),ny=document.getElementById('navY'),nt=document.getElementById('navTheta');
            if(nx){nx.value=d.robot.x.toFixed(2);nx.setAttribute('data-user','1');}
            if(ny){ny.value=d.robot.y.toFixed(2);ny.setAttribute('data-user','1');}
            if(nt){nt.value=(d.robot.angle*180/Math.PI).toFixed(1);nt.setAttribute('data-user','1');}
            if(typeof toast=='function')toast('已填入当前定位 ('+d.robot.x.toFixed(2)+', '+d.robot.y.toFixed(2)+') — 点「重定位」确认','success');
        }else if(typeof toast=='function')toast('无法读取当前定位（地图数据未就绪，请先到建图页加载地图）','error');
    }).catch(function(){if(typeof toast=='function')toast('读取定位失败','error');});
}
async function navMoveRelative(){api('/api/move_relative',{x:+document.getElementById('navX').value||0,y:+document.getElementById('navY').value||0,theta:+document.getElementById('navTheta').value||0});}
async function navPauseWalk(p){api('/api/pause_walk',{pause:p});}
async function setChassisInfo(){
    api('/api/chassis_info',{max_linear_speed:+document.getElementById('chMaxLin').value||0,max_angular_speed:+document.getElementById('chMaxAng').value||0,min_collision_distance:+document.getElementById('chMinCol').value||0});
    refreshChassisInfo();
}
function refreshChassisInfo(){
    fetch('/api/chassis_info').then(function(r){return r.json();}).then(function(d){
        var el=document.getElementById('chassisInfoState');
        if(el){
            if(d.error||d.info){el.textContent='--';return;}
            el.textContent='线速≤'+Number(d.max_linear_speed).toFixed(2)+'m/s | 角速≤'+Number(d.max_angular_speed).toFixed(2)+'rad/s | 避障距离≥'+(Number(d.min_collision_distance)<0?'禁用':Number(d.min_collision_distance).toFixed(2)+'m');
        }
    }).catch(function(){});
}
setInterval(refreshChassisInfo,5000); refreshChassisInfo();
async function setMotionMode(mode){
    api('/api/motion_mode',{mode:mode});
    applyPanelModeUI(mode);
}
async function motionStop(){api('/api/emergency_stop',{});}
async function stopRobot(){api('/api/stop',{});}
async function moveEndEffector(){
    var side=document.getElementById('eeSide').value;
    api('/api/end_effector',{side:side,x:+document.getElementById('eeX').value||0,y:+document.getElementById('eeY').value||0,z:+document.getElementById('eeZ').value||0,speed:+document.getElementById('eeSpeed').value||5});
}
async function mappingStart(){api('/api/mapping_start',{name:document.getElementById('mapName').value||'map1'});}
async function mappingStop(){api('/api/mapping_stop',{name:document.getElementById('mapName').value||'map1',save:true});}

var _mapData = null;
var _mapFlipX=false;
try{_mapFlipX=localStorage.getItem('mapFlip')==='1';}catch(e){}
function flipMap(){
    _mapFlipX=!_mapFlipX;
    try{localStorage.setItem('mapFlip',_mapFlipX?'1':'0');}catch(e){}
    renderMap();
    envFlipSync();   // 3D 环境方向同步跟随
    if(typeof toast=='function')toast(_mapFlipX?'地图已左右翻转（3D 环境同步）':'地图已恢复原方向（3D 环境同步）','info');
}
function mapStart(){
    var st=document.getElementById('mapStatus2');
    var b1=document.getElementById('mapStartBtn');
    var b2=document.getElementById('mapStopBtn');
    var nm=document.getElementById('mapName2');
    if(!nm.value||!nm.value.trim()){toast('请先填写地图名（需新名字，不能与已有地图重复）','error');return;}
    if(st){st.textContent='正在启动建图...';st.style.color='#fbbf24';}
    b1.disabled=true;
    api('/api/mapping_start',{name:nm.value.trim()});
    setTimeout(function(){
        if(st)st.textContent='建图中...';
        b2.disabled=false;
    },1000);
}
(function(){var el=document.getElementById('mapName2');if(el)el.value='map_'+Math.floor(Date.now()/1000);})();
function mapStop(){
    var st=document.getElementById('mapStatus2');
    var b1=document.getElementById('mapStartBtn');
    var b2=document.getElementById('mapStopBtn');
    if(st){st.textContent='正在停止...';st.style.color='#fbbf24';}
    b2.disabled=true;
    api('/api/mapping_stop',{name:(document.getElementById('mapName2').value||'').trim()||'map_'+Math.floor(Date.now()/1000),save:true});
    setTimeout(function(){
        if(st){st.textContent='已停止并保存';st.style.color='#10b981';}
        b1.disabled=false;
        b2.disabled=false;
    },1000);
}

function pickMapPos(e){
    var cv=document.getElementById('mapCanvas');
    if(!cv||!_mapData||_mapData.error||!_mapData.width){
        if(typeof toast=='function')toast('地图数据未加载，请先在地图管理切换地图','error');
        return;
    }
    var rect=cv.getBoundingClientRect();
    var cx=(e.clientX-rect.left)*(cv.width/rect.width);
    var cy=(e.clientY-rect.top)*(cv.height/rect.height);
    var res=_mapData.resolution||0.05;
    var ox=_mapData.origin_x||0, oy=_mapData.origin_y||0;
    var px=_mapFlipX?(cv.width-cx)/cv.width*_mapData.width:cx/cv.width*_mapData.width;
    var py=cy/cv.height*_mapData.height;
    var mx=ox+px*res;
    var my=oy+(_mapData.height-py)*res;
    var nx=document.getElementById('navX'),ny=document.getElementById('navY');
    if(nx){nx.value=mx.toFixed(2);nx.setAttribute('data-user','1');}   // data-user 防 2s 轮询覆盖
    if(ny){ny.value=my.toFixed(2);ny.setAttribute('data-user','1');}
    if(typeof toast=='function')toast('已填入坐标 ('+mx.toFixed(2)+', '+my.toFixed(2)+') — 填写朝向角后点「重定位」','success');
}
function renderMap(){
    var cv=document.getElementById('mapCanvas');
    if(!cv)return;
    if(!_mapData||_mapData.error||!_mapData.width||_mapData.width<=0){
        var em=document.getElementById('mapEmpty');
        if(em)em.style.display='flex';
        return;
    }
    var em=document.getElementById('mapEmpty');
    if(em)em.style.display='none';
    var w=_mapData.width, h=_mapData.height, res=_mapData.resolution;
    var ox=_mapData.origin_x, oy=_mapData.origin_y;
    var maxDim=Math.max(w,h);
    var scale=Math.min(380/maxDim, 4);
    cv.width=w*scale; cv.height=h*scale;
    cv.style.height=(h*scale)+'px';
    var ctx=cv.getContext('2d');
    ctx.fillStyle='#14161c';ctx.fillRect(0,0,cv.width,cv.height);
    var data=_mapData.data;
    if(!data||data.length===0)return;
    var imgData=ctx.createImageData(w,h);
    for(var i=0;i<w*h&&i<data.length;i++){
        var v=data[i];
        var idx=i*4;
        if(v===100){imgData.data[idx]=60;imgData.data[idx+1]=60;imgData.data[idx+2]=70;}
        else if(v===0){imgData.data[idx]=235;imgData.data[idx+1]=238;imgData.data[idx+2]=245;}
        else{imgData.data[idx]=25;imgData.data[idx+1]=28;imgData.data[idx+2]=36;}
        imgData.data[idx+3]=255;
    }
    var tmp=document.createElement('canvas');
    tmp.width=w;tmp.height=h;
    tmp.getContext('2d').putImageData(imgData,0,0);
    ctx.imageSmoothingEnabled=false;
    ctx.save();
    if(_mapFlipX){ctx.translate(cv.width,0);ctx.scale(-1,1);}
    // Y 镜像修正（手册 10.4：地图数据可视化后 Y 轴为镜像；实测 web 显示需上下翻转才与真实环境一致）
    ctx.translate(0,cv.height);ctx.scale(1,-1);
    ctx.drawImage(tmp,0,0,w*scale,h*scale);
    if(_mapData.robot){
        var rx=(_mapData.robot.x-ox)/res*scale;
        var ry=(h-(_mapData.robot.y-oy)/res)*scale;
        var ang=_mapData.robot.angle;
        ctx.save();
        ctx.translate(rx,ry);
        ctx.rotate(ang);
        ctx.fillStyle='#22d3ee';
        ctx.beginPath();
        ctx.moveTo(10,0);ctx.lineTo(-6,-6);ctx.lineTo(-6,6);
        ctx.closePath();ctx.fill();
        ctx.restore();
    }
    // 导航目标点标记（navX/navY 输入框有用户设置值时显示，绿色圆点）
    var tnx=document.getElementById('navX'),tny=document.getElementById('navY');
    if(tnx&&tny&&tnx.value!==''&&tny.value!==''&&(tnx.getAttribute('data-user')||tny.getAttribute('data-user'))){
        var txv=parseFloat(tnx.value),tyv=parseFloat(tny.value);
        if(!isNaN(txv)&&!isNaN(tyv)){
            var tpx=(txv-ox)/res*scale;
            var tpy=(h-(tyv-oy)/res)*scale;
            ctx.save();
            ctx.fillStyle='#22ff88';
            ctx.beginPath();ctx.arc(tpx,tpy,6,0,Math.PI*2);ctx.fill();
            ctx.strokeStyle='#0a0c10';ctx.lineWidth=2;ctx.stroke();
            ctx.restore();
        }
    }
    ctx.restore();
    var pos=document.getElementById('mapRobotPos');
    if(pos)pos.textContent=_mapData.robot?(_mapData.robot.x.toFixed(2)+', '+_mapData.robot.y.toFixed(2)):'--';
    var angEl=document.getElementById('mapRobotAngle');
    if(angEl)angEl.textContent=_mapData.robot?(_mapData.robot.angle*180/Math.PI).toFixed(1)+'°':'--';
    var dims=document.getElementById('mapDims');
    if(dims)dims.textContent=w+' x '+h+' px, '+res+' m/px';
    // 导航目标点同步为机器人实时位置
    try{
        if(_mapData&&_mapData.robot){
            var nx=document.getElementById('navX'),ny=document.getElementById('navY'),nt=document.getElementById('navTheta');
            if(nx&&!nx.getAttribute('data-user'))nx.value=_mapData.robot.x.toFixed(2);
            if(ny&&!ny.getAttribute('data-user'))ny.value=_mapData.robot.y.toFixed(2);
            if(nt&&!nt.getAttribute('data-user'))nt.value=(_mapData.robot.angle*180/Math.PI).toFixed(1);
        }
    }catch(e){}
}

function refreshMap(){
    return fetch('/api/map').then(function(r){return r.json();}).then(function(d){
        _mapData=d;
        var cn=document.getElementById('curMapName');
        if(cn)cn.textContent=d&&d.name?'当前地图: '+d.name:'';
        renderMap();
        return d;
    }).catch(function(){return null;});
}
function retryMapLoad(n){
    refreshMap().then(function(d){
        if((!d||d.error||!d.width)&&n>0)setTimeout(function(){retryMapLoad(n-1);},1000);
    });
}
function halRestart(retryMid){
    if(!confirm('重启 HAL 服务？地图/定位/底盘会短暂中断（约 1 分钟自动恢复），适合地图切换/定位异常时使用'))return;
    if(typeof toast=='function')toast('正在重启 HAL…','info');
    fetch('/api/hal_restart',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})
    .then(function(r){return r.json();}).then(function(d){
        if(typeof toast=='function')toast(d.message||d.error,d.error?'error':'success');
        if(!d.error&&retryMid){
            if(typeof toast=='function')toast('等待 HAL 恢复（90s）后自动重新切换地图…','info');
            setTimeout(function(){switchMapWithRetry(retryMid,function(){});},90000);
        }
    }).catch(function(){if(typeof toast=='function')toast('重启 HAL 请求失败','error');});
}
function switchMapWithRetry(mid,onDone){
    // 地图切换确认重试：前端驱动（每次都在 HTTP 线程调 SDK，后台线程调 SDK 不可靠）
    var tries=15, ex=0, ey=0;
    fetch('/api/map_png?map_id='+mid).then(function(r){return r.json();}).then(function(pd){
        ex=(pd&&pd.x_mm)||0; ey=(pd&&pd.y_mm)||0;
        doIt();
    }).catch(function(){doIt();});
    function doIt(){
        fetch('/api/map_switch',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({map_id:mid})})
        .then(function(r){return r.json();}).then(function(d){
            if(d.error){if(typeof toast=='function')toast(d.error,'error');if(onDone)onDone(false);return;}
            setTimeout(checkIt,1200);
        }).catch(function(){if(tries-->0){setTimeout(doIt,500);}else{if(onDone)onDone(false);}});
    }
    function checkIt(){
        fetch('/api/map').then(function(r){return r.json();}).then(function(d){
            var ok=d&&!d.error&&d.width>0
                &&Math.abs((d.origin_x||0)*1000-ex)<10
                &&Math.abs((d.origin_y||0)*1000-ey)<10;
            if(ok){
                if(typeof toast=='function')toast('地图已切换完成','success');
                refreshMap();
                if(onDone)onDone(true);
            }else if(tries-->0){setTimeout(doIt,500);}
            else{
                if(typeof toast=='function')toast('地图切换超时：HAL 地图服务可能异常，请在机器人上执行「sudo pkill hal」（genie_app 会自动拉起）后重试','error');
                if(onDone)onDone(false);
            }
        }).catch(function(){if(tries-->0){setTimeout(doIt,500);}else{if(onDone)onDone(false);}});
    }
}
function retryMapLoadMatch(n,expX,expY,onDone){
    // 按目标地图原点特征匹配：SDK 切换异步，期间 get_latest_map 可能仍是旧图/空
    refreshMap().then(function(d){
        var ok=d&&!d.error&&d.width>0
            &&Math.abs((d.origin_x||0)*1000-expX)<10
            &&Math.abs((d.origin_y||0)*1000-expY)<10;
        if(!ok&&n>0){setTimeout(function(){retryMapLoadMatch(n-1,expX,expY,onDone);},1000);}
        else{
            if(typeof toast=='function')toast(ok?'地图已切换完成':'地图切换超时（HAL 未响应），可再试一次',ok?'success':'error');
            if(onDone)onDone(ok);
        }
    });
}
setInterval(refreshMap,2000);

function refreshMaps(){
    fetch('/api/maps').then(function(r){return r.json();}).then(function(d){
        var box=document.getElementById('mapList');
        if(!box)return;
        box.innerHTML='';
        if(d.error){box.innerHTML='<div style="font-size:12px;color:#f87171">'+d.error+'</div>';return;}
        if(!d.maps||d.maps.length===0){box.innerHTML='<div style="font-size:12px;color:#6b7280">暂无地图</div>';return;}
        d.maps.forEach(function(m){
            var row=document.createElement('div');
            row.style.cssText='display:flex;align-items:center;gap:8px;background:#242833;border-radius:6px;padding:8px 10px;font-size:13px';
            var name=document.createElement('span');
            name.textContent=m.name+' (id:'+m.id+')';
            name.style.flex='1';name.style.color='#e6e6e6';
            var sw=document.createElement('button');
            sw.textContent='切换';sw.className='btn';
            sw.style.cssText='width:auto;padding:4px 12px;font-size:12px;background:#2563eb';
            sw.onclick=function(){
                if(sw.disabled)return;   // 防重复点击（切换确认中）
                sw.disabled=true;
                if(typeof toast=='function')toast('地图切换中…','info');
                switchMapWithRetry(m.id,function(){sw.disabled=false;});
            };
            var del=document.createElement('button');
            del.textContent='删除';del.className='btn';
            del.style.cssText='width:auto;padding:4px 12px;font-size:12px;background:#dc2626';
            del.onclick=function(){if(confirm('确定删除地图 '+m.name+'?')){api('/api/map_delete',{map_id:m.id});setTimeout(refreshMaps,800);}};
            row.appendChild(name);row.appendChild(sw);row.appendChild(del);
            box.appendChild(row);
        });
    }).catch(function(){});
}
refreshMaps();

function refreshBattery(){
    fetch('/api/battery').then(function(r){return r.json();}).then(function(d){
        var top=document.getElementById('batteryTop');
        if(d.error){if(top)top.textContent='--';return;}
        var pct=Math.round(d.energy||0);
        if(top){
            top.textContent=pct+'% '+d.voltage.toFixed(1)+'V';
            var info=document.getElementById('batteryInfo');
            if(info)info.classList.toggle('low',pct<20);
        }
    }).catch(function(){});
}

function refreshForce(){
    fetch('/api/force').then(function(r){return r.json();}).then(function(d){
        var elL=document.getElementById('forceLeft');
        var elR=document.getElementById('forceRight');
        if(!elL||!elR)return;
        if(d.error){elL.textContent='--';elR.textContent='--';return;}
        function fmt(f){
            if(!f||!f.force)return '--';
            return 'F('+f.force.slice(0,3).map(function(v){return v.toFixed(1);}).join(',').replace(/-/g,'')+')N';
        }
        elL.textContent=d.left?('F:'+d.left.force.slice(0,3).map(function(v){return v.toFixed(1);}).join(','))+'N M:'+d.left.force.slice(3,6).map(function(v){return v.toFixed(2);}).join(','):'--';
        elR.textContent=d.right?('F:'+d.right.force.slice(0,3).map(function(v){return v.toFixed(1);}).join(','))+'N M:'+d.right.force.slice(3,6).map(function(v){return v.toFixed(2);}).join(','):'--';
    }).catch(function(){});
}

function setCollision(){
    var agv=document.getElementById('agvColLevel');
    var arm=document.getElementById('armColLevel');
    var agvC=document.getElementById('agvColCtrl');
    var b={agv_level:agv?parseInt(agv.value):null,arm_level:arm?parseInt(arm.value):null};
    if(agvC)b.agv_ctrl=agvC.value=='1';
    api('/api/collision',b);
}

function refreshCollision(){
    fetch('/api/collision').then(function(r){return r.json();}).then(function(d){
        if(d.error)return;
        var arm=document.getElementById('armColLevel');
        if(arm&&d.arm_level!==undefined)arm.value=d.arm_level;
    }).catch(function(){});
}

function toast(text,type){
    var c=document.getElementById('toastContainer');
    var el=document.createElement('div');
    el.className='toast toast-'+(type||'info');
    el.textContent=text;
    c.appendChild(el);
    setTimeout(function(){el.classList.add('toast-out');setTimeout(function(){el.remove();},300);},3000);
}
function openModal(src){
    document.getElementById('modalImg').src=src;
    document.getElementById('modalOverlay').classList.add('active');
}
function closeModal(){
    document.getElementById('modalOverlay').classList.remove('active');
    document.getElementById('modalImg').src='';
}

// 运控模式即时初始化（服务端嵌入当前模式，不依赖网络）
window._panelMode = /*__PANEL_MODE__*/;
function applyPanelModeUI(pv){
    if(pv===undefined||pv===null)return;
    for(var i=0;i<3;i++){
        var b=document.getElementById('mm'+i);
        if(b){b.className='';if(pv==i)b.className='active mm'+i;}
    }
    var st=document.getElementById('motionModeState');
    if(st){
        var mnames=['STOP(停止)','SERVO(伺服)','PLANNING(规划)'];
        var mcolors={0:'#f87171',1:'#34d399',2:'#fbbf24'};
        st.textContent='当前模式: '+(mnames[pv]||pv);
        st.style.color=mcolors[pv]||'#6b7280';
    }
}
try{applyPanelModeUI(window._panelMode);}catch(e){}

// 夹爪/灵巧手切换（localStorage 记忆）
try{if(localStorage.getItem('handMode'))window._handMode=localStorage.getItem('handMode');}catch(e){}
if(!window._handMode)window._handMode='gripper';
function initHandSwitch(){
    var bs=document.querySelectorAll('.hand-switch .hs-btn');
    for(var i=0;i<bs.length;i++)bs[i].classList.toggle('on',bs[i].getAttribute('data-mode')==window._handMode);
}
setTimeout(initHandSwitch,300);
function rebuild3D(){
    var c=document.getElementById('robot-view');
    if(!c)return;
    // 释放旧渲染器与几何（防 WebGL context 泄漏：重复 rebuild 会耗尽浏览器上下文导致卡死）
    try{ if(threeRenderer)threeRenderer.dispose(); }catch(e){}
    try{ if(threeOpRenderer)threeOpRenderer.dispose(); }catch(e){}
    try{ if(threeTrajRenderer)threeTrajRenderer.dispose(); }catch(e){}
    try{ if(threeCloudRenderer)threeCloudRenderer.dispose(); }catch(e){}
    THREE_ATTEMPTED=false;threeScene=null;threeCam=null;threeRenderer=null;threeControls=null;threeOpRenderer=null;
    threeOpCam=null;threeOpControls=null;
    threeTrajRenderer=null;threeTrajCam=null;threeTrajControls=null;_trajViewInit=false;
    threeCloudRenderer=null;threeCloudCam=null;threeCloudControls=null;_cloudViewInit=false;
    threeJoints={};threeRoot=null;
    window._gripperJaws=null;
    _envGroup=null;_envState=0;_envPose=null;_envWallsBounds=null;_envFlip=null;_dragJoint=null;
    syncAxesBtn();   // rebuild 后按钮文本与状态同步
    if(typeof toast=='function')toast('正在重新加载 3D 模型…','info');
    init3DView();
    // 稍后重建操作页镜像视图（首页 3D 可能因页签隐藏延迟初始化，等 600ms 后三Cam 就绪再建）
    setTimeout(function(){try{ if(window._resizeOpView)window._resizeOpView(); }catch(e){}},600);
}
function reset3DCamera(){
    if(_envOn&&_envState){envFitView();return;}
    var views=[[threeCam,threeControls],[threeOpCam,threeOpControls],[threeTrajCam,threeTrajControls]];
    for(var i=0;i<views.length;i++){
        var c=views[i][0],ct=views[i][1];
        if(!c||!ct)continue;
        c.position.set(1.6,0.9,2.2);
        ct.target.set(0,0.62,0);
        c.lookAt(0,0.62,0);
    }
}
function setHandMode(mode){    window._handMode=mode;
    try{localStorage.setItem('handMode',mode);}catch(e){}
    var bs=document.querySelectorAll('.hand-switch .hs-btn');
    for(var i=0;i<bs.length;i++)bs[i].classList.toggle('on',bs[i].getAttribute('data-mode')==mode);
    if(THREE_ATTEMPTED)rebuild3D();
}
// ===== Canvas 2D Robot View =====
var robotCtx=null, robotCanvas=null;

var THREE_ATTEMPTED=false, THREE_RETRIES=0, _3dAutoRetry=false;
function init3DView(){
    var c=document.getElementById('robot-view');
    if(!c)return;
    // 首页容器可能因页签隐藏无宽度 → 用任一可见 3D 容器宽度兜底（rebuild 后无需切首页即可初始化）
    var refW=0,refH=520;
    var refs=['robot-view','op-robot-view','traj-robot-view','cloud-3d-view'];
    for(var i=0;i<refs.length;i++){
        var el=document.getElementById(refs[i]);
        if(el&&el.clientWidth>0){refW=el.clientWidth;if(el.clientHeight>0)refH=el.clientHeight;break;}
    }
    if(!refW){setTimeout(init3DView,300);return;}
    if(typeof THREE!='undefined'&&typeof THREE.STLLoader!='undefined'){
        if(!THREE_ATTEMPTED){THREE_ATTEMPTED=true;initThreeScene(c,refW,refH);}
        return;
    }
    // Three.js 未就绪：显示加载占位并持续重试（不再显示 2D canvas 骨架模型）
    if(!c.querySelector('._three-loading')){
        var d=document.createElement('div');
        d.className='_three-loading';
        d.style.cssText='width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:#6b7280;font-size:13px';
        d.textContent='3D 模型加载中…';
        c.innerHTML='';c.appendChild(d);
    }
    setTimeout(init3DView,500);
}
// 模型加载失败自动重试（urdf/mesh 偶发 0 字节时无需手动刷新）
setInterval(function(){
    if(THREE_LOADED)return;
    if(_3dAutoRetry)return;
    if(!THREE_ATTEMPTED)return;
    _3dAutoRetry=true;
    rebuild3D();
    setTimeout(function(){_3dAutoRetry=false;},8000);
},6000);
var threeScene=null, threeCam=null, threeRenderer=null, threeControls=null, threeOpRenderer=null, threeOpCam=null, threeOpControls=null;
var threeJoints={}, threeRoot=null, _threeAxes=null, _axesOn=true;
try{_axesOn=localStorage.getItem('axesOn')!=='0';}catch(e){}
function syncAxesBtn(){
    var b=document.getElementById('axesBtn');
    if(b)b.textContent=_axesOn?'坐标轴: 开':'坐标轴: 关';
}
function toggleAxes(){
    _axesOn=!_axesOn;
    try{localStorage.setItem('axesOn',_axesOn?'1':'0');}catch(e){}
    if(_threeAxes)_threeAxes.visible=_axesOn;
    syncAxesBtn();
}
// ===== v108 关节拖拽：可复用事件绑定（首页/操作页 3D 各自调用） =====
function updateDragInfo(txt){
    ['dragInfo','dragInfo2'].forEach(function(id){
        var el=document.getElementById(id);
        if(el)el.textContent=txt;
    });
}
function bindDragEvents(el, cam, ctrl){
    var rayC=new THREE.Raycaster(),pmv=new THREE.Vector2();
    function rotateView(dx,dy){
        if(!ctrl)return;
        var t=ctrl.target;
        var off=cam.position.clone().sub(t);
        var sph=new THREE.Spherical().setFromVector3(off);
        sph.theta-=dx*0.005;
        sph.phi=Math.max(0.15,Math.min(Math.PI-0.15,sph.phi-dy*0.005));
        off.setFromSpherical(sph);
        cam.position.copy(off.add(t));
        cam.lookAt(t);
    }
    function panView(dx,dy){
        var dir=new THREE.Vector3();cam.getWorldDirection(dir);
        var right=new THREE.Vector3().crossVectors(dir,cam.up).normalize();
        var up=new THREE.Vector3().crossVectors(right,dir).normalize();
        var s=0.005*new THREE.Vector3().subVectors(cam.position,ctrl.target).length();
        cam.position.addScaledVector(right,-dx*s).addScaledVector(up,dy*s);
        ctrl.target.addScaledVector(right,-dx*s).addScaledVector(up,dy*s);
    }
    el.addEventListener('pointerdown',function(e){
        if(!_dragMode)return;
        if(e.ctrlKey){_panDrag=true;_viewX=e.clientX;_viewY=e.clientY;e.preventDefault();return;}
        if(e.shiftKey){_viewDrag=true;_viewX=e.clientX;_viewY=e.clientY;e.preventDefault();return;}
        var r=el.getBoundingClientRect();
        pmv.x=((e.clientX-r.left)/r.width)*2-1;
        pmv.y=-((e.clientY-r.top)/r.height)*2+1;
        rayC.setFromCamera(pmv,cam);
        var hits=rayC.intersectObjects(threeRoot?threeRoot.children:[],true);
        var jn=null;
        for(var i=0;i<hits.length;i++){
            var jpp=hits[i].object.userData&&hits[i].object.userData.jpath;
            if(jpp&&jpp.length){jn=jpp[jpp.length-1];break;}
        }
        if(!jn){clearDragSel();updateDragInfo('未命中关节——请点击机器人部件（手臂/头部/腰部）');return;}
        if(jn=='joint_body_pitch'){clearDragSel();updateDragInfo('⚠ 腰部俯仰已禁用（机械卡点 0.95°，2026-08-10），仅支持腰部升降拖拽');return;}
        try{el.setPointerCapture(e.pointerId);}catch(err){}
        setDragSel(jn);
        _dragActive=true;
        _dragStartX=e.clientX;_dragStartY=e.clientY;
        e.preventDefault();
    });
    el.addEventListener('pointermove',function(e){
        if(!_dragMode)return;
        if(_panDrag){panView(e.clientX-_viewX,e.clientY-_viewY);_viewX=e.clientX;_viewY=e.clientY;e.preventDefault();return;}
        if(_viewDrag){rotateView(e.clientX-_viewX,e.clientY-_viewY);_viewX=e.clientX;_viewY=e.clientY;e.preventDefault();return;}
        if(!_dragJoint||!_dragActive)return;
        var g=threeJoints[_dragJoint];
        if(!g)return;
        var rev=e.altKey?-1:1;
        if(g._flip===undefined)g._flip=computeFlip(g);
        var delta=(g._flipAxis==='x')?(e.clientX-_dragStartX):(e.clientY-_dragStartY);
        if(g._flipAxis==='x')_dragStartX=e.clientX;else _dragStartY=e.clientY;
        if(!delta)return;
        var nd;
        if(g._prismatic){
            nd=_dragDeg+delta*0.004*g._flip*rev;
            nd=Math.max(g._range[0],Math.min(g._range[1],nd));
        }else{
            nd=clampDeg(_dragDeg+delta*1.0*g._flip*rev,g._range);
        }
        setJ3D(_dragJoint,nd,false,true);
        _manualJoints[_dragJoint]=_dragDeg;   // 存角度值（旋转=度，升降=米），应用时使用
        _dragDeg=nd;
        updateDragInfo(_dragJoint+' = '+((g._prismatic)?(nd*1000).toFixed(0)+'mm':nd.toFixed(1)+'°')+'（松开停止，Alt 反向）');
        e.preventDefault();
    });
    function endDrag(){
        _dragActive=false;_viewDrag=false;_panDrag=false;
        if(_dragJoint){
            var g2=threeJoints[_dragJoint];
            updateDragInfo(_dragJoint+' = '+((g2&&g2._prismatic)?(_dragDeg*1000).toFixed(0)+'mm':_dragDeg.toFixed(1)+'°')+'（可继续拖动，Esc 取消）');
        }
    }
    el.addEventListener('pointerup',endDrag);
    el.addEventListener('pointercancel',endDrag);
    el.addEventListener('wheel',function(e){
        if(!_dragMode)return;
        var dir=new THREE.Vector3().subVectors(cam.position,ctrl.target);
        var nd=Math.max(0.6,Math.min(6,dir.length()*(1+Math.sign(e.deltaY)*0.18)));
        dir.normalize().multiplyScalar(nd);
        cam.position.copy(ctrl.target).add(dir);
        e.preventDefault();
    },{passive:false});
}
function initThreeScene(c,aw,ah){
    var w=aw||c.clientWidth,h=ah||c.clientHeight;
    threeScene=new THREE.Scene();threeScene.background=new THREE.Color(0x0a0c10);
    threeCam=new THREE.PerspectiveCamera(38,w/h,0.1,25);
    threeCam.position.set(1.6,0.9,2.2);threeCam.lookAt(0,0.62,0);
    threeRenderer=new THREE.WebGLRenderer({antialias:true});
    threeRenderer.setSize(w,h);threeRenderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
    c.innerHTML='';c.appendChild(threeRenderer.domElement);
    threeControls=new THREE.OrbitControls(threeCam,threeRenderer.domElement);
    threeControls.target.set(0,0.62,0);threeControls.enableDamping=true;
    threeControls.minDistance=0.6;threeControls.maxDistance=6;
    threeControls.enabled=!_dragMode;
    threeControls.enableZoom=true;
    // 双击复位视角（拖拽模式下禁用，防止误触跳视角）
    threeRenderer.domElement.addEventListener('dblclick',function(){if(_dragMode)return;reset3DCamera();});
    // 右键平移与页面手势冲突（v51 屏蔽菜单仍冲突）→ 禁用右键，改用原生 Ctrl+左键平移
    threeRenderer.domElement.addEventListener('contextmenu',function(e){e.preventDefault();});
    threeControls.mouseButtons.RIGHT=-1;
    threeScene.add(new THREE.AmbientLight(0x4466aa,0.95));
    var dl=new THREE.DirectionalLight(0xffeedd,1.0);dl.position.set(3,5,4);threeScene.add(dl);
    threeScene.add(new THREE.DirectionalLight(0x6688cc,0.45).translateX(-3));
    threeScene.add(new THREE.HemisphereLight(0x99aacc,0x22222a,0.8));
    window._gridBase=null;   // 普通小网格已彻底删除（用户要求，2026-08-12）
    // 环境开启时重建场景后需恢复环境结构（rebuild3D 后 _envFlip 已置 null）
    if(_envOn){try{loadEnv();}catch(e){}}
    // 坐标系轴：红=X(前) 绿=Y(左) 蓝=Z(上)，长 0.6m，标注末端位姿用
    var ax=new THREE.AxesHelper(0.6);ax.position.y=0.62;threeScene.add(ax);
    _threeAxes=ax;ax.visible=_axesOn;
    // Load URDF + STL from HMI server
    fetch('/api/urdf').then(function(r){return r.json();}).then(function(data){
        if(!data||!data.joints)return;
        threeRoot=new THREE.Group();threeScene.add(threeRoot);
        var jd=data.joints,ld=data.links;
        var ch={};for(var jn in jd){var j=jd[jn];if(!ch[j.parent])ch[j.parent]=[];ch[j.parent].push(jn);}
        var loader=new THREE.STLLoader();
        var STL_BASE='/api/mesh/';
        function eq(rpy){if(!rpy||rpy.length<3)return new THREE.Quaternion();
            return new THREE.Quaternion().setFromEuler(new THREE.Euler(rpy[0],rpy[1],rpy[2],'ZYX'));}
        // 夹爪装配（genie02_t0 真实两指夹爪）
        var GRI={base:'gripper_base_link.STL',
            parts:[
                {m:'narrow1_Link.STL', x:[0,-0.0195,0.0565], r:[-2.9951,-1.5708,-0.15964]},
                {m:'narrow2_Link.STL', x:[0,-0.021633,0.07387], r:[-2.9951,-1.5708,-0.15964]},
                {m:'wide1_Link.STL',   x:[0,0.0195,0.0565],  r:[-2.9951,-1.5708,-0.15964]},
                {m:'wide2_Link.STL',   x:[0,0.021633,0.07387],r:[-2.9951,-1.5708,-0.15964]}
            ],
            chain1:{parent:0, parts:[
                {m:'narrow3_Link.STL', x:[0.030852,0.018551,0], r:[0,0,0]},
                {m:'narrow4_Link.STL', x:[0.018118,-0.01574,0], r:[0,0,0]}
            ]},
            chain2:{parent:2, parts:[
                {m:'wide3_Link.STL',   x:[0.030852,-0.018551,0], r:[0,0,0]},
                {m:'wide4_Link.STL',   x:[0.018118,0.01574,0],   r:[0,0,0]}
            ]}};
        function partMaterial(ln){
            var c=0x8899bb,met=0.5,rou=0.5;
            if(/base|chassis|idx01|body/i.test(ln)){c=0x6b7484;met=0.6;rou=0.35;}
            else if(/arm/i.test(ln)){c=0x9aa3b0;met=0.55;rou=0.4;}
            else if(/head|waist|neck/i.test(ln)){c=0xb8c0cc;met=0.45;rou=0.45;}
            else if(/gripper|hand|narrow|wide/i.test(ln)){c=0xd9743b;met=0.3;rou=0.5;}
            else if(/wheel/i.test(ln)){c=0x30363f;met=0.2;rou=0.75;}
            return new THREE.MeshStandardMaterial({color:c,metalness:met,roughness:rou,flatShading:true});
        }
        function gripperMesh(pg,p){
            loader.load(STL_BASE+p.m,function(g){g.computeVertexNormals();
                var m=new THREE.Mesh(g,partMaterial(p.m));
                if(p.x)m.position.set(p.x[0],p.x[1],p.x[2]);
                if(p.r)m.quaternion.copy(eq(p.r));
                pg.add(m);});}
        function buildGripper(ng){
            gripperMesh(ng,{m:GRI.base,x:[0,0,0],r:[0,0,0]});
            var jg=[];var jm=[];
            for(var i=0;i<GRI.parts.length;i++){
                jg[i]=new THREE.Group();
                jg[i].position.set(GRI.parts[i].x[0],GRI.parts[i].x[1],GRI.parts[i].x[2]);
                jg[i].quaternion.copy(eq(GRI.parts[i].r));
                ng.add(jg[i]);
                jm[i]=new THREE.Group();jg[i].add(jm[i]);
                gripperMesh(jm[i],{m:GRI.parts[i].m,x:null,r:null});}
            function chain(parent,parts,segs){
                var cur=jm[parent];
                for(var k=0;k<parts.length;k++){
                    var cg=new THREE.Group();
                    cg.position.set(parts[k].x[0],parts[k].x[1],parts[k].x[2]);
                    cg.quaternion.copy(eq(parts[k].r));
                    cur.add(cg);
                    var mj=new THREE.Group();cg.add(mj);
                    gripperMesh(mj,{m:parts[k].m,x:null,r:null});
                    segs.push(mj);
                    cur=mj;}}
            var nSeg=[],wSeg=[];
            chain(GRI.chain1.parent,GRI.chain1.parts,nSeg);
            chain(GRI.chain2.parent,GRI.chain2.parts,wSeg);
            if(!window._gripperJaws)window._gripperJaws=[];
            window._gripperJaws.push({narrow:[jm[0],jm[1]].concat(nSeg),wide:[jm[2],jm[3]].concat(wSeg)});
        }
        window.setGripperOpen=function(mm){
            if(!window._gripperJaws)return;
            var t;
            if(mm>1.5){t=(mm-35)/85;}else{t=mm;}
            if(t<0)t=0;if(t>1)t=1;
            var a=(1-t)*0.3;
            for(var i=0;i<window._gripperJaws.length;i++){
                var g=window._gripperJaws[i];
                for(var j=0;j<g.narrow.length;j++)g.narrow[j].rotation.z=a;
                for(var j=0;j<g.wide.length;j++)g.wide[j].rotation.z=-a;
            }
        };
        function addMesh(ln,ng,jpath){var lk=ld[ln];
            if(ln=='Link_hand_l'||ln=='Link_hand_r'||ln=='hand_left_base_link'||ln=='hand_right_base_link'){
                if(window._handMode=='hand'){
                    var hm=(ln=='Link_hand_l'||ln=='hand_left_base_link')?'Link_hand_l.STL':'Link_hand_r.STL';
                    loader.load(STL_BASE+hm,function(g){g.computeVertexNormals();
                        var m=new THREE.Mesh(g,partMaterial(hm));
                        m.userData.jpath=jpath;
                        ng.add(m);});
                }else{buildGripper(ng);}
                return;}
            if(!lk||!lk.mesh||!loader)return;
            loader.load(STL_BASE+lk.mesh,function(g){g.computeVertexNormals();
                var m=new THREE.Mesh(g,partMaterial(ln));
                m.scale.set(1,1,1);
                m.userData.jpath=jpath;
                if(lk.origin&&lk.origin.length==3)m.position.set(lk.origin[0],lk.origin[1],lk.origin[2]);
                if(lk.rpy&&lk.rpy.length==3)m.quaternion.copy(eq(lk.rpy));ng.add(m);});}
        function build(pg,ln,jpath){
            jpath=jpath||[];
            var ng=new THREE.Group();pg.add(ng);addMesh(ln,ng,jpath);
            var cj=ch[ln]||[];for(var i=0;i<cj.length;i++){
                var jn=cj[i],j=jd[jn];if(!j||!j.child)continue;
                var jg=new THREE.Group();
                if(j.xyz&&j.xyz.length==3)jg.position.set(j.xyz[0],j.xyz[1],j.xyz[2]);
                if(j.rpy&&j.rpy.length==3)jg.quaternion.copy(eq(j.rpy));ng.add(jg);
                var mg=new THREE.Group();jg.add(mg);
                if(j.type=='revolute'||j.type=='prismatic'||jn=='joint_lift_body'||jn=='joint_body_pitch'||jn=='joint_head_yaw'||jn=='joint_head_pitch'){
                    threeJoints[jn]=mg;mg._prismatic=(j.type=='prismatic'||jn=='joint_lift_body');
                    mg._axis=(j.axis&&j.axis.length==3)?[j.axis[0],j.axis[1],j.axis[2]]:[0,0,1];
                    mg._jname=jn;
                    mg._range=[j.lower!==undefined?j.lower:-3.14,j.upper!==undefined?j.upper:3.14];}
                var jp2=jpath.slice();
                if(threeJoints[jn]===mg)jp2.push(jn);
                build(mg,j.child,jp2);}}
        build(threeRoot,'base_link');
        threeRoot.rotation.x=-Math.PI/2;
        threeRoot.position.y=0.293;
        THREE_LOADED=true;
        syncAxesBtn();   // 模型重建后同步坐标轴按钮文本
    });
    function anim(){requestAnimationFrame(anim);
        // 首页 3D 与操作页 3D 各自独立控制（v104 移除 v100 的视角跟随）
        if(threeControls){threeControls.update();}
        if(threeRenderer&&threeScene&&threeCam)threeRenderer.render(threeScene,threeCam);
        if(threeOpRenderer&&threeScene&&threeOpCam){
            if(threeOpControls)threeOpControls.update();
            threeOpRenderer.render(threeScene,threeOpCam);}
        if(threeTrajRenderer&&threeScene&&threeTrajCam){
            if(threeTrajControls)threeTrajControls.update();
            threeTrajRenderer.render(threeScene,threeTrajCam);}
        if(threeCloudRenderer&&threeScene&&threeCloudCam){
            if(threeCloudControls)threeCloudControls.update();
            threeCloudRenderer.render(threeScene,threeCloudCam);}}
    anim();
    // ===== v108 关节拖拽（首页+操作页共用事件绑定） =====
    bindDragEvents(threeRenderer.domElement, threeCam, threeControls);
    // 操作页镜像视图：按需创建/补齐尺寸（隐藏时 clientWidth=0）
    var resizeOpView=function(){
        var oc=document.getElementById('op-robot-view');
        if(!oc)return;
        if(!threeOpRenderer){
            if(oc.clientWidth>0){
                if(!threeCam||!threeScene){return;}   // 首页 3D 未就绪（隐藏页签时延迟初始化），等就绪后再建
                try{
                    threeOpRenderer=new THREE.WebGLRenderer({antialias:true});
                    threeOpRenderer.setSize(oc.clientWidth,oc.clientHeight);
                    threeOpRenderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
                    threeOpCam=new THREE.PerspectiveCamera(38,oc.clientWidth/oc.clientHeight,0.1,25);
                    threeOpCam.position.copy(threeCam.position);
                    oc.innerHTML='';oc.appendChild(threeOpRenderer.domElement);
                    threeOpControls=new THREE.OrbitControls(threeOpCam,threeOpRenderer.domElement);
                    threeOpControls.target.set(0,0.62,0);
                    threeOpControls.enableDamping=true;
                    threeOpControls.minDistance=0.6;threeOpControls.maxDistance=6;
                    threeOpControls.mouseButtons.RIGHT=-1;
                    threeOpControls.enabled=!_dragMode;
                    threeOpControls.enableZoom=true;
                    threeOpRenderer.domElement.addEventListener('contextmenu',function(e){e.preventDefault();});
                    threeOpRenderer.domElement.addEventListener('dblclick',function(){reset3DCamera();});
                    bindDragEvents(threeOpRenderer.domElement, threeOpCam, threeOpControls);
                }catch(e){
                    threeOpRenderer=null;threeOpCam=null;threeOpControls=null;
                    if(typeof toast=='function')toast('操作页 3D 初始化失败: '+(e&&e.message||e)+'（自动重试）','error');
                }
            }
            return;
        }
        if(oc.clientWidth>0&&(threeOpRenderer.domElement.width!=oc.clientWidth||threeOpRenderer.domElement.height!=oc.clientHeight)){
            threeOpRenderer.setSize(oc.clientWidth,oc.clientHeight);
            threeOpCam.aspect=oc.clientWidth/oc.clientHeight;
            threeOpCam.updateProjectionMatrix();
        }
    };
    window._resizeOpView=resizeOpView;
    setInterval(resizeOpView,1000);
    window.addEventListener('resize',function(){
        if(!c)return;var w2=c.clientWidth,h2=c.clientHeight;
        if(w2>0&&h2>0){threeCam.aspect=w2/h2;threeCam.updateProjectionMatrix();threeRenderer.setSize(w2,h2);}});
}

function drawRobot(){
    if(!robotCtx||!robotCanvas)return;
    var w=robotCanvas.width,h=robotCanvas.height;
    robotCtx.clearRect(0,0,w,h);
    robotCtx.fillStyle='#0a0c10';robotCtx.fillRect(0,0,w,h);
    robotCtx.strokeStyle='#1a1d24';robotCtx.lineWidth=0.5;
    for(var x=0;x<w;x+=30){robotCtx.beginPath();robotCtx.moveTo(x,0);robotCtx.lineTo(x,h);robotCtx.stroke();}
    for(var y=0;y<h;y+=30){robotCtx.beginPath();robotCtx.moveTo(0,y);robotCtx.lineTo(w,y);robotCtx.stroke();}
    var rd=window._lastRobotData||{};
    var cx=w/2,cy=h-30,wp=(rd.waist&&rd.waist.length>0)?rd.waist[0]*Math.PI/180:0;
    var la=rd.left_arm||[];var ra=rd.right_arm||[];
    function seg(x1,y1,l,a,c,w2){
        var x2=x1+Math.sin(a)*l,y2=y1+Math.cos(a)*l;
        robotCtx.strokeStyle=c;robotCtx.lineWidth=w2||4;robotCtx.lineCap='round';
        robotCtx.beginPath();robotCtx.moveTo(x1,y1);robotCtx.lineTo(x2,y2);robotCtx.stroke();
        robotCtx.fillStyle=c;robotCtx.beginPath();robotCtx.arc(x2,y2,3,0,Math.PI*2);robotCtx.fill();
        return {x:x2,y:y2,a:a};
    }
    // Base/pedestal
    robotCtx.fillStyle='#334466';
    robotCtx.fillRect(cx-28,cy-8,56,16);
    robotCtx.fillStyle='#445577';
    robotCtx.fillRect(cx-22,cy+8,44,8);
    // Waist lift (up-down body)
    robotCtx.fillStyle='#4a5a7a';
    robotCtx.fillRect(cx-12,cy-18,24,10);
    // Body with waist pitch rotation
    robotCtx.save();
    robotCtx.translate(cx,cy-18);
    robotCtx.rotate(wp);
    // Torso
    robotCtx.fillStyle='#3a4d6e';
    robotCtx.beginPath();
    robotCtx.moveTo(-20,0);robotCtx.lineTo(20,0);robotCtx.lineTo(22,-50);robotCtx.lineTo(-22,-50);
    robotCtx.closePath();robotCtx.fill();
    robotCtx.fillStyle='#4a6088';
    robotCtx.fillRect(-14,-45,28,18);
    // Head (yaw + pitch)
    var hy=(rd.head&&rd.head.length>0)?rd.head[0]*Math.PI/180:0;
    var hp=(rd.head&&rd.head.length>1)?rd.head[1]*Math.PI/180:0;
    robotCtx.save();
    robotCtx.translate(0,-58);
    robotCtx.rotate(hy);
    robotCtx.fillStyle='#5a7aaa';
    robotCtx.beginPath();robotCtx.arc(0,0,13,0,Math.PI*2);robotCtx.fill();
    robotCtx.fillStyle='#88ccff';
    robotCtx.fillRect(-5,-3,10,3);
    robotCtx.restore();
    // Left arm (7 DOF)
    if(la.length>0){var a=seg(-18,-42,28,la[0]*Math.PI/180-wp,'#5577aa',6);
    if(la.length>1){a=seg(a.x,a.y,24,la[1]*Math.PI/180+a.a,'#4a6d9a',5);
    if(la.length>2){a=seg(a.x,a.y,16,la[2]*Math.PI/180+a.a,'#5577aa',4);
    if(la.length>3){a=seg(a.x,a.y,22,la[3]*Math.PI/180+a.a,'#4a6d9a',4);
    if(la.length>4){a=seg(a.x,a.y,14,la[4]*Math.PI/180+a.a,'#3d5a80',3.5);
    if(la.length>5){a=seg(a.x,a.y,12,la[5]*Math.PI/180+a.a,'#3d5a80',3);
    if(la.length>6){seg(a.x,a.y,10,la[6]*Math.PI/180+a.a,'#556688',3);}}}}}}}
    // Right arm
    if(ra.length>0){var b=seg(18,-42,28,ra[0]*Math.PI/180+wp,'#5577aa',6);
    if(ra.length>1){b=seg(b.x,b.y,24,ra[1]*Math.PI/180+b.a,'#4a6d9a',5);
    if(ra.length>2){b=seg(b.x,b.y,16,ra[2]*Math.PI/180+b.a,'#5577aa',4);
    if(ra.length>3){b=seg(b.x,b.y,22,ra[3]*Math.PI/180+b.a,'#4a6d9a',4);
    if(ra.length>4){b=seg(b.x,b.y,14,ra[4]*Math.PI/180+b.a,'#3d5a80',3.5);
    if(ra.length>5){b=seg(b.x,b.y,12,ra[5]*Math.PI/180+b.a,'#3d5a80',3);
    if(ra.length>6){seg(b.x,b.y,10,ra[6]*Math.PI/180+b.a,'#556688',3);}}}}}}}
    robotCtx.restore();
    // Labels
    robotCtx.fillStyle='#6b7280';robotCtx.font='12px system-ui';
    robotCtx.fillText('左臂J2: '+(la[1]||0).toFixed(1)+'°  右臂J2: '+(ra[1]||0).toFixed(1)+'°',8,18);
    robotCtx.fillText('腰:'+((rd.waist&&rd.waist[0])||0).toFixed(1)+'°',8,34);
}

function setJ3D(n,v,isRad,allowDrag){
    var g=threeJoints[n];if(!g||v===undefined||v===null||isNaN(v))return;
    if(!allowDrag&&(_manualJoints[n]||(_dragMode&&_dragJoint&&n===_dragJoint)))return;   // v108：拖拽过/拖拽中的关节不受实时刷新
    var RAD=Math.PI/180;
    if(g._prismatic){
        g.position.set(0,0,0);
        if(g._axis[2]>0.5)g.position.z=v;
        else if(g._axis[1]>0.5)g.position.y=v;
        else g.position.x=v;
        return;}
    var a=g._axis||[0,0,1];
    if(!isRad)v=v*RAD;
    if(Math.abs(a[0])>0.001||Math.abs(a[1])>0.001||Math.abs(a[2]-1)>0.001){
        g.quaternion.setFromAxisAngle(new THREE.Vector3(a[0],a[1],a[2]).normalize(),v);
    }else{g.rotation.set(0,0,v);}
}

// ===== v108 关节拖拽状态 =====
var _dragMode=false,_dragJoint=null,_dragActive=false,_dragStartX=0,_dragStartY=0,_dragDeg=0,_manualJoints={};
function clampDeg(v,rng){return Math.max(rng[0]*180/Math.PI,Math.min(rng[1]*180/Math.PI,v));}
// 自动方向修正：正方向=绕轴正向旋转时部件切线在屏幕上的投影方向；竖轴关节用横向拖动
var _DRAG_NAME_MAP={
    joint_head_yaw:{d:'x',f:1},      // 头部左右转：横向拖动
    joint_head_pitch:{d:'y',f:1}     // 头部俯仰：上下拖动（实测方向修正）
};
function computeFlip(g){
    try{
        var m=_DRAG_NAME_MAP[g._jname];
        if(m){g._flipAxis=m.d;return m.f;}
        var q=new THREE.Quaternion();g.getWorldQuaternion(q);
        var a=new THREE.Vector3(g._axis[0],g._axis[1],g._axis[2]).applyQuaternion(q).normalize();
        if(g._prismatic){g._flipAxis='y';return a.y>=0?-1:1;}   // 升降：始终上下拖
        var useDx=Math.abs(a.y)>0.7;
        g._flipAxis=useDx?'x':'y';
        var p0=new THREE.Vector3();g.getWorldPosition(p0);
        var pm=new THREE.Vector3(),found=false;
        g.traverse(function(o){
            if(found)return;
            if(o.isMesh&&pm.lengthSq()<0.001){o.getWorldPosition(pm);found=true;}});
        if(!found)pm.copy(p0);
        var tan=new THREE.Vector3().crossVectors(a,pm.sub(p0)).normalize();
        if(useDx)return tan.x>=0?1:-1;
        return tan.y>=0?-1:1;
    }catch(e){return 1;}
}
function resetDragManual(){
    _manualJoints={};
    clearDragSel();
    if(typeof refreshStatus=='function')refreshStatus();
    updateDragInfo('已恢复实时状态（2s 轮询同步真机）');
}
function setDragMode(on){
    _dragMode=on;
    document.querySelectorAll('.drag-btn').forEach(function(b){b.textContent=on?'拖拽: 开':'拖拽: 关';});
    // 拖拽模式下禁用所有 3D 视角移动（左键旋转/平移），改 Shift+左键=转视角、Ctrl+左键=平移
    // 非拖拽模式下禁用 3D 滚轮缩放（滚轮用于页面滚动）
    [threeControls, threeOpControls, threeTrajControls].forEach(function(c){if(c){c.enabled=!on;c.enableZoom=true;}});
    var di=document.getElementById('dragInfo');
    if(di)di.textContent=on?'拖动关节调整 · Shift+拖=转视角 · Ctrl+左键=平移 · 滚轮=缩放 · Alt=反向 · Esc 取消':'开启「拖拽」后拖动关节调整姿态';
    var di2=document.getElementById('dragInfo2');
    if(di2)di2.textContent=on?'拖动关节调整（只改 3D）· 完成后点「应用姿态到真机」· Alt 反向 · Esc 取消':'开启「拖拽」后拖动关节调整姿态，点「应用姿态到真机」下发执行';
    var lg=document.getElementById('dragLegend');
    if(lg)lg.style.display=on?'block':'none';
    if(!on)clearDragSel();
}
// ===== 拖拽姿态 → 真机执行（v138：并行分部位下发，SDK 分通道独立执行无覆盖） =====
function applyPoseToRobot(){
    var keys=Object.keys(_manualJoints);
    if(!keys.length){toast('未拖拽任何关节（先开启拖拽调整姿态）','error');return;}
    var d=window._lastRobotData||{};
    var lmap={},rmap={},headYaw=null,headPitch=null,waistPitch=null,waistLift=null;
    for(var i=0;i<keys.length;i++){
        var jn=keys[i],deg=_manualJoints[jn];
        if(jn.indexOf('left_arm')==0)lmap[parseInt(jn.slice(-1))-1]=deg;
        else if(jn.indexOf('right_arm')==0)rmap[parseInt(jn.slice(-1))-1]=deg;
        else if(jn=='joint_head_yaw')headYaw=deg;
        else if(jn=='joint_head_pitch')headPitch=deg;
        else if(jn=='joint_body_pitch'){waistPitch=null;toast('腰部俯仰已禁用（机械卡点 0.95°，2026-08-10），拖拽的腰部俯仰将不下发','error');}
        else if(jn=='joint_lift_body')waistLift=deg*1000;
    }
    var cmds=[];
    if(Object.keys(lmap).length){
        var lp=(d.left_arm||[0,0,0,0,0,0,0]).slice();
        for(var k in lmap)lp[k]=lmap[k];
        cmds.push(fetch('/api/joints_all',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({side:'left',positions:lp,confirm_large:true})}));
    }
    if(Object.keys(rmap).length){
        var rp=(d.right_arm||[0,0,0,0,0,0,0]).slice();
        for(var k in rmap)rp[k]=rmap[k];
        cmds.push(fetch('/api/joints_all',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({side:'right',positions:rp,confirm_large:true})}));
    }
    if(headYaw!==null||headPitch!==null){
        var hd=d.head||[0,0];
        cmds.push(fetch('/api/head',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({yaw:headYaw!==null?headYaw:hd[0],pitch:headPitch!==null?headPitch:hd[1]})}));
    }
    if(waistPitch!==null||waistLift!==null){
        var wd2=d.waist||[0,0];
        cmds.push(fetch('/api/waist',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pitch:waistPitch!==null?waistPitch:wd2[0],lift:waistLift!==null?waistLift:wd2[1]*1000})}));
    }
    if(!cmds.length){toast('没有可下发的部位','error');return;}
    toast('姿态下发中（'+cmds.length+' 部位并行执行）...','info');
    Promise.all(cmds.map(function(p){return p.then(function(r){return r.json();}).catch(function(){return {error:'网络错误'};});}))
    .then(function(rs){
        var errs=rs.filter(function(x){return x&&x.error;});
        if(errs.length){toast('执行失败: '+errs.map(function(x){return x.error;}).join('; '),'error');return;}
        toast('姿态执行完成','success');
    });
}
function curJointDeg(jn){
    var d=window._lastRobotData||{};
    if(jn=='joint_lift_body')return d.waist?d.waist[1]:0;
    if(jn=='joint_body_pitch')return d.waist?d.waist[0]:0;
    if(jn=='joint_head_yaw')return d.head?d.head[0]:0;
    if(jn=='joint_head_pitch')return d.head?d.head[1]:0;
    if(jn.indexOf('left_arm')==0&&d.left_arm)return d.left_arm[parseInt(jn.slice(-1))-1]||0;
    if(jn.indexOf('right_arm')==0&&d.right_arm)return d.right_arm[parseInt(jn.slice(-1))-1]||0;
    return 0;
}
function setDragSel(jn){
    clearDragSel();
    _dragJoint=jn;
    _dragDeg=curJointDeg(jn);
    var g=threeJoints[jn];
    if(g){
        if(g._flip===undefined)g._flip=computeFlip(g);
        highlightJoint(jn,0x55ff88);
    }
    var di=document.getElementById('dragInfo');
    if(di)di.textContent=jn+' = '+((g&&g._prismatic)?(_dragDeg*1000).toFixed(0)+'mm':_dragDeg.toFixed(1)+'°')+'（按住拖动微调，Esc 取消）';
}
var _hlMeshes=[];
function highlightJoint(jn,color){
    var g=threeJoints[jn];if(!g)return;
    g.traverse(function(o){
        if(o.isMesh&&o.material&&o.material.emissive){
            if(o.userData._em===undefined)o.userData._em=o.material.emissive.getHex();
            if(o.userData._hl===undefined){o.userData._hl=1;_hlMeshes.push(o);}
            o.material.emissive.setHex(color);}});
}
function restoreJointHighlight(jn){
    var g=threeJoints[jn];
    if(g)g.traverse(function(o){
        if(o.isMesh&&o.material&&o.material.emissive&&o.userData._em!==undefined){
            o.material.emissive.setHex(o.userData._em);
            delete o.userData._em;
            delete o.userData._hl;}});
}
function clearDragSel(){
    for(var i=0;i<_hlMeshes.length;i++){
        var o=_hlMeshes[i];
        if(o.material&&o.material.emissive&&o.userData._em!==undefined){
            o.material.emissive.setHex(o.userData._em);
            delete o.userData._em;}
        delete o.userData._hl;
    }
    _hlMeshes=[];
    _dragJoint=null;
    _dragActive=false;
}
document.addEventListener('keydown',function(e){
    if(e.key=='Escape'&&_dragMode)clearDragSel();
});
setTimeout(loadEnvMaps,1200);

// ===== v108 3D 环境：SLAM 栅格地图 → 3D 障碍墙 + 机器人定位 =====
var _envOn=false,_envGroup=null,_envTimer=null,_envState=0,_envPose=null,_envMapsLoaded=false,_envWallsBounds=null,_envFlip=null;
var _navPickOn=false, _navMarker=null;
function togglePickNav(){
    _navPickOn=!_navPickOn;
    var b=document.getElementById('pickNavBtn');
    if(b)b.textContent='选取目标点: '+(_navPickOn?'开':'关');
    // 环境已开启时立即绑定/解绑
    try{
        if(threeOpRenderer&&threeOpRenderer.domElement){
            threeOpRenderer.domElement.onclick=_navPickOn&&_envOn?function(e){pickNavTarget(e,threeOpCam,threeOpRenderer.domElement);}:null;
        }
        if(threeRenderer&&threeRenderer.domElement){
            threeRenderer.domElement.onclick=_navPickOn&&_envOn?function(e){pickNavTarget(e,threeCam,threeRenderer.domElement);}:null;
        }
    }catch(e){}
    if(!_navPickOn)clearNavMarker();
    if(_navPickOn&&typeof toast=='function')toast('选取目标点已开启：点击 3D 地图地面设置导航目标','info');
}
function pickNavTarget(e,cam,dom){
    // 3D 点选：射线与地面平面(y=0)求交 → 世界坐标 → 地图坐标 → 填入导航
    if(!dom)return;
    var rect=dom.getBoundingClientRect();
    if(!rect.width)return;
    var ndc=new THREE.Vector2(((e.clientX-rect.left)/rect.width)*2-1,-((e.clientY-rect.top)/rect.height)*2+1);
    var ray=new THREE.Raycaster();
    ray.setFromCamera(ndc,cam);
    var plane=new THREE.Plane(new THREE.Vector3(0,1,0),0);
    var pt=new THREE.Vector3();
    if(!ray.ray.intersectPlane(plane,pt))return;
    var mx=pt.x, my=-pt.z;
    var nx=document.getElementById('navX'),ny=document.getElementById('navY');
    if(nx){nx.value=mx.toFixed(2);nx.setAttribute('data-user','1');}
    if(ny){ny.value=my.toFixed(2);ny.setAttribute('data-user','1');}
    showNavMarker(mx,my);
    if(typeof toast=='function')toast('目标点已设置: ('+mx.toFixed(2)+', '+my.toFixed(2)+') — 去导航卡片点「导航到目标点」执行','success');
}
function showNavMarker(mx,my){
    if(!threeScene)return;
    if(!_navMarker){
        _navMarker=new THREE.Mesh(new THREE.SphereGeometry(0.08,12,12),new THREE.MeshBasicMaterial({color:0x22ff88}));
        _navMarker.userData.navMarker=true;
    }
    // 环境翻转容器内显示时需抵消镜像（容器 scale.x=-1 → 内部 x 与世界 x 相反）
    var flip=_envFlip&&_envFlip.parent&&_envFlip.scale.x<0;
    if(flip){
        if(_navMarker.parent!==_envFlip){_envFlip.add(_navMarker);}
        _navMarker.position.set(-mx,0.35,-my);
    }else{
        if(_navMarker.parent!==threeScene){threeScene.add(_navMarker);}
        _navMarker.position.set(mx,0.35,-my);
    }
    _navMarker.visible=true;
}
function clearNavMarker(){
    if(_navMarker)_navMarker.visible=false;
}
function loadEnvMaps(){
    if(_envMapsLoaded)return;
    _envMapsLoaded=true;
    fetch('/api/maps').then(function(r){return r.json();}).then(function(d){
        var sel=document.getElementById('envMapSel');
        if(!sel||!d||!d.maps)return;
        sel.innerHTML='<option value="">选择地图…</option>';
        d.maps.forEach(function(m){
            var o=document.createElement('option');
            o.value=m.id;
            o.textContent=m.name;
            sel.appendChild(o);});
    }).catch(function(){});
}
function clearEnvWalls(){
    if(_envGroup){
        for(var i=_envGroup.children.length-1;i>=0;i--){
            var o=_envGroup.children[i];
            if(o.userData&&o.userData.envWall){_envGroup.remove(o);if(o.geometry)o.geometry.dispose();}}
    }
}
function switchEnvMap(){
    var sel=document.getElementById('envMapSel');
    if(!sel||!sel.value)return;
    var mapName=sel.options[sel.selectedIndex]?sel.options[sel.selectedIndex].textContent:'';
    var mid=parseInt(sel.value);
    if(typeof toast=='function')toast('地图切换中…','info');
    switchMapWithRetry(mid,function(ok){
        if(!ok)return;
        _envState=0;
        clearEnvWalls();
        removeCloudPoints();
        if(_envOn)loadEnv();
        loadCloudForMap(sel.value,mapName);   // 点云与地图联动：自动加载同名点云
    });
}
function envFlipSync(){
    // 3D 环境方向跟随 2D 地图翻转设置（_mapFlipX），保证两视图方向一致
    if(_envFlip)_envFlip.scale.x=_mapFlipX?-1:1;
}
function toggleEnv(){
    _envOn=!_envOn;
    var b=document.getElementById('envBtn');if(b)b.textContent=_envOn?'环境: 开':'环境: 关';
    // 目标点选取绑定：环境开启时操作页/首页 3D 支持点击选目标
    try{
        if(threeOpRenderer&&threeOpRenderer.domElement){
            threeOpRenderer.domElement.onclick=_envOn&&_navPickOn?function(e){pickNavTarget(e,threeOpCam,threeOpRenderer.domElement);}:null;
        }
        if(threeRenderer&&threeRenderer.domElement){
            threeRenderer.domElement.onclick=_envOn&&_navPickOn?function(e){pickNavTarget(e,threeCam,threeRenderer.domElement);}:null;
        }
    }catch(e){}
    if(!_envOn)clearNavMarker();
    if(_envOn){
        // 环境模式：放宽相机裁剪与缩放范围（地图跨度 ~59m）
        try{
        if(threeCam){threeCam.far=400;threeCam.updateProjectionMatrix();}
        if(threeControls){threeControls.maxDistance=200;}
        if(!_envFlip){
            _envFlip=new THREE.Group();threeScene.add(_envFlip);
            envFlipSync();
        }
        if(!_envGroup){
            _envGroup=new THREE.Group();_envFlip.add(_envGroup);
        }
        if(!_envPose&&threeRoot){
            _envPose=new THREE.Group();_envFlip.add(_envPose);
            _envPose.add(new THREE.GridHelper(60,60,0x2a3355,0x1a2138));   // 网格跟随机器人（局部地面），墙固定地图系
            threeScene.remove(threeRoot);
            threeRoot.position.set(0,0.293,0);
            _envPose.add(threeRoot);
        }
        var ei=document.getElementById('envInfo');
        if(ei){ei.style.display='block';ei.textContent='环境初始化: scene='+(!!threeScene)+' root='+(!!threeRoot)+' 等待地图…';}
        }catch(err){
            var ei3=document.getElementById('envInfo');
            if(ei3){ei3.style.display='block';ei3.textContent='环境初始化失败: '+(err&&err.message||err);}
            _envOn=false;var bb=document.getElementById('envBtn');if(bb)bb.textContent='环境: 关';
            return;
        }
        loadEnv();
        if(!_envTimer)_envTimer=setInterval(loadEnv,2000);
    }else{
        if(_envTimer){clearInterval(_envTimer);_envTimer=null;}
        var ei2=document.getElementById('envInfo');
        if(ei2)ei2.style.display='none';
        clearEnvWalls();
        _envState=0;
        _envWallsBounds=null;
        if(threeCam){threeCam.far=25;threeCam.updateProjectionMatrix();}
        if(threeControls){threeControls.maxDistance=6;}
        if(_envPose&&threeRoot){
            _envPose.remove(threeRoot);
            threeRoot.position.set(0,0.293,0);threeRoot.rotation.set(-Math.PI/2,0,0);
            threeScene.add(threeRoot);
        }
        _envPose=null;
        reset3DCamera();
    }
}
function loadEnv(){
    if(!_envOn||!threeRoot)return;
    if(!_envFlip){
        _envFlip=new THREE.Group();
        if(threeScene)threeScene.add(_envFlip);
        envFlipSync();
    }
    if(!_envGroup){
        _envGroup=new THREE.Group();
        if(_envFlip)_envFlip.add(_envGroup);
    }
    if(!_envPose&&threeScene){
        _envPose=new THREE.Group();_envFlip.add(_envPose);
        _envPose.add(new THREE.GridHelper(60,60,0x2a3355,0x1a2138));   // 网格跟随机器人（局部地面），墙固定地图系
        threeScene.remove(threeRoot);
        threeRoot.position.set(0,0.293,0);
        _envPose.add(threeRoot);
    }
    if(!_envState){
        var sel=document.getElementById('envMapSel');
        var mid=(sel&&sel.value)?sel.value:'1';
        var eiS=document.getElementById('envInfo');
        if(eiS)eiS.textContent='环境加载中: 地图 id='+mid+' …';
        fetch('/api/map_png?map_id='+encodeURIComponent(mid)).then(function(r){return r.json();}).then(function(d){
            if(d&&d.cells&&!_envState){buildEnvFromCells(d);_envState=1;}
            else if(d&&d.error&&typeof toast=='function')toast('环境: '+d.error,'error');
            else if(!d.cells&&typeof toast=='function')toast('环境: 地图数据为空（cells=0）','error');
        }).catch(function(e){if(typeof toast=='function')toast('环境请求失败: '+(e&&e.message||e),'error');});
    }
    fetch('/api/map').then(function(r){return r.json();}).then(function(d){
        if(!d||d.error)return;
        var rp=d.robot||{};
        window._lastEnvRobot=rp;
        if(_envPose){
            // 3D z=+地图y（与 2D 翻转显示一致，屏幕上方=地图y+）
            _envPose.position.set(+(rp.x||0),0,+(rp.y||0));
            _envPose.rotation.y=-(+(rp.angle||0));
        }
        var ei=document.getElementById('envInfo');
        if(ei){
            var txt='位姿 x='+(+(rp.x||0)).toFixed(2)+' y='+(+(rp.y||0)).toFixed(2)+' 航向='+(+(rp.angle||0)*180/Math.PI).toFixed(0)+'°';
            // 定位置信度：>0 说明已定位到地图（重定位生效）；0 说明还是 odom 原始值
            var conf=+(rp.conf||0);
            if(conf>0){txt+=' 定位置信度 '+conf.toFixed(0);}
            // 坐标对齐检测：机器人是否在当前地图范围内（未重定位时 agv 是 odom 值，会偏离地图几十米）
            if(_envWallsBounds){
                var bx=_envWallsBounds;
                var inb=rp.x>=bx.minx&&rp.x<=bx.maxx&&rp.y>=bx.miny&&rp.y<=bx.maxy;
                if(!inb){
                    txt+=' ⚠ 不在当前地图范围内（未重定位？）— 请到导航页输入机器人在地图中的坐标执行「重定位」';
                    ei.style.color='#fbbf24';
                }else{ei.style.color='#60a5fa';}
            }
            ei.textContent=txt;
        }
    }).catch(function(){});
}
function envFitView(){
    // 环境加载后自适应视角：按墙体包围盒拉远相机看全景
    var g=_envGroup,minx=1e9,maxx=-1e9,minz=1e9,maxz=-1e9;
    if(g)for(var i=0;i<g.children.length;i++){
        var o=g.children[i];
        if(!o||!o.userData||!o.userData.envWall)continue;
        var box=new THREE.Box3().setFromObject(o);
        minx=Math.min(minx,box.min.x);maxx=Math.max(maxx,box.max.x);
        minz=Math.min(minz,box.min.z);maxz=Math.max(maxz,box.max.z);
    }
    if(minx===1e9){minx=-5;maxx=5;minz=-5;maxz=5;}
    var cxm=(minx+maxx)/2, czm=(minz+maxz)/2;
    var size=Math.max(maxx-minx,maxz-minz,8);
    var dist=size*0.9;
    var views=[[threeCam,threeControls],[threeOpCam,threeOpControls],[threeTrajCam,threeTrajControls],[threeCloudCam,threeCloudControls]];
    for(var v=0;v<views.length;v++){
        var c=views[v][0],ct=views[v][1];
        if(!c)continue;
        c.position.set(cxm,size*0.6,czm+dist);
        c.lookAt(cxm,0.5,czm);
        if(ct){ct.target.set(cxm,0.5,czm);ct.maxDistance=Math.max(40,size*2.2);ct.update&&ct.update();}
    }
}
function buildEnvFromCells(d){
    try{
        clearEnvWalls();
        var RES=d.res||0.02, ox=(d.x_mm||0)/1000, oy=(d.y_mm||0)/1000;
        var step=d.step||1;
        var cells=d.cells||[];
        if(!cells.length){if(typeof toast=='function')toast('地图无墙数据（栅格为空）','error');return;}
        if(typeof toast=='function')toast('环境: 加载墙体 '+cells.length+' 个，请稍候…','info');
        var WH=0.8;   // 墙体高度 0.8m（2026-08-10 指定）
        var box=new THREE.BoxGeometry(RES*step,WH,RES*step);
        var mat=new THREE.MeshStandardMaterial({color:0x556077,metalness:0.1,roughness:0.7});
        var inst=new THREE.InstancedMesh(box,mat,cells.length);
        var m4=new THREE.Matrix4();
        var pos=new THREE.Vector3();
        var Hpx=d.h_px||Math.round((d.height_mm||0)/1000/RES);
        for(var i=0;i<cells.length;i++){
            // 行 v=0(图片顶部) 对应地图 y 最大 → my=oy+(Hpx-v)*RES；3D z=+my（与 2D 翻转显示一致，屏幕上方=地图y+）
            pos.set(ox+(cells[i][0]+0.5)*RES,WH/2,oy+(Hpx-cells[i][1]-0.5)*RES);
            m4.setPosition(pos);
            inst.setMatrixAt(i,m4);
        }
        inst.instanceMatrix.needsUpdate=true;
        inst.userData.envWall=true;
        _envGroup.add(inst);
        // 记录墙体地图范围（用于机器人坐标对齐检测）
        _envWallsBounds={minx:ox,miny:oy,maxx:ox+d.width_mm/1000,maxy:oy+d.height_mm/1000};
        envFitView();
        var eiF=document.getElementById('envInfo');
        if(eiF)eiF.textContent='环境已加载: 墙 '+cells.length+' 个';
        if(typeof toast=='function')toast('环境: 墙 '+cells.length+' 个（'+(RES*step*1000).toFixed(0)+'mm 采样）','success');
    }catch(e){if(typeof toast=='function')toast('环境错误: '+e,'error');}
}
function buildEnvWalls(d){
    var w=+d.width||0,h=+d.height||0,res=+d.resolution||0.05;
    if(!w||!h)return;
    var ox=+(d.origin_x||0),oy=+(d.origin_y||0),data=d.data||[];
    var step=1;
    if(w*h>160000)step=2;
    if(w*h>640000)step=3;
    var cells=[];
    for(var r=0;r<h;r+=step){
        var row=r*w;
        for(var c=0;c<w;c+=step){
            if(data[row+c]>50)cells.push(c,r);
        }
    }
    if(!cells.length)return;
    var box=new THREE.BoxGeometry(res*step,0.5,res*step);
    var mat=new THREE.MeshStandardMaterial({color:0x2a3140,metalness:0.2,roughness:0.85});
    var inst=new THREE.InstancedMesh(box,mat,cells.length);
    var m4=new THREE.Matrix4();
    for(var i=0;i<cells.length;i++){
        var x=ox+(cells[i][0]+0.5)*res;
        // OccupancyGrid 行 r=0(顶部) 对应地图 y 最大 → my=oy+(h-r)*res；3D z=+my
        var z=oy+(h-(cells[i][1]+0.5))*res;
        m4.makeTranslation(x,0.25,z);
        inst.setMatrixAt(i,m4);
    }
    inst.userData.envWall=true;
    _envGroup.add(inst);
}
function update3DRobot(d){
    if(!d)return;
    window._lastRobotData=d;
    if(_trajPreviewOn)return;   // v139：轨迹预览/回放同步中冻结 3D 实时刷新
    if(robotCanvas)drawRobot();
    if(!threeJoints||!Object.keys(threeJoints).length)return;
    try{
        setJ3D('joint_lift_body',d.waist[1]);
        setJ3D('joint_body_pitch',d.waist[0]);
        setJ3D('joint_head_yaw',d.head[0]);
        setJ3D('joint_head_pitch',d.head[1]);
        var LN=['left_arm_joint1','left_arm_joint2','left_arm_joint3',
                'left_arm_joint4','left_arm_joint5','left_arm_joint6',
                'left_arm_joint7'];
        var RN=['right_arm_joint1','right_arm_joint2','right_arm_joint3',
                'right_arm_joint4','right_arm_joint5','right_arm_joint6',
                'right_arm_joint7'];
        for(var i=0;i<7;i++){
            if(d.left_arm)setJ3D(LN[i],d.left_arm[i]);
            if(d.right_arm)setJ3D(RN[i],d.right_arm[i]);}
        if(d.gripper){try{setGripperOpen((d.gripper[0]+d.gripper[1])/2);}catch(e){}}
    }catch(e){}
}

// ===== v139 3D 深度点云建图（head_depth → 世界点云 → Points 渲染，按地图名存取联动）=====
var _cloudOn=false, _cloudTimer=null, _cloudPoints=null, _cloudHistLoaded=false;
var threeCloudRenderer=null, threeCloudCam=null, threeCloudControls=null, _cloudViewInit=false;
function initCloudView(){
    var c=document.getElementById('cloud-3d-view');
    if(!c)return;
    if(!threeScene||!threeJoints||!Object.keys(threeJoints).length){setTimeout(initCloudView,500);return;}
    if(_cloudViewInit){
        if(c.clientWidth>0&&threeCloudRenderer&&(threeCloudRenderer.domElement.width!=c.clientWidth||threeCloudRenderer.domElement.height!=c.clientHeight)){
            threeCloudRenderer.setSize(c.clientWidth,c.clientHeight);
            threeCloudCam.aspect=c.clientWidth/c.clientHeight;threeCloudCam.updateProjectionMatrix();
        }
        return;
    }
    if(c.clientWidth<=0)return;
    _cloudViewInit=true;
    threeCloudRenderer=new THREE.WebGLRenderer({antialias:true});
    threeCloudRenderer.setSize(c.clientWidth,c.clientHeight);
    threeCloudRenderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
    threeCloudCam=new THREE.PerspectiveCamera(45,c.clientWidth/c.clientHeight,0.1,400);
    threeCloudCam.position.set(5,4,7);threeCloudCam.lookAt(0,0.5,0);
    c.innerHTML='';c.appendChild(threeCloudRenderer.domElement);
    threeCloudControls=new THREE.OrbitControls(threeCloudCam,threeCloudRenderer.domElement);
    threeCloudControls.target.set(0,0.5,0);threeCloudControls.enableDamping=true;
    threeCloudControls.minDistance=0.5;threeCloudControls.maxDistance=200;
    threeCloudControls.mouseButtons.RIGHT=-1;
    threeCloudRenderer.domElement.addEventListener('contextmenu',function(e){e.preventDefault();});
    syncCloudUI();
    refreshCloudList();
}
function toggleCloud(){
    if(_cloudOn){
        _cloudOn=false;
        _cloudHistLoaded=false;
        if(_cloudTimer){clearInterval(_cloudTimer);_cloudTimer=null;}
        removeCloudPoints();
        var b=document.getElementById('cloudBtn');
        if(b)b.textContent='点云: 关';
        fetch('/api/cloud_stop',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})
        .then(function(r){return r.json();}).then(function(d){toast(d.message||d.error,d.error?'error':'success');});
        return;
    }
    // 记录模式：配合建图/扫描累积，保存后与地图联动
    fetch('/api/cloud_start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({record:true})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(d.error)return;
        _cloudOn=true;
        _cloudHistLoaded=false;
        var b=document.getElementById('cloudBtn');
        if(b)b.textContent='点云: 开（记录中）';
        pollCloud();
        if(!_cloudTimer)_cloudTimer=setInterval(pollCloud,3000);
    });
}
function cloudClear(){
    if(!_cloudOn){toast('先开启点云采集','error');return;}
    _cloudHistLoaded=false;
    removeCloudPoints();
    fetch('/api/cloud_clear',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})
    .then(function(r){return r.json();}).then(function(d){toast(d.message||d.error,d.error?'error':'success');});
}
function cloudSave(){
    var name='';
    var sel=document.getElementById('envMapSel');
    if(sel&&sel.value)name=sel.value;
    var nm=prompt('点云保存名（同名自动合并追加，可多区域分次扫描）:',name||('cloud_'+Math.floor(Date.now()/1000)));
    if(!nm)return;
    fetch('/api/cloud_save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:nm})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(!d.error){
            refreshCloudList();
            _cloudHistLoaded=true;
            fetch('/api/cloud_load?name='+encodeURIComponent(nm)).then(function(r){return r.json();}).then(function(dd){
                if(!dd.error&&dd.points)buildCloudPoints(dd.points);
            }).catch(function(){});
        }
    }).catch(function(){toast('保存失败','error');});
}
function refreshCloudList(){
    fetch('/api/cloud_list').then(function(r){return r.json();}).then(function(d){
        var sel=document.getElementById('cloudLoadSel');
        if(!sel)return;
        var cur=sel.value;
        sel.innerHTML='<option value="">点云…</option>';
        (d.clouds||[]).forEach(function(c){
            var o=document.createElement('option');
            o.value=c.name;o.textContent=c.name;
            sel.appendChild(o);
        });
        if(cur)sel.value=cur;
    }).catch(function(){});
}
function cloudLoadFromSel(){
    var sel=document.getElementById('cloudLoadSel');
    var name=sel?sel.value:'';
    if(!name)return;
    fetch('/api/cloud_load?name='+encodeURIComponent(name)).then(function(r){return r.json();}).then(function(d){
        if(d.error){toast(d.error,'error');return;}
        buildCloudPoints(d.points);
        toast('点云已加载: '+name+'（'+d.n+' 点）','success');
    }).catch(function(){toast('加载失败','error');});
}
function cloudDelete(){
    var sel=document.getElementById('cloudLoadSel');
    var name=sel?sel.value:'';
    if(!name){toast('先选择要删除的点云','error');return;}
    if(!confirm('确认删除点云 "'+name+'"？不可恢复'))return;
    fetch('/api/cloud_delete',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(!d.error){
            refreshCloudList();
            removeCloudPoints();
            _cloudHistLoaded=false;
        }
    }).catch(function(){toast('删除失败','error');});
}
// 环境联动：切换地图时自动加载同名点云
function loadCloudForMap(mid,name){
    if(!name){name=mid;}
    fetch('/api/cloud_load?name='+encodeURIComponent(name)).then(function(r){return r.json();}).then(function(d){
        if(d.error||!d.points||!d.points.length){return;}
        buildCloudPoints(d.points);
        toast('已叠加点云: '+name+'（'+d.n+' 点）','success');
    }).catch(function(){});
}
function pollCloud(){
    if(!_cloudOn)return;
    if(_cloudHistLoaded)return;
    fetch('/api/cloud').then(function(r){return r.json();}).then(function(d){
        if(d.error||!d.points)return;
        buildCloudPoints(d.points);
        var ei=document.getElementById('envInfo');
        if(ei)ei.textContent='点云: '+d.n+' 点';
    }).catch(function(){});
}
function buildCloudPoints(pts){
    if(!threeScene)return;
    if(!_cloudPoints){
        var geo=new THREE.BufferGeometry();
        _cloudPoints=new THREE.Points(geo,new THREE.PointsMaterial({size:0.03,vertexColors:true}));
        _cloudPoints.frustumCulled=false;
        threeScene.add(_cloudPoints);
        applyCloudCal();
    }
    var n=pts.length;
    var pos=new Float32Array(n*3);
    var col=new Float32Array(n*3);
    for(var i=0;i<n;i++){
        pos[i*3]=pts[i][0];pos[i*3+1]=pts[i][2];pos[i*3+2]=-pts[i][1];
        var hh=pts[i][2];
        var t=Math.max(0,Math.min(1,(hh-0.1)/2.0));
        col[i*3]=0.2+0.8*t;col[i*3+1]=0.9-0.3*t;col[i*3+2]=1.0-0.7*t;
    }
    var g=_cloudPoints.geometry;
    g.setAttribute('position',new THREE.BufferAttribute(pos,3));
    g.setAttribute('color',new THREE.BufferAttribute(col,3));
    g.attributes.position.needsUpdate=true;
    g.attributes.color.needsUpdate=true;
    g.setDrawRange(0,n);
}
function applyCloudCal(){
    if(!_cloudPoints)return;
    try{
        var yaw=parseFloat(localStorage.getItem('cloudYaw')||'0')||0;
        var z=parseFloat(localStorage.getItem('cloudZ')||'0')||0;
        var x=parseFloat(localStorage.getItem('cloudX')||'0')||0;
        var y=parseFloat(localStorage.getItem('cloudY')||'0')||0;
        var s=parseFloat(localStorage.getItem('cloudScale')||'1')||1;
        _cloudPoints.rotation.y=yaw*Math.PI/180;
        _cloudPoints.position.set(x,y,z);
        _cloudPoints.scale.set(s,1,1);
    }catch(e){}
}
function setCloudPos(){
    var ey=document.getElementById('cloudYawCal'),ez=document.getElementById('cloudZCal'),ex=document.getElementById('cloudXCal'),ey2=document.getElementById('cloudYCal'),es=document.getElementById('cloudScaleCal');
    var yaw=ey?parseFloat(ey.value)||0:0;
    var z=ez?(parseFloat(ez.value)||0)/100:0;
    var x=ex?(parseFloat(ex.value)||0)/100:0;
    var y=ey2?(parseFloat(ey2.value)||0)/100:0;
    var s=es?((parseFloat(es.value)||100)/100):1;
    var vy=document.getElementById('cloudYawVal');if(vy)vy.textContent=yaw+'°';
    var vz=document.getElementById('cloudZVal');if(vz)vz.textContent=z.toFixed(2)+'m';
    var vx=document.getElementById('cloudXVal');if(vx)vx.textContent=x.toFixed(2)+'m';
    var vy2=document.getElementById('cloudYVal');if(vy2)vy2.textContent=y.toFixed(2)+'m';
    var vs=document.getElementById('cloudScaleVal');if(vs)vs.textContent=s.toFixed(2)+'×';
    if(_cloudPoints){_cloudPoints.rotation.y=yaw*Math.PI/180;_cloudPoints.position.set(x,y,z);_cloudPoints.scale.set(s,1,1);}
    try{localStorage.setItem('cloudYaw',String(yaw));localStorage.setItem('cloudZ',String(z));localStorage.setItem('cloudX',String(x));localStorage.setItem('cloudY',String(y));localStorage.setItem('cloudScale',String(s));}catch(e){}
}
function syncCloudUI(){
    try{
        var m={cloudYawCal:'cloudYaw',cloudZCal:'cloudZ',cloudXCal:'cloudX',cloudYCal:'cloudY',cloudScaleCal:'cloudScale'};
        for(var id in m){
            var el=document.getElementById(id);
            if(!el)continue;
            var v=parseFloat(localStorage.getItem(m[id]));
            if(isNaN(v))continue;
            if(id=='cloudYawCal'){el.value=String(v);}
            else if(id=='cloudScaleCal'){el.value=String(Math.round(v*100));}
            else{el.value=String(Math.round(v*100));}
        }
    }catch(e){}
}
function removeCloudPoints(){
    if(_cloudPoints){
        threeScene.remove(_cloudPoints);
        _cloudPoints.geometry.dispose();
        _cloudPoints.material.dispose();
        _cloudPoints=null;
    }
}

// ===== v139 轨迹模块：3D 关键帧编辑器 / 3D 预览 / 真机回放同步 =====
var _trajPreviewOn=false, _trajViewInit=false, _trajKeys=[], _trajPreviewTimer=null,
    _trajPreviewFrames=null, _trajPreviewIdx=0, _trajMode='frame', _trajPlaying=false, _trajPollTimer=null;
var threeTrajRenderer=null, threeTrajCam=null, threeTrajControls=null;
var _trajHome=null;
// ===== 底盘 3D 可视化（v139：预览/回放时机器人整体跟随 chassis 帧 + 路径线）=====
var _trajBaseQ=null, _trajPathLine=null, _trajChassisActive=false, _trajChassisCur=null;
function setChassisPos3D(){
    var x=parseFloat(document.getElementById('trajChX').value)||0;
    var y=parseFloat(document.getElementById('trajChY').value)||0;
    var th=parseFloat(document.getElementById('trajChTh').value)||0;
    _trajChassisActive=true;
    _trajChassisCur=[x,y,th*Math.PI/180];
    applyChassisTo3D(_trajChassisCur);
    updateTrajInfo('底盘已移动至 ('+x+', '+y+', '+th+'°) — 之后捕获的关键帧将记录底盘位');
}
function curChassis(){
    if(!_trajChassisActive||!_trajChassisCur)return null;
    return _trajChassisCur;
}
function applyChassisTo3D(c){
    if(!c||!threeRoot)return;
    if(!_trajBaseQ)_trajBaseQ=new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI/2,0,0));
    threeRoot.position.set(c[0],0.293,c[1]);
    var q=new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0,1,0),c[2]);
    threeRoot.quaternion.copy(q.multiply(_trajBaseQ));
}
function resetChassis3D(){
    if(!threeRoot)return;
    if(_trajBaseQ)threeRoot.quaternion.copy(_trajBaseQ);
    else threeRoot.rotation.x=-Math.PI/2;
    threeRoot.position.set(0,0.293,0);
}
function resetChassisState(){
    _trajChassisActive=false;
    _trajChassisCur=null;
    resetChassis3D();
}
function drawTrajPath(frames){
    clearTrajPath();
    if(!frames||!threeScene)return;
    var pts=[];
    for(var i=0;i<frames.length;i++){
        var c=frames[i].chassis;
        if(c)pts.push(new THREE.Vector3(c[0],0.02,c[1]));
    }
    if(pts.length<2)return;
    _trajPathLine=new THREE.Line(
        new THREE.BufferGeometry().setFromPoints(pts),
        new THREE.LineBasicMaterial({color:0x34d399}));
    threeScene.add(_trajPathLine);
}
function clearTrajPath(){
    if(_trajPathLine){
        threeScene.remove(_trajPathLine);
        _trajPathLine.geometry.dispose();
        _trajPathLine.material.dispose();
        _trajPathLine=null;
    }
}
function initTrajView(){
    var c=document.getElementById('traj-robot-view');
    if(!c)return;
    if(!threeScene||!threeJoints||!Object.keys(threeJoints).length){setTimeout(initTrajView,500);return;}
    if(_trajViewInit){ensureTrajRendererSize(c);return;}
    _trajViewInit=true;
    ensureTrajRendererSize(c);
}
function ensureTrajRendererSize(c){
    if(!threeTrajRenderer){
        if(c.clientWidth<=0)return;
        try{
            threeTrajRenderer=new THREE.WebGLRenderer({antialias:true});
            threeTrajRenderer.setSize(c.clientWidth,c.clientHeight);
            threeTrajRenderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
            threeTrajCam=new THREE.PerspectiveCamera(38,c.clientWidth/c.clientHeight,0.1,25);
            threeTrajCam.position.set(1.6,0.9,2.2);threeTrajCam.lookAt(0,0.62,0);
            c.innerHTML='';c.appendChild(threeTrajRenderer.domElement);
            threeTrajControls=new THREE.OrbitControls(threeTrajCam,threeTrajRenderer.domElement);
            threeTrajControls.target.set(0,0.62,0);threeTrajControls.enableDamping=true;
            threeTrajControls.minDistance=0.6;threeTrajControls.maxDistance=6;
            threeTrajControls.enabled=!_dragMode;
            threeTrajControls.enableZoom=true;
            threeTrajControls.mouseButtons.RIGHT=-1;
            threeTrajRenderer.domElement.addEventListener('contextmenu',function(e){e.preventDefault();});
            threeTrajRenderer.domElement.addEventListener('dblclick',function(){if(_dragMode)return;reset3DCamera();});
            bindDragEvents(threeTrajRenderer.domElement, threeTrajCam, threeTrajControls);
            if(window._lastRobotData)update3DRobot(window._lastRobotData);
        }catch(e){
            threeTrajRenderer=null;threeTrajCam=null;threeTrajControls=null;
            var ei=document.getElementById('trajEditInfo');
            if(ei)ei.textContent='3D 初始化失败: '+e.message+'（自动重试中）';
            setTimeout(function(){try{ensureTrajRendererSize(c);}catch(e2){}},2000);
            return;
        }
    }
    if(threeTrajRenderer.domElement.width!=c.clientWidth||threeTrajRenderer.domElement.height!=c.clientHeight){
        threeTrajRenderer.setSize(c.clientWidth,c.clientHeight);
        threeTrajCam.aspect=c.clientWidth/c.clientHeight;threeTrajCam.updateProjectionMatrix();
    }
}
function updateTrajInfo(t){
    var el=document.getElementById('trajEditInfo');
    if(el)el.textContent=t;
    var gi=document.getElementById('trajGenInfo');
    if(gi&&t.indexOf('关键帧')<0)gi.textContent=t;
}
function snapPose(){
    var d=window._lastRobotData||{};
    var la=(d.left_arm||[0,0,0,0,0,0,0]).slice();
    var ra=(d.right_arm||[0,0,0,0,0,0,0]).slice();
    var head=(d.head||[0,0]).slice(), waist=(d.waist||[0,0]).slice();
    var grip=(d.gripper||[0,0]).slice();
    for(var jn in _manualJoints){
        var deg=_manualJoints[jn];
        if(jn.indexOf('left_arm_joint')==0)la[parseInt(jn.slice(-1))-1]=deg;
        else if(jn.indexOf('right_arm_joint')==0)ra[parseInt(jn.slice(-1))-1]=deg;
        else if(jn=='joint_head_yaw')head[0]=deg;
        else if(jn=='joint_head_pitch')head[1]=deg;
        else if(jn=='joint_body_pitch')waist[0]=deg;
        else if(jn=='joint_lift_body')waist[1]=deg;
    }
    return {left_arm:la,right_arm:ra,head:head,waist:waist,gripper:grip,chassis:null};
}
function applyPoseTo3D(p){
    if(!p)return;
    var LN=['left_arm_joint1','left_arm_joint2','left_arm_joint3','left_arm_joint4','left_arm_joint5','left_arm_joint6','left_arm_joint7'];
    var RN=['right_arm_joint1','right_arm_joint2','right_arm_joint3','right_arm_joint4','right_arm_joint5','right_arm_joint6','right_arm_joint7'];
    for(var i=0;i<7;i++){
        setJ3D(LN[i],p.left_arm[i],false,true);
        setJ3D(RN[i],p.right_arm[i],false,true);}
    setJ3D('joint_head_yaw',p.head[0],false,true);
    setJ3D('joint_head_pitch',p.head[1],false,true);
    setJ3D('joint_body_pitch',p.waist[0],false,true);
    setJ3D('joint_lift_body',p.waist[1],false,true);
    if(p.gripper&&window.setGripperOpen){try{setGripperOpen((p.gripper[0]+p.gripper[1])/2);}catch(e){}}
}
function addTrajKey(){
    var p=snapPose();
    p.chassis=curChassis();
    _trajKeys.push({pose:p});
    renderTrajKeys();
    updateTrajInfo('关键帧 #'+_trajKeys.length+' 已捕获'+(p.chassis?'（含底盘位）':'（无底盘位）'));
}
function delTrajKey(i){
    _trajKeys.splice(i,1);
    renderTrajKeys();
}
function clearTrajKeys(){
    _trajKeys=[];
    clearTrajPath();
    resetChassisState();
    renderTrajKeys();
    updateTrajInfo('关键帧已清空');
}
function renderTrajKeys(){
    var box=document.getElementById('trajKeys');
    if(!box)return;
    box.innerHTML='';
    if(!_trajKeys.length){
        box.innerHTML='<span style="font-size:11px;color:#6b7280">无关键帧 — 开启「拖拽」调整 3D 姿态后点「+ 捕获关键帧」</span>';
        return;
    }
    for(var i=0;i<_trajKeys.length;i++){
        (function(idx){
            var k=document.createElement('span');
            k.style.cssText='display:inline-flex;align-items:center;gap:6px;background:#1a1d24;border:1px solid #374151;border-radius:6px;padding:5px 10px;font-size:12px;color:#9ca3af;cursor:pointer;';
            k.textContent='#'+(idx+1);
            k.title='点击跳转 3D 预览该姿态';
            if(_trajKeys[idx].pose.chassis){
                k.textContent+=' 底盘';
                k.style.borderColor='#34d399';
                k.style.color='#34d399';
            }
            k.onclick=function(){applyTrajKeyFrame(idx);};
            var del=document.createElement('button');
            del.textContent='×';
            del.style.cssText='border:none;background:none;color:#f87171;cursor:pointer;font-size:13px;padding:0 2px;';
            del.onclick=function(e){e.stopPropagation();delTrajKey(idx);};
            k.appendChild(del);
            box.appendChild(k);
        })(i);
    }
}
function applyTrajKeyFrame(i){
    var k=_trajKeys[i];
    if(!k)return;
    applyPoseTo3D(k.pose);
    if(k.pose.chassis)applyChassisTo3D(k.pose.chassis);
    updateTrajInfo('已跳转关键帧 #'+(i+1));
}
function lerpPose(a,b,t){
    var lp=function(x,y){return x+(y-x)*t;};
    var p={
        left_arm:a.left_arm.map(function(v,i){return lp(v,b.left_arm[i]);}),
        right_arm:a.right_arm.map(function(v,i){return lp(v,b.right_arm[i]);}),
        head:[lp(a.head[0],b.head[0]),lp(a.head[1],b.head[1])],
        waist:[lp(a.waist[0],b.waist[0]),lp(a.waist[1],b.waist[1])],
        gripper:[lp(a.gripper[0],b.gripper[0]),lp(a.gripper[1],b.gripper[1])],
        chassis:null
    };
    if(a.chassis&&b.chassis){
        p.chassis=[lp(a.chassis[0],b.chassis[0]),lp(a.chassis[1],b.chassis[1]),lp(a.chassis[2],b.chassis[2])];
    }
    return p;
}
function genTraj(){
    if(_trajKeys.length<2){updateTrajInfo('至少需要 2 个关键帧');return null;}
    var segDur=parseFloat(document.getElementById('trajSegDur').value)||1.0;
    if(segDur<0.2)segDur=0.2;
    var fps=10, frames=[];
    for(var i=0;i<_trajKeys.length-1;i++){
        var a=_trajKeys[i].pose,b=_trajKeys[i+1].pose;
        var steps=Math.max(2,Math.round(segDur*fps));
        for(var s=0;s<steps;s++){
            frames.push(lerpPose(a,b,s/steps));
        }
    }
    frames.push(_trajKeys[_trajKeys.length-1].pose);
    for(var k=0;k<frames.length;k++)frames[k].t=k/fps;
    _trajPreviewFrames=frames;
    window._trajGenFrames=frames;
    drawTrajPath(frames);
    updateTrajInfo('已生成 '+frames.length+' 帧（'+(frames.length/fps).toFixed(1)+'s）— 可 3D 预览或保存');
    return frames;
}
function playTrajPreview(){
    if(!_trajPreviewFrames||_trajPreviewFrames.length<2){
        var f=genTraj();
        if(!f)return;
    }
    stopTrajPreview();
    _trajPreviewOn=true;
    _trajPreviewIdx=0;
    applyPoseTo3D(_trajPreviewFrames[0]);
    if(_trajPreviewFrames[0].chassis)applyChassisTo3D(_trajPreviewFrames[0].chassis);
    drawTrajPath(_trajPreviewFrames);
    _trajPreviewTimer=setInterval(function(){
        _trajPreviewIdx++;
        if(_trajPreviewIdx>=_trajPreviewFrames.length){
            stopTrajPreview();
            updateTrajInfo('3D 预览完成（'+_trajPreviewFrames.length+' 帧）');
            return;
        }
        applyPoseTo3D(_trajPreviewFrames[_trajPreviewIdx]);
        if(_trajPreviewFrames[_trajPreviewIdx].chassis)applyChassisTo3D(_trajPreviewFrames[_trajPreviewIdx].chassis);
        if(_trajSyncName&&_trajSyncName.length){
            var si=document.getElementById('trajSyncImg');
            if(si){
                si.style.display='block';
                si.src='/api/collect_frame?name='+encodeURIComponent(_trajSyncName)+'&cam='+_trajSyncCam+'&idx='+_trajPreviewIdx;
            }
            var sinfo=document.getElementById('trajSyncInfo');
            if(sinfo)sinfo.textContent=_trajSyncCam+' 帧 '+_trajPreviewIdx+'/'+_trajPreviewFrames.length;
        }
    },100);
    updateTrajInfo('3D 预览播放中（100ms/帧）…');
}
function stopTrajPreview(){
    _trajPreviewOn=false;
    if(_trajPreviewTimer){clearInterval(_trajPreviewTimer);_trajPreviewTimer=null;}
    if(!_trajPlaying)resetChassis3D();
}
function trajSave(){
    if(!window._trajGenFrames||!window._trajGenFrames.length){
        if(_trajKeys.length>=2){genTraj();}else{toast('请先生成轨迹（至少 2 个关键帧）','error');return;}
    }
    var name=document.getElementById('trajName').value||'traj1';
    var frames=window._trajGenFrames.map(function(f){
        return {t:Math.round(f.t*100)/100,
            left_arm:f.left_arm.map(function(v){return Math.round(v*100)/100;}),
            right_arm:f.right_arm.map(function(v){return Math.round(v*100)/100;}),
            head:f.head.map(function(v){return Math.round(v*100)/100;}),
            waist:f.waist.map(function(v){return Math.round(v*1000)/1000;}),
            gripper:f.gripper.map(function(v){return Math.round(v*100)/100;}),
            chassis:f.chassis?f.chassis.map(function(v){return Math.round(v*1000)/1000;}):null};
    });
    fetch('/api/traj_save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name,source:'3d',frames:frames,fps:10})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(!d.error)refreshTrajList();
    }).catch(function(){toast('保存失败（网络错误）','error');});
}
function refreshTrajList(){
    fetch('/api/traj_list').then(function(r){return r.json();}).then(function(d){
        var box=document.getElementById('trajList');
        if(!box)return;
        box.innerHTML='';
        var sel=document.getElementById('trajSel');
        if(sel)sel.innerHTML='';
        var ts=d.trajectories||[];
        if(!ts.length){
            box.innerHTML='<span style="font-size:12px;color:#6b7280">暂无轨迹 — 先在上方编辑器生成并保存</span>';
            return;
        }
        ts.forEach(function(t){
            var row=document.createElement('div');
            row.style.cssText='display:flex;align-items:center;gap:8px;background:#1a1d24;border:1px solid #2a2f3a;border-radius:6px;padding:8px 10px;font-size:12px;';
            var info=document.createElement('span');
            info.style.cssText='flex:1;color:#9ca3af;cursor:pointer;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;';
            var srcTag=(t.source==='collect')?'[采集] ':(t.source==='teach'?'[示教] ':'');
            info.textContent=srcTag+t.name+'（'+(t.source||'-')+' '+t.frames+'帧 '+(t.duration||0).toFixed(1)+'s）';
            info.title='点击加载到 3D 编辑器';
            info.onclick=function(){loadTrajToEditor(t.name);};
            var del=document.createElement('button');
            del.textContent='删除';
            del.style.cssText='border:none;background:#3f3f46;color:#f87171;font-size:11px;padding:3px 8px;border-radius:4px;cursor:pointer;';
            del.onclick=function(){trajDelete(t.name);};
            row.appendChild(info);row.appendChild(del);
            box.appendChild(row);
            if(sel){
                var opt=document.createElement('option');
                opt.value=t.name;opt.textContent=t.name;
                sel.appendChild(opt);
            }
        });
    }).catch(function(){});
}
function loadTrajToEditor(name){
    fetch('/api/traj_get?name='+encodeURIComponent(name)).then(function(r){return r.json();}).then(function(d){
        if(d.error){toast(d.error,'error');return;}
        _trajPreviewFrames=d.frames;
        window._trajGenFrames=d.frames;
        if(_trajPreviewFrames.length){
            applyPoseTo3D(_trajPreviewFrames[0]);
            if(_trajPreviewFrames[0].chassis)applyChassisTo3D(_trajPreviewFrames[0].chassis);
        }
        drawTrajPath(_trajPreviewFrames);
        updateTrajInfo('已加载「'+name+'」（'+_trajPreviewFrames.length+' 帧）到编辑器'+(d.frames[0]&&d.frames[0].chassis?'，含底盘路径':'，无底盘数据'));
    }).catch(function(){toast('加载失败','error');});
}
function trajDelete(name){
    if(!confirm('删除轨迹「'+name+'」？'))return;
    fetch('/api/traj_delete',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        refreshTrajList();
    }).catch(function(){toast('删除失败','error');});
}
function teachStart(){
    var name=document.getElementById('teachName').value||'teach1';
    fetch('/api/teach_start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(!d.error){
            document.getElementById('teachStartBtn').disabled=true;
            document.getElementById('teachStopBtn').disabled=false;
            document.getElementById('teachStatus').textContent='录制中…（切到遥控页操作真机）';
        }
    }).catch(function(){toast('录制启动失败','error');});
}
function teachStop(){
    var name=document.getElementById('teachName').value||'';
    fetch('/api/teach_stop',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        document.getElementById('teachStartBtn').disabled=false;
        document.getElementById('teachStopBtn').disabled=true;
        document.getElementById('teachStatus').textContent=d.error?'录制失败':'已保存到轨迹库';
        refreshTrajList();
    }).catch(function(){toast('停止失败','error');});
}
var _colPoll=null;
function colSetUi(recording, info){
    var s1=document.getElementById('colStartBtn'), s2=document.getElementById('colPanelStartBtn');
    var t1=document.getElementById('colStopBtn'), t2=document.getElementById('colPanelStopBtn');
    if(s1)s1.disabled=recording; if(s2)s2.disabled=recording;
    if(t1)t1.disabled=!recording; if(t2)t2.disabled=!recording;
    var dot=document.getElementById('colRecDot');
    if(dot)dot.className=recording?'rec':'';
    var lab=document.getElementById('colRecLabel');
    if(lab){lab.textContent=recording?'采集中':'待机';lab.style.color=recording?'#f87171':'#9ca3af';}
    var p=document.getElementById('colPanelStatus');
    if(p)p.textContent=recording?(info||'采集中…'):'未录制';
}
function collectStart(fromPanel){
    var name, fps, cams, depth;
    if(fromPanel){
        name=document.getElementById('colPanelName').value||'episode1';
        fps=+document.getElementById('colPanelFps').value||10;
        cams=[];document.querySelectorAll('input[name=colCamP]:checked').forEach(function(c){cams.push(c.value);});
        depth=cams.indexOf('head_depth')>=0;
    }else{
        name=document.getElementById('colName').value||'episode1';
        fps=+document.getElementById('colFps').value||10;
        cams=[];document.querySelectorAll('.col-cam-chip.active').forEach(function(c){cams.push(c.getAttribute('data-cam'));});
        depth=cams.indexOf('head_depth')>=0;
    }
    if(!cams.length){toast('至少选择一个相机','error');return;}
    fetch('/api/collect_start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name,fps:fps,cameras:cams,depth:depth,depth_fps:depth?5:0})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(!d.error){
            colSetUi(true,'采集中…（切到遥控/操作页操控真机）');
            if(_colPoll)clearInterval(_colPoll);
            _colPoll=setInterval(collectPoll,1000);
            collectPoll();
        }
    }).catch(function(){toast('采集启动失败','error');});
}
function collectStop(){
    if(_colPoll){clearInterval(_colPoll);_colPoll=null;}
    fetch('/api/collect_stop',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        colSetUi(false,'');
        refreshCollectList();
    }).catch(function(){toast('停止失败','error');});
}
function collectPoll(){
    fetch('/api/collect_status').then(function(r){return r.json();}).then(function(d){
        if(d.on){
            var stats=d.frames+' 帧 / '+d.duration+'s';
            var el=document.getElementById('colRecStats');
            if(el)el.textContent=stats;
            var p=document.getElementById('colPanelStatus');
            if(p)p.textContent='采集中 '+stats;
            colSetUi(true,stats);
            if(!_colPoll){_colPoll=setInterval(collectPoll,1000);}
        }else{
            if(_colPoll){clearInterval(_colPoll);_colPoll=null;}
            var el=document.getElementById('colRecStats');
            if(el)el.textContent='';
            var p=document.getElementById('colPanelStatus');
            if(p)p.textContent='未录制';
            var dot=document.getElementById('colRecDot');
            if(dot)dot.className='';
            var lab=document.getElementById('colRecLabel');
            if(lab){lab.textContent='待机';lab.style.color='#9ca3af';}
            if(d.frames>0){colSetUi(false,'');refreshCollectList();}
        }
    }).catch(function(){});
}
function colCamToggle(chip){
    if(chip)chip.classList.toggle('active');
}
function toggleColPanel(){
    var p=document.getElementById('colPanel');
    var b=document.getElementById('colPanelBtn');
    if(!p)return;
    var show=!p.style.display||p.style.display=='none';
    p.style.display=show?'block':'none';
    if(b)b.style.background=show?'#0891b2':'#4b5563';
    if(show){try{collectPoll();}catch(e){}}
}
(function(){
    var bar=document.getElementById('colPanelBar'),p=document.getElementById('colPanel');
    if(!bar||!p)return;
    var sx=0,sy=0,ox=0,oy=0,drag=false;
    bar.addEventListener('pointerdown',function(e){
        if(e.target&&e.target.tagName=='BUTTON')return;
        drag=true;sx=e.clientX;sy=e.clientY;
        ox=p.offsetLeft;oy=p.offsetTop;
        try{bar.setPointerCapture(e.pointerId);}catch(err){}
        e.preventDefault();
    });
    bar.addEventListener('pointermove',function(e){
        if(!drag)return;
        p.style.left=Math.max(0,Math.min(window.innerWidth-300,ox+(e.clientX-sx)))+'px';
        p.style.top=Math.max(0,Math.min(window.innerHeight-60,oy+(e.clientY-sy)))+'px';
        p.style.right='auto';
    });
    function endDrag(){drag=false;}
    bar.addEventListener('pointerup',endDrag);
    bar.addEventListener('pointercancel',endDrag);
})();
function fmtSize(n){
    if(!n)return '0B';
    if(n>1073741824)return (n/1073741824).toFixed(1)+'GB';
    if(n>1048576)return (n/1048576).toFixed(1)+'MB';
    if(n>1024)return (n/1024).toFixed(1)+'KB';
    return n+'B';
}
function refreshCollectList(){
    fetch('/api/collect_list').then(function(r){return r.json();}).then(function(d){
        var box=document.getElementById('collectList');
        var info=document.getElementById('colListInfo');
        if(!box)return;
        var eps=d.episodes||[];
        if(info)info.textContent='共 '+eps.length+' 个';
        if(!eps.length){box.innerHTML='<div style="font-size:12px;color:#6b7280;padding:10px 0">暂无采集数据，点「开始采集」录制第一个</div>';return;}
        var html='';
        eps.forEach(function(e){
            var cams=(e.cams&&e.cams.length)?e.cams.join(' / '):'无相机';
            html+='<div class="col-ep-item">'
                +'<div style="display:flex;align-items:center;gap:6px">'
                +'<b style="color:var(--ac,#a78bfa);flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="'+e.name+'">'+e.name+'</b>'
                +'<button class="btn" style="flex:none;width:auto;padding:1px 7px;font-size:11px;line-height:1.7;border-radius:5px;background:#0891b2" data-prev="'+e.name+'">预览</button>'
                +'<a class="btn" style="flex:none;width:auto;padding:1px 7px;font-size:11px;line-height:1.7;border-radius:5px;background:#2563eb;text-decoration:none" href="/api/collect_download?name='+encodeURIComponent(e.name)+'">下载</a>'
                +'<button class="btn" style="flex:none;width:auto;padding:1px 7px;font-size:11px;line-height:1.7;border-radius:5px;background:#4b5563" data-del="'+e.name+'">删除</button>'
                +'</div>'
                +'<div style="color:#9ca3af;margin-top:5px;font-size:11px;display:flex;gap:6px;flex-wrap:wrap"><span>'+e.frames+' 帧</span><span>'+e.duration+'s</span><span>'+fmtSize(e.size)+'</span></div>'
                +'<div style="color:#6b7280;font-size:10px;margin-top:2px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="'+cams+'">'+cams+'</div>'
                +'<div style="color:#6b7280;font-size:10px;margin-top:2px">'+e.created+'</div>'
                +'</div>';
        });
        box.innerHTML=html;
        if(!box._delBound){
            box._delBound=true;
            box.addEventListener('click',function(ev){
                var t=ev.target;
                if(t&&t.getAttribute){
                    if(t.getAttribute('data-del')!==null){collectDelete(t.getAttribute('data-del'));}
                    else if(t.getAttribute('data-prev')!==null){previewCollect(t.getAttribute('data-prev'));}
                }
            });
        }
    }).catch(function(){});
}
function collectDelete(name){
    if(!confirm('确认删除采集数据 '+name+' ？此操作不可恢复'))return;
    fetch('/api/collect_delete',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        refreshCollectList();
    }).catch(function(){toast('删除失败','error');});
}
var _trajSyncName='', _trajSyncCam='head';
function previewCollect(name){
    _trajSyncName=name;
    try{
        var btn=document.querySelector('.sidebar button[onclick*="tab-traj"]');
        if(btn)switchTab(btn,'tab-traj');
    }catch(e){}
    var d=document.getElementById('trajSyncImg');
    if(d)d.src='';
    loadTrajToEditor(name);
    setTimeout(function(){try{playTrajPreview();}catch(e){toast('3D 预览启动失败','error');}},300);
}
function trajSyncCamSet(v){
    _trajSyncCam=v||'head';
    var img=document.getElementById('trajSyncImg');
    if(img&&img.getAttribute('src'))img.src='/api/collect_frame?name='+encodeURIComponent(_trajSyncName)+'&cam='+_trajSyncCam+'&idx='+_trajPreviewIdx;
}
function simSegInputs(v){
    var d=v||{dur:2.0,la:'',ra:'',hd:'',wt:'',mode:'joint',eeSide:'left',eePos:'0.45,0.05,0.35',eeRot:'down'};
    var box=document.createElement('div');
    box.style.cssText='display:flex;gap:6px;align-items:center;background:#1a1d24;border:1px solid #2a2f3a;border-radius:6px;padding:6px 8px;font-size:12px;flex-wrap:wrap;';
    var src='';
    if(d.src==='3d'){src='<span style="color:#34d399;font-weight:bold;font-size:11px;border:1px solid #34d399;border-radius:4px;padding:1px 5px">3D</span>';}
    else if(d.src==='zero'){src='<span style="color:#9ca3af;font-size:11px;border:1px solid #6b7280;border-radius:4px;padding:1px 5px">零位</span>';}
    var modeBtn=document.createElement('button');
    modeBtn.textContent=d.mode==='ee'?'末端':'关节';
    modeBtn.style.cssText='border:1px solid #7c3aed;color:#c4b5fd;background:none;font-size:11px;padding:2px 6px;border-radius:4px;cursor:pointer;';
    modeBtn.title='切换本段目标类型：关节角度 / 末端位姿(IK)';
    modeBtn.onclick=function(){
        var jb=box.querySelector('.sim-joint-box'), eb=box.querySelector('.sim-ee-box');
        var isEE=box.getAttribute('data-mode')==='ee';
        box.setAttribute('data-mode',isEE?'joint':'ee');
        modeBtn.textContent=isEE?'关节':'末端';
        if(jb)jb.style.display=isEE?'':'none';
        if(eb)eb.style.display=isEE?'none':'';
    };
    var jointBox=document.createElement('div');
    jointBox.className='sim-joint-box';
    jointBox.style.cssText='display:flex;gap:6px;align-items:center;flex-wrap:wrap;';
    jointBox.innerHTML='<span style="color:#9ca3af">段</span>'+
        '<input type="number" class="sim-dur" value="'+d.dur+'" step="0.5" min="0.5" style="width:55px" title="时长(秒)">s'+
        '<input type="text" class="sim-la" value="'+d.la+'" placeholder="左臂 7角度,逗号分隔" style="width:150px;font-family:var(--font-mono)" title="左臂 7 关节角度(度)，逗号分隔；留空=保持">'+
        '<input type="text" class="sim-ra" value="'+d.ra+'" placeholder="右臂 7角度" style="width:120px;font-family:var(--font-mono)" title="右臂 7 关节角度(度)；留空=保持">'+
        '<input type="text" class="sim-hd" value="'+d.hd+'" placeholder="头 yaw,pitch" style="width:100px;font-family:var(--font-mono)" title="头部 yaw,pitch(度)；留空=保持">'+
        '<input type="text" class="sim-wt" value="'+d.wt+'" placeholder="腰 pitch°,lift m" style="width:110px;font-family:var(--font-mono)" title="腰 pitch(度),lift(米)；留空=保持">';
    var eeBox=document.createElement('div');
    eeBox.className='sim-ee-box';
    eeBox.style.cssText='display:none;gap:6px;align-items:center;flex-wrap:wrap;';
    eeBox.innerHTML='<span style="color:#9ca3af">段</span>'+
        '<input type="number" class="sim-dur" value="'+d.dur+'" step="0.5" min="0.5" style="width:55px" title="时长(秒)">s'+
        '<select class="sim-ee-side" style="width:60px"><option value="left"'+(d.eeSide==='left'?' selected':'')+'>左臂</option><option value="right"'+(d.eeSide==='right'?' selected':'')+'>右臂</option></select>'+
        '<input type="text" class="sim-ee-pos" value="'+d.eePos+'" placeholder="末端位置 x,y,z (m)" style="width:150px;font-family:var(--font-mono)" title="末端目标位置 base_link 系(m)，逗号分隔">'+
        '<select class="sim-ee-rot" style="width:88px"><option value="down"'+(d.eeRot==='down'?' selected':'')+'>朝下</option><option value="keep"'+(d.eeRot==='keep'?' selected':'')+'>保持</option><option value="custom"'+(d.eeRot==='custom'?' selected':'')+'>自定义</option></select>'+
        '<input type="text" class="sim-ee-rpy" value="0,0,0" placeholder="roll,pitch,yaw°" style="width:110px;font-family:var(--font-mono)" title="自定义姿态欧拉角(度)，仅自定义模式生效">';
    box.setAttribute('data-mode',d.mode||'joint');
    if((d.mode||'joint')==='ee')eeBox.style.display='flex';
    box.appendChild(src?function(){var s=document.createElement('span');s.innerHTML=src;return s;}():document.createTextNode(''));
    box.appendChild(modeBtn);box.appendChild(jointBox);box.appendChild(eeBox);
    var cap=document.createElement('button');
    cap.className='card-tool-btn';
    cap.style.cssText='font-size:11px;border-color:#34d399;color:#34d399';
    cap.textContent='捕获真机';
    cap.title='填入真机当前实时值（关节角度 或 末端位姿）';
    cap.onclick=function(){simSegCaptureRobot(cap);};
    box.appendChild(cap);
    box.appendChild(function(){var b=document.createElement('button');b.className='card-tool-btn';b.style.cssText='font-size:11px';b.textContent='×';b.onclick=function(){this.parentNode.remove();};return b;}());
    return box;
}
function simSegCaptureRobot(btn){
    var box=btn.parentNode;
    var isEE=box.getAttribute('data-mode')==='ee';
    var d=window._lastRobotData||{};
    if(!d.left_arm){if(typeof toast=='function')toast('真机状态未就绪（页面轮询中？）','error');return;}
    var r=function(a){return a.map(function(x){return Math.round(x*10)/10;}).join(',');};
    if(!isEE){
        box.querySelector('.sim-la').value=r(d.left_arm||[0,0,0,0,0,0,0]);
        box.querySelector('.sim-ra').value=r(d.right_arm||[0,0,0,0,0,0,0]);
        box.querySelector('.sim-hd').value=r(d.head||[0,0]);
        box.querySelector('.sim-wt').value=(d.waist?Math.round(d.waist[0]*10)/10+','+Math.round(d.waist[1]*1000)/1000:'0,0');
        if(typeof toast=='function')toast('已填入真机当前关节姿态（目标=当前姿态）');
    }else{
        var side=box.querySelector('.sim-ee-side').value;
        fetch('/api/motion_status').then(function(r){return r.json();}).then(function(m){
            var f=(m.frames||{})['arm_'+(side==='left'?'left':'right')+'link7'];
            if(!f||!f.position){if(typeof toast=='function')toast('末端位姿帧不可用（运控未就绪？）','error');return;}
            var p=f.position;
            box.querySelector('.sim-ee-pos').value=[(+p.x).toFixed(3),(+p.y).toFixed(3),(+p.z).toFixed(3)].join(',');
            if(f.orientation){
                var q=f.orientation;
                var t0=2*(q.w*q.x+q.y*q.z),t1=1-2*(q.x*q.x+q.y*q.y),rx=Math.atan2(t0,t1);
                var t2=2*(q.w*q.y-q.z*q.x);t2=t2>1?1:(t2<-1?-1:t2);var ry=Math.asin(t2);
                var t3=2*(q.w*q.z+q.x*q.y),t4=1-2*(q.y*q.y+q.z*q.z),rz=Math.atan2(t3,t4);
                var e=[Math.round(rx*180/Math.PI),Math.round(ry*180/Math.PI),Math.round(rz*180/Math.PI)];
                box.querySelector('.sim-ee-rot').value='custom';
                box.querySelector('.sim-ee-rpy').value=e.join(',');
            }else{
                box.querySelector('.sim-ee-rot').value='keep';
            }
            if(typeof toast=='function')toast('已填入真机当前末端位姿（含姿态角）');
        }).catch(function(){if(typeof toast=='function')toast('读取末端位姿失败','error');});
    }
}
function simAddSeg(){
    var box=document.getElementById('simSegs');
    if(!box)return;
    box.appendChild(simSegInputs(null));
}
function simSegZero(){
    var box=document.getElementById('simSegs');
    if(!box)return;
    box.appendChild(simSegInputs({dur:2.0,la:'0,0,0,0,0,0,0',ra:'0,0,0,0,0,0,0',hd:'0,0',wt:'0,0',src:'zero'}));
}
function simSegFrom3D(){
    var p=snapPose();
    var r=function(a){return a.map(function(x){return Math.round(x*10)/10;}).join(',');};
    var box=document.getElementById('simSegs');
    if(!box)return;
    box.appendChild(simSegInputs({dur:2.0,la:r(p.left_arm),ra:r(p.right_arm),hd:r(p.head),
        wt:r(p.waist.map(function(x,i){return i===1?Math.round(x*1000)/1000:x;})),src:'3d'}));
    toast('已捕获当前 3D 姿态为动作段（可修改时长/角度）');
}
function simSegsFromKeys(){
    if(!_trajKeys.length){toast('请先在 3D 编辑器拖拽并「+ 捕获关键帧」（至少 1 个）','error');return;}
    var box=document.getElementById('simSegs');
    if(!box)return;
    var n=0;
    _trajKeys.forEach(function(k){
        var p=k.pose;
        var r=function(a){return a.map(function(x){return Math.round(x*10)/10;}).join(',');};
        box.appendChild(simSegInputs({dur:2.0,la:r(p.left_arm),ra:r(p.right_arm),hd:r(p.head),
            wt:r(p.waist.map(function(x,i){return i===1?Math.round(x*1000)/1000:x;})),src:'3d'}));
        n++;
    });
    toast('已从 '+n+' 个关键帧生成动作段（每个时长默认 2s，可改）');
}
function simParse(inp, n){
    var s=(inp||'').trim();
    if(!s)return null;
    var arr=s.split(',').map(function(x){var v=parseFloat(x);return isNaN(v)?null:v;});
    while(arr.length<n)arr.push(null);
    arr=arr.slice(0,n);
    if(arr.every(function(x){return x===null;}))return null;
    var out=[];
    for(var i=0;i<n;i++)out.push(arr[i]===null?0:arr[i]);
    return out;
}
function simEnqueue(){
    var name=document.getElementById('simName').value||'sim_traj1';
    var rows=document.querySelectorAll('#simSegs > div');
    var segments=[];
    rows.forEach(function(r){
        var dur=parseFloat(r.querySelector('.sim-dur').value)||2.0;
        if(dur<0.5)dur=0.5;
        if((r.getAttribute('data-mode')||'joint')==='ee'){
            var side=r.querySelector('.sim-ee-side').value;
            var pp=(r.querySelector('.sim-ee-pos').value||'').split(',');
            var pos=[parseFloat(pp[0]),parseFloat(pp[1]),parseFloat(pp[2])];
            if(pos.some(function(x){return isNaN(x);})){toast('末端位置格式错误（应为 x,y,z 数字，逗号分隔）','error');return;}
            var rot=r.querySelector('.sim-ee-rot').value;
            if(rot==='custom'){
                var rp=(r.querySelector('.sim-ee-rpy').value||'').split(',');
                rot=[parseFloat(rp[0])||0,parseFloat(rp[1])||0,parseFloat(rp[2])||0];
            }
            segments.push({ee:{side:side,pos:pos,rot:rot},duration:dur});
            return;
        }
        var la=simParse(r.querySelector('.sim-la').value,7);
        var ra=simParse(r.querySelector('.sim-ra').value,7);
        var hd=simParse(r.querySelector('.sim-hd').value,2);
        var wt=simParse(r.querySelector('.sim-wt').value,2);
        if(!la&&!ra&&!hd&&!wt)return;
        var j={};
        if(la)j.left_arm=la;
        if(ra)j.right_arm=ra;
        if(hd)j.head=hd;
        if(wt)j.waist=wt;
        segments.push({joints:j,duration:dur});
    });
    if(!segments.length){toast('请至少填写一段动作','error');return;}
    fetch('/api/sim_enqueue',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name,segments:segments,fps:10})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(!d.error){refreshSimTasks();document.getElementById('simName').value='sim_traj'+(Math.floor(Math.random()*90)+10);}
    }).catch(function(){toast('提交失败（网络错误）','error');});
}
var _simTasksOn=false;
function simDeleteTask(id,name){
    if(!confirm('删除仿真任务「'+name+'」？'))return;
    fetch('/api/sim_delete',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({id:id})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        refreshSimTasks();
    }).catch(function(){toast('删除失败','error');});
}
function refreshSimTasks(){
    var box=document.getElementById('simTasks');
    if(!box)return;
    if(!_simTasksOn){_simTasksOn=true;setInterval(refreshSimTasks,3000);}
    fetch('/api/sim_tasks').then(function(r){return r.json();}).then(function(d){
        var ts=(d.tasks||[]).slice().reverse();
        if(!ts.length){box.innerHTML='<span style="font-size:12px;color:#6b7280">暂无仿真任务 — 上方填写动作段后点「生成并导入轨迹库」</span>';return;}
        box.innerHTML='';
        var anyDone=false;
        ts.forEach(function(t){
            var row=document.createElement('div');
            row.style.cssText='display:flex;align-items:center;gap:8px;background:#1a1d24;border:1px solid #2a2f3a;border-radius:6px;padding:6px 10px;font-size:12px;';
            var st=t.status;
            var color={queued:'#fbbf24',running:'#38bdf8',done:'#34d399',failed:'#f87171'}[st]||'#9ca3af';
            var info=document.createElement('span');
            info.style.cssText='flex:1;color:#9ca3af;';
            info.textContent=t.name+' — '+st+'（'+t.message+'）';
            var lb=document.createElement('span');
            lb.style.cssText='color:'+color+';font-weight:bold;min-width:52px;';
            lb.textContent=st;
            row.appendChild(lb);row.appendChild(info);
            if(st==='done'){
                var btn=document.createElement('button');
                btn.textContent='加载到 3D 预览';
                btn.style.cssText='border:none;background:#059669;color:#fff;font-size:11px;padding:3px 8px;border-radius:4px;cursor:pointer;';
                btn.onclick=function(){loadTrajToEditor(t.name);};
                row.appendChild(btn);
                anyDone=true;
            }
            if(st!=='running'){
                var del=document.createElement('button');
                del.textContent='删除';
                del.style.cssText='border:none;background:#3f3f46;color:#f87171;font-size:11px;padding:3px 8px;border-radius:4px;cursor:pointer;';
                del.onclick=function(){simDeleteTask(t.id,t.name);};
                row.appendChild(del);
            }
            box.appendChild(row);
        });
        if(anyDone)refreshTrajList();
    }).catch(function(){});
}
function trajSetMode(m,b){
    _trajMode=m;
    document.getElementById('trajMode').querySelectorAll('button').forEach(function(x){x.classList.toggle('active',x==b);});
}
function trajPlay(){
    var sel=document.getElementById('trajSel');
    var name=sel?sel.value:'';
    if(!name){toast('请先在右侧轨迹库选择要回放的轨迹','error');return;}
    var speed=parseFloat(document.getElementById('trajSpeed').value)||1.0;
    if(speed<0.2)speed=0.2;
    if(speed>3)speed=3;
    var withChassis=document.getElementById('trajChassis').checked;
    if(!confirm('确认在真机上回放轨迹「'+name+'」？\\n模式='+(_trajMode=='frame'?'逐帧':'整条')+' ×'+speed.toFixed(1)+(withChassis?'，含底盘':'')+'\\n\\n请确认：SERVO 模式、环境安全、无人员靠近'))return;
    if(window._lastRobotData)_trajHome=window._lastRobotData;   // 记录播放前姿态作为「原位」
    fetch('/api/traj_play',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name,mode:_trajMode,speed:speed,with_chassis:withChassis,confirm_large:true})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(!d.error){startTrajPoll();_trajPreviewOn=true;}
        else if(d.error&&d.error.indexOf('首帧')>=0){toast('提示：可点「对齐初始姿态」把真机移到轨迹首帧后再播放','info');}
    }).catch(function(){toast('回放请求失败','error');});
}
function trajHome(){
    if(!_trajHome){toast('没有原位记录——播放前会自动记录当前位置','error');return;}
    if(!confirm('将机器人平滑回到播放前的位置（约 4s，真机运动会动）？\\n请确认环境安全'))return;
    trajHomeSend();
}
function trajAlign(){
    var sel=document.getElementById('trajSel');
    var name=sel?sel.value:'';
    if(!name){toast('请先在右侧轨迹库选择要回放的轨迹','error');return;}
    if(!confirm('将对齐真机到轨迹「'+name+'」的首帧姿态（官方/仿真轨迹回放前用）。\\n\\n⚠ 这是大幅运动（可达 90°+），请确认：SERVO 模式、环境安全、无人员靠近、您就在急停旁'))return;
    fetch('/api/traj_align',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name,duration:6})})
    .then(function(r){return r.json();}).then(function(d){
        toast(d.message||d.error,d.error?'error':'success');
        if(!d.error)toast('对齐完成——现在可以点「播放」回放轨迹','success');
    }).catch(function(){toast('对齐请求失败','error');});
}
function trajHomeSend(){
    if(!_trajHome)return;
    fetch('/api/traj_home',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({duration:4})})
    .then(function(r){return r.json();}).then(function(d){toast(d.message||d.error,d.error?'error':'success');})
    .catch(function(){toast('回原位请求失败','error');});
}
function trajPause(){
    if(!_trajPlaying){toast('没有进行中的回放','error');return;}
    fetch('/api/traj_pause',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({pause:true})})
    .then(function(r){return r.json();}).then(function(d){toast(d.message||d.error,d.error?'error':'success');});
}
function trajStop(){
    _trajPreviewOn=false;
    resetChassis3D();
    fetch('/api/traj_stop',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'})
    .then(function(r){return r.json();}).then(function(d){toast(d.message||d.error,d.error?'error':'success');});
}
function startTrajPoll(){
    _trajPlaying=true;
    if(_trajPollTimer)clearInterval(_trajPollTimer);
    _trajPollTimer=setInterval(pollTrajStatus,300);
}
function pollTrajStatus(){
    fetch('/api/traj_status').then(function(r){return r.json();}).then(function(d){
        if(d.error)return;
        var info=document.getElementById('trajPlayInfo');
        var bar=document.getElementById('trajProgressBar');
        if(!d.on){
            if(_trajPlaying){
                _trajPlaying=false;
                _trajPreviewOn=false;
                resetChassis3D();
                if(_trajPollTimer){clearInterval(_trajPollTimer);_trajPollTimer=null;}
                if(info)info.textContent=d.error?'回放异常: '+d.error:'回放结束';
                toast(d.error?'回放异常: '+d.error:'回放完成','success');
                var hc=document.getElementById('trajHomeAuto');
                if(hc&&hc.checked&&!d.error){toast('自动回到原位中…','info');trajHomeSend();}
            }
            return;
        }
        if(info){
            var pct=d.total?Math.round(d.idx/d.total*100):0;
            if(bar)bar.style.width=pct+'%';
            info.textContent=d.name+' '+((d.mode=='frame')?'逐帧':'整条')+' ×'+d.speed.toFixed(1)+' '+(d.paused?'已暂停':'播放中')+' '+d.idx+'/'+d.total;
        }
        if(d.frame){
            applyPoseTo3D(d.frame);
            if(d.frame.chassis)applyChassisTo3D(d.frame.chassis);
        }
    }).catch(function(){});
}

// Also keep 2D fallback ready
window._2dCtx=null;window._2dCanvas=null;

// Register
window._real_switchTab=switchTab;window._real_openModal=openModal;window._real_closeModal=closeModal;
window._real_refreshStatus=refreshStatus;
// Mark inputs as user-modified when focused, resume realtime on blur
document.addEventListener('focusin',function(e){
    if(e.target.tagName=='INPUT'||e.target.tagName=='SELECT')e.target.setAttribute('data-user','1');
});
    document.addEventListener('focusout',function(e){
        if(e.target.tagName=='INPUT'||e.target.tagName=='SELECT')e.target.removeAttribute('data-user');
    });
    try{syncTabVideos();}catch(e){}
// Arm side switch: clear user override and refresh
document.getElementById('armSide').addEventListener('change', function(){
    var inputs = ['aj1','aj2','aj3','aj4','aj5','aj6','aj7','ajDur','jointId','targetAngle'];
    inputs.forEach(function(id){
        var el = document.getElementById(id);
        if(el) el.removeAttribute('data-user');
    });
    refreshStatus();
});
</script>
<script src="/static/three.min.js"></script>
<script src="/static/OrbitControls.js"></script>
<script src="/static/STLLoader.js"></script>
<script>setTimeout(function(){try{init3DView();}catch(e){}},200);</script>
</body>
</html>
"""


def render_page(motion_mode, nav_mode, dev=False):
    body = PAGE_HTML.replace('/*__PANEL_MODE__*/', str(motion_mode))
    body = body.replace('/*__PANEL_NAVMODE__*/', str(nav_mode))
    if dev:
        body = body.replace('<title>', '<title>[DEV] ')
        body = body.replace('</body>',
                            '<div style="position:fixed;left:0;right:0;bottom:0;z-index:250;background:#b45309;color:#fff;text-align:center;font-size:12px;padding:4px;pointer-events:none">DEV 测试实例 · 只读模式（运动已禁用）</div></body>')
        for _tab in ('tab-detect', 'tab-mapping', 'tab-remote'):
            body = body.replace("onclick=\"switchTab(this,'%s')\"" % _tab,
                                "onclick=\"switchTab(this,'%s')\" style=\"display:none\"" % _tab)
    return body
