# robot-control — 机器人 Web 控制面板基础框架

从工业机器人控制项目中提取的**基础架构**（不依赖任何机器人硬件/SDK），用于快速搭建任意机器人的 Web 控制面板。

## 特性

- **通用 HTTP 服务基座**：Basic Auth 鉴权 / JSON API / 静态页渲染 / 多客户端兼容（HTTP/1.0 单连接模式）
- **跨机器人复用前端面板**：3D 模型、关节操作、状态监控、视觉检测、建图导航、轨迹编辑回放、数据采集等完整 UI（纯前端，无后端依赖）
- **机器人适配层接口**：统一 `RobotAdapter` 接口（关节/力/相机/运动指令），换机器人只实现一个适配文件
- **通用工具库**：数值容错 / 限幅 / 旋转矩阵 / 四元数-欧拉 / 通用 FK 计算器
- **数据工具**：采集数据 → 标准数据集转换（AgiBot World 同构）

## 架构

```
┌─────────────────────────────────────────────────┐
│  前端面板 framework/page.py（HTML+JS，跨机器人） │
└──────────────┬──────────────────────────────────┘
               │ render_page()
┌──────────────▼──────────────────────────────────┐
│  通用 HTTP 基座 framework/http_server.py        │
│  （鉴权 / JSON / 路由框架，无机器人依赖）         │
└──────────────┬──────────────────────────────────┘
               │ 业务路由（接入方实现：继承 BaseApiHandler）
┌──────────────▼──────────────────────────────────┐
│  RobotAdapter 适配接口（robot_adapter.py）      │
│  get_joints / move_joints / move_head / ...     │
└──────────────┬──────────────────────────────────┘
               │ 接入方实现 robot_<型号>.py
┌──────────────▼──────────────────────────────────┐
│  机器人硬件（SDK / DDS / 相机）                  │
└─────────────────────────────────────────────────┘
```

- `framework/state.py` — 跨模块共享状态（运控模式/导航模式/底盘速度）
- `framework/utils.py` — 通用数值与几何工具
- `tools/col2agibot.py` — 数据转换工具（采集 → 标准数据集）

## 快速接入新机器人

```bash
pip install -r requirements.txt   # 仅需标准库，实际无第三方依赖
```

1. **实现适配层**：新建 `robot_<型号>.py`，继承 `RobotAdapter`，实现 `init()`、`get_joints()`、`move_joints()`、`move_head()`、`move_gripper()` 等（参考 `robot_adapter.py` 内注释）
2. **实现业务路由**：新建 `server_<型号>.py`，继承 `BaseApiHandler`，在 `do_GET`/`handle_json_post` 中注册你的 API（关节控制/状态查询等），把 `RobotAdapter` 接口接到业务逻辑
3. **前端复用**：`framework/page.py` 的 `render_page()` 输出完整面板（如品牌字样需替换，直接改 PAGE_HTML 即可）
4. 启动：`ApiServer(('0.0.0.0', 5000), YourHandler).serve()`

> 机器人特定参数（关节限位、FK 模型常量、URDF 路径）请放在 `robot_<型号>.py` 适配层，**不要**放进 framework/。

## 目录结构

```
├── framework/
│   ├── http_server.py   # 通用 HTTP 服务基座（鉴权/JSON/渲染/路由）
│   ├── page.py          # 前端面板资产（render_page 输出完整 UI）
│   ├── state.py         # 跨模块共享状态
│   └── utils.py         # 通用工具（数值/旋转/FK）
├── tools/
│   └── col2agibot.py    # 采集数据 → 标准数据集转换
├── robot_adapter.py     # 机器人适配接口模板
└── README.md
```

## 运行演示

```bash
python framework/http_server.py        # 启动 Demo Server（Basic Auth: admin/demo123）
# 访问 http://localhost:5000/api/hello
```

## 说明

- 本仓库只含**通用基础架构**，不含任何具体机器人型号的 SDK 依赖、模型参数或业务逻辑
- 前端面板含少量具体产品品牌字样（标题/Logo），接入时可在 `framework/page.py` 的 `PAGE_HTML` 中直接替换
