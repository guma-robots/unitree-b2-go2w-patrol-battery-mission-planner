# Unitree B2 / B2-W / Go2-W Patrol Battery & Mission Energy Planner (`unitree-b2-go2w-patrol-battery-mission-planner`)

<!-- JIFUBAO_TOP_DESK:START -->
> **Direct Hardware & Engineering Desk**: WhatsApp [**`+86 199 0379 9558`**](https://wa.me/8619903799558) | [**Direct Quote & Email Desk**](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner) | CN `400-160-6010` / Used `400-110-1606`
> **New Unitree Export & Event Rental (EXW-DDP, custom quote)**: [**goomrobot.com Wholesale Quote**](https://goomrobot.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner) | [**Event Rental**](https://goomrobot.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner) *(H1-2/H2/H2-X research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export**: [**JiFuBao (`robotandpet.com`) 48-Pt Video Inspection**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner) | [**Unitree Stock Guide**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner)
> **Custom Dev & Shanghai Showroom**: [**B2 / Go2-W Substation & Security Patrol Dev (IP67; Ex requires B2-Ex)**](https://www.lllrobots.com/solutions/power-grid-substation-inspection.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner) | [**Book Shanghai Showroom Visit**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top_r64&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner)

| Quick Spec | Verified Engineering Scope |
|---|---|
| **Target Hardware** | Unitree B2 / B2-W / Go2-W *(B2/B2-W standard IP67 != B2-Ex)* |
| **Core Stack** | Route distance, payload draw & charging turnaround planner |
| **Local Verification** | `python3 -m unittest discover -s tests` |
<!-- JIFUBAO_TOP_DESK:END -->

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](pyproject.toml)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-0_(stdlib_only)-teal.svg)](pyproject.toml)
[![Unit Tests](https://img.shields.io/badge/Unit_Tests-12%2F12_Passing-brightgreen.svg)](tests/test_patrol_energy.py)

**[中文文档](README_zh.md) · [Bilingual Energy & IP67/Ex Spec](docs/PATROL_ENERGY_GATES_ZH_EN.md) · [Interactive Project Page](https://guma-robots.github.io/unitree-b2-go2w-patrol-battery-mission-planner/)**

A pure-Python, zero-dependency static energy and compliance planner for Unitree `B2`, `B2-W`, and `Go2-W` industrial patrol deployments. Compute route `Wh/km` adjusted for payload mass and terrain grade, apply cold-weather battery capacity derating, estimate maximum safe range and 8-hour shift recharge counts, and strictly block non-certified standard `IP67` units from entering `ATEX / Ex` explosive gas/dust zones.

<!-- HERO_VISUAL_30S:START -->
<table>
  <tr>
    <td width="34%"><img src="https://robotandpet.com/api/v1/assets/real-shots/b2-hz-front.webp" alt="Unitree B2 industrial patrol hardware"></td>
    <td><strong>30-Second B2 Patrol Energy Check:</strong><br><code>git clone https://github.com/guma-robots/unitree-b2-go2w-patrol-battery-mission-planner.git &amp;&amp; cd unitree-b2-go2w-patrol-battery-mission-planner &amp;&amp; PYTHONPATH=src python3 -m unitree_patrol_energy.cli demo</code><br><br>Note: standard <code>B2</code> / <code>B2-W</code> / <code>Go2-W</code> are <code>IP67</code> only (non-ATEX); Zone 1/2 requires <code>B2-Ex</code> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_hero&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner"><strong>Robots Studio Demo</strong></a> · <a href="https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_hero&utm_campaign=unitree-b2-go2w-patrol-battery-mission-planner"><strong>48-Pt Used B2</strong></a></td>
  </tr>
</table>
<!-- HERO_VISUAL_30S:END -->

## Platform Profiles & IP67 vs. Ex Compliance

| Platform | Pack Energy | Base Draw (`Wh/km`) | Payload Cap | Default Ingress Rating | `ATEX / Ex` Zone Rule |
|---|---|---|---|---|---|
| `b2` | `2,250 Wh` | `220 Wh/km` | `40.0 kg` | `IP67 Standard (Non-Ex)` | Allowed only when `certified_ex_unit=true` (`B2-Ex`) |
| `b2w` | `2,250 Wh` | `175 Wh/km` | `40.0 kg` | `IP67 Standard (Non-Ex)` | Strictly rejected (`exit 1`) in `ATEX / Ex` zones |
| `go2w` | `384 Wh` | `58 Wh/km` | `7.0 kg` | `IP67 Standard (Non-Ex)` | Strictly rejected (`exit 1`) in `ATEX / Ex` zones |

## Quick Start

Run directly with Python 3.9+ standard library only:

```bash
git clone https://github.com/guma-robots/unitree-b2-go2w-patrol-battery-mission-planner.git
cd unitree-b2-go2w-patrol-battery-mission-planner
PYTHONPATH=src python -m unitree_patrol_energy.cli demo
```

Evaluate the bundled passing `B2-W` 4.2 km loop vs. the sub-zero Ex-zone rejection case:

```bash
PYTHONPATH=src python -m unitree_patrol_energy.cli plan --input examples/b2w_perimeter_pass.json
PYTHONPATH=src python -m unitree_patrol_energy.cli plan --input examples/cold_ex_zone_reject.json --format json
```

Run the 12-case unit test suite (`unittest` or `pytest`):

```bash
PYTHONPATH=src python -B -m unittest discover -s tests -v
```

## GUMA Robots Engineering & Pre-Owned Hardware Portal

This repository contains 100% standalone open-source MIT mission energy tooling. For offline patrol configuration demos, motion previews, DAQ inspection, or tested pre-owned Unitree patrol quadrupeds:

| Workbench / Resource | Purpose | Access |
|---|---|---|
| Robots Studio (No-Login Web Demo) | Offline Unitree patrol & site configuration preview | [www.lllrobots.com/studio-demo/](https://www.lllrobots.com/studio-demo/) |
| Motion Studio (No-Login Web Demo) | Browser motion preview & gait check | [www.lllrobots.com/motion-demo/](https://www.lllrobots.com/motion-demo/) |
| DAQ Center (No-Login Web Demo) | Sensor & episode inspection portal | [www.lllrobots.com/daq-demo/](https://www.lllrobots.com/daq-demo/) |
| GUMA Robots Global Site | Unitree B2 / B2-W / Go2-W / G1 / R1 integration & export | [goomrobot.com](https://goomrobot.com/) |
| JiFuBao (Guangzhou Xiawa Tech) | 48-point used robot & battery SOH inspection + 212-SKU index | [robsbao.com](https://robsbao.com/) |
| Sim2Real Preflight Dataset | Public Unitree deployment preflight benchmark on Hugging Face | [zbr/unitree-sim2real-preflight-bench](https://huggingface.co/datasets/zbr/unitree-sim2real-preflight-bench) |

## Contact & Maintainers

Maintained by GUMA Robots Engineering (Shanghai GUMA Robots Co., Ltd. / Guangzhou Xiawa Technology Co., Ltd.):
1. Email (China / Global): `hi@lllrobots.com` · `hello@info.robotandpet.com`
2. Phone / WhatsApp: `400-160-6010` (GUMA Robots) · `400-110-1606` (JiFuBao) · `+86 199 0379 9558`
3. Security & edge-case reports: see [SECURITY.md](SECURITY.md)
