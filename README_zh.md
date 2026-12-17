# 宇树 B2 / B2-W / Go2-W 巡检路线能耗与低温回充规划工具 (`unitree-b2-go2w-patrol-battery-mission-planner`)

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0_(stdlib_only)-teal.svg)](pyproject.toml)
[![Unit Tests](https://img.shields.io/badge/Unit_Tests-12%2F12_Passing-brightgreen.svg)](tests/test_patrol_energy.py)

**[English README](README.md) · [中英双语能耗与防爆边界规范](docs/PATROL_ENERGY_GATES_ZH_EN.md) · [在线项目页](https://guma-robots.github.io/unitree-b2-go2w-patrol-battery-mission-planner/)**

零第三方依赖的纯 Python 巡检任务能耗与合规规划 CLI，面向宇树 `B2`、`B2-W` 与 `Go2-W` 工业巡检开发团队。下发任务前离线核算载重与坡度惩罚后的单公里能耗（`Wh/km`）、低温电池容量折减、安全最大续航里程及 8 小时班次回充次数，并严格区分标准 `IP67` 机器狗与持证防爆 `B2-Ex` 区域准入边界。

## 机型能耗基线与 IP67 / 防爆区分边界

| 机型配置 | 标称电量 | 基准能耗（`Wh/km`） | 持续载重上限 | 标准防护口径 | `ATEX / Ex` 易燃易爆区拦截 |
|---|---|---|---|---|---|
| `b2` | `2,250 Wh` | `220 Wh/km` | `40.0 kg` | `IP67`（非防爆） | 仅显式传入 `certified_ex_unit=true`（`B2-Ex`）方放行 |
| `b2w` | `2,250 Wh` | `175 Wh/km` | `40.0 kg` | `IP67`（非防爆） | 进入 `ATEX / Ex` 区域直接 `REJECT`（退出码 `1`） |
| `go2w` | `384 Wh` | `58 Wh/km` | `7.0 kg` | `IP67`（非防爆） | 进入 `ATEX / Ex` 区域直接 `REJECT`（退出码 `1`） |

## 快速上手

只需 Python 3.9+ 标准库即可直接运行：

```bash
git clone https://github.com/guma-robots/unitree-b2-go2w-patrol-battery-mission-planner.git
cd unitree-b2-go2w-patrol-battery-mission-planner
PYTHONPATH=src python -m unitree_patrol_energy.cli demo
```

分别实测仓库自带的 `B2-W` 园区 4.2 公里合格巡检与低温+防爆区拦截案例：

```bash
PYTHONPATH=src python -m unitree_patrol_energy.cli plan --input examples/b2w_perimeter_pass.json
PYTHONPATH=src python -m unitree_patrol_energy.cli plan --input examples/cold_ex_zone_reject.json --format json
```

运行 12 项单元测试：

```bash
PYTHONPATH=src python -B -m unittest discover -s tests -v
```

## 工程平台与二手机型核验入口

本仓库全部代码均为 MIT 开源巡检能耗核算工具。如需体验断网巡检场景配置、运动预览或评估二手 `B2 / B2-W / Go2-W` 巡检整机与电池 SOH，可访问以下官方公开站点：

| 平台入口 | 用途说明 | 链接 |
|---|---|---|
| Robots Studio 免登录演示 | 宇树整机与巡检站点离线配置预览 | [www.lllrobots.com/studio-demo/](https://www.lllrobots.com/studio-demo/) |
| Motion Studio 免登录演示 | 动作序列与步态预览 | [www.lllrobots.com/motion-demo/](https://www.lllrobots.com/motion-demo/) |
| DAQ Center 免登录演示 | 遥操与数采回合质检工作台 | [www.lllrobots.com/daq-demo/](https://www.lllrobots.com/daq-demo/) |
| 鼓马机器人出海站 | Unitree B2 / B2-W / Go2-W / G1 / R1 整机出口与集采 | [goomrobot.com](https://goomrobot.com/) |
| 机复宝（广州夏蛙科技） | 48 项二手具身/电池 SOH 验机与 212 款行情 | [robsbao.com](https://robsbao.com/) |
| Hugging Face 基准数据集 | 公开 Unitree Sim2Real 预检数据集卡 | [zbr/unitree-sim2real-preflight-bench](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench) |

## 联系与维护团队

由上海鼓马机器人有限公司 / 广州夏蛙科技有限公司工程团队维护：
1. 官方邮箱：`hi@lllrobots.com` · `hello@info.robotandpet.com`
2. 咨询热线：`400-160-6010`（鼓马机器人） · `400-110-1606`（机复宝） · WhatsApp `+86 199 0379 9558`
3. 安全与边界问题反馈：见 [SECURITY.md](SECURITY.md)
