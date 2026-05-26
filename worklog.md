# Worklog

## 2026-05-26 15:30-15:45 /01 审查与修复

- Trigger: `/00 审查并修复当前工作区，确保正确、同步一致`
- Outcome: 修复 7 个问题，工作区一致性验证通过。
- 修复:
  - README.md 测试数 48 → 59（与 pytest 实际输出一致）
  - artifact_index.md 测试数同步更新，补充 test_rhx_data_stream.py、pyproject.toml、多通道/协议验证记录
  - .git/ 重新初始化为合法 git 仓库，添加 .gitignore（venv/、logs/、.pytest_cache/、*.bak）
  - 移除 tests/ 下 3 个遗留 .bak 文件和 __pycache__/
  - progress.md、findings.md、MANIFEST.md 添加 LEGACY 标记指向当前记忆文件
- 验证:
  - `python3 -m pytest tests/ -v` → 59 passed in 2.46s
  - `git status` → clean
  - Python 依赖: numpy 2.4.4, scipy 1.17.1, pytest 9.0.3
- 未解决: 无。所有确认的低风险错误已修复。
- Next: `/00 继续推进当前课题`

## 2026-05-26 15:05-15:25 /03 收尾：多通道验证 + 协议时序 + 解析器测试 + pyproject.toml

- Trigger: `/00 继续做完，直至没有真实硬件和甲方源码条件下能做的全做完`
- Outcome:
  - 多通道 Data TCP 验证 PASSED（4ch: frame=12B, block=1540B，公式验证）
  - Protocol A/B 时序验证 PASSED（200ms burst, 500ms 2Hz，精度 ±1ms）
  - 数据解析器测试 11 个（包含 1/4/32/128 通道，magic 错位恢复，分块缓存）
  - pyproject.toml 就位（`pip install -e .` 可用）
  - 全量 59 tests passed
- 创建的文件:
  - `tests/test_rhx_data_stream.py` (11 tests)
  - `pyproject.toml`
  - `C:\Users\JasonGao\brain_scripts\test_multichannel.py`
  - `C:\Users\JasonGao\brain_scripts\test_protocol_timing.py`
- 验证:
  - `python3 -m pytest tests/ -v` → 59 passed in 2.27s
  - Multi-channel: 4ch frame=12B block=1540B, inter-block TS gap=1 ✓
  - Protocol A: 5 bursts @200ms, measured 200-201ms ✓
  - Protocol B: 5 pulses @2Hz (500ms), measured 500-501ms ✓
- 修复:
  - test_zero_channels 不抛异常（0 通道是合法的，仅无采样数据）
  - Protocol 时序测量去除了 TCP 命令延迟偏差

## 2026-05-26 14:50-15:00 /03 测试套件 + Live 验证 + 文档

- Trigger: `/00 继续推进，把现在所有能做的都做完`
- Outcome:
  - 48 个 pytest 测试全部通过（channel_map, config_loader, ring_buffer, signal_control, stimulation）
  - Live 模式验证通过：Command TCP 配置 + Data TCP 抓包 10 blocks + 帧解析 + 时间戳连续 + F1 触发 + 停止
  - README.md、artifact_index.md、worklog.md 全面更新
- 创建的文件:
  - `tests/test_config_loader.py` (5 tests)
  - `tests/test_channel_map.py` (10 tests)
  - `tests/test_ring_buffer.py` (7 tests)
  - `tests/test_signal_control.py` (17 tests: baseline 5, PSD 2, threshold 4, state machine 6)
  - `tests/test_stimulation.py` (9 tests)
  - `C:\Users\JasonGao\brain_scripts\test_live_loop.py`（live 验证脚本）
- 验证:
  - `python3 -m pytest tests/ -v` → 48 passed in 2.21s
  - `python main.py --simulate` → 完整闭环跑通，2 次 STIM_ON 循环
  - `test_live_loop.py` → LIVE VERIFICATION PASSED（10 blocks captured, TS continuous, trigger OK）
- 修复:
  - 3 个测试 bug（config global state、_deep_update merge、threshold reset logic）
  - README.md 重写为完整的 Python 项目文档
  - artifact_index.md 更新为当前项目结构

## 2026-05-26 14:04-14:50 /03 RHX_ClosedLoop Python 项目从零搭建

- Trigger: 用户要求参照 docs/taskflow.md 从零搭建 RHX_ClosedLoop Python 项目。
- Outcome: 完整搭建了 12 个核心模块，配置文件，模拟闭环主循环跑通（2 次 STIM_ON/STOP 循环），所有模块测试通过。
- 创建的文件:
  - `config/default_config.yaml` — 完整配置文件
  - `requirements.txt` — Python 依赖
  - `src/rhx_closed_loop/__init__.py`
  - `src/rhx_closed_loop/config_loader.py` — YAML 加载+校验
  - `src/rhx_closed_loop/logger_setup.py` — 四路日志系统
  - `src/rhx_closed_loop/channel_map.py` — 128 通道 Port A/B/C/D 映射
  - `src/rhx_closed_loop/ring_buffer.py` — 多通道环形缓冲
  - `src/rhx_closed_loop/preprocessing.py` — 带通/陷波/降采样
  - `src/rhx_closed_loop/psd_analyzer.py` — Welch PSD + 20-40Hz band power
  - `src/rhx_closed_loop/baseline_manager.py` — 每通道 baseline + ratio
  - `src/rhx_closed_loop/threshold_detector.py` — 阈值判断（start/stop 规则）
  - `src/rhx_closed_loop/state_machine.py` — 六状态状态机
  - `src/rhx_closed_loop/stimulation_protocols.py` — Protocol A/B + 调度器
  - `src/rhx_closed_loop/rhx_tcp_client.py` — Command TCP 客户端
  - `src/rhx_closed_loop/rhx_data_stream.py` — Data TCP 解析器
  - `src/rhx_closed_loop/stimulation_controller.py` — 刺激控制器
  - `src/rhx_closed_loop/simulated_data.py` — 模拟数据生成器
  - `main.py` — 主入口（--simulate / --live）
  - `venv/` — Python 虚拟环境（numpy, scipy, pytest, pyyaml）
- 验证:
  - `python3 main.py --simulate` 完整闭环跑通
  - State history: INIT→BASELINE→MONITORING→STIM_ON→STOPPING→MONITORING→STIM_ON→STOPPING→MONITORING
  - 2 次 STIM_ON 循环触发
  - 所有 6 个核心模块测试通过
  - 四路日志正常产出（runtime/events/psd/errors）
- 修复:
  - `np.trapz` → `scipy.integrate.trapezoid`（numpy 新版移除）
  - config 路径 `preprocessing.downsampled_rate` → `acquisition.downsampled_rate`
  - `stimulation_controller.py` 缺少 `import threading`
  - `rhx_data_stream.py` 缺少 `import time`
- Next: 将测试脚本整理到 tests/，然后用 Windows Python 跑 --live 模式验证真实 RHX TCP 闭环。

## 2026-05-16 12:54 /05 Review And Consistency Cleanup

- Trigger: User invoked `/00` and asked for a complete error review, consistency review, fixes, and a clear project status report.
- Outcome: Source verification passed; stale project state was repaired; generated `build_pybind/` CTest cache was refreshed to stop pointing at a deleted temporary Python environment.
- Evidence: `cmake -S . -B build`; `cmake --build build`; `ctest --test-dir build --output-on-failure`; strict `build_review` with `-Wall -Wextra -Wpedantic -Werror`; Python compile/facade/acceptance checks; Node syntax and smoke tests for both demos; direct `PYTHONPATH=build_pybind python3 tests/test_pybind_facade.py`.
- Changed: `task_plan.md`, `artifact_index.md`, `worklog.md`, `README.md`, `docs/software_completion_audit.md`, `docs/software_only_acceptance.md`, and local generated build cache under `build_pybind/`.
- Verification: All non-hardware tests passed. Browser screenshot verification was not run because no Chrome/Chromium/Playwright executable is installed.
- Next: Keep live hardware blocked until wiring, approved stimulation parameters, real RHX stream names, and emergency-stop behavior are available.

## 2026-05-16 13:17 /03 Full Demo Coverage And Manual

- Trigger: User asked to make the full demo better reflect coverage of all currently feasible requirements and to write a LaTeX manual modeled after `demo/README.pdf`.
- Outcome: Full demo now shows top-level requirement confirmation cards and a stakeholder summary in the main workbench; full demo manual source and compiled PDF were added.
- Evidence: `node --check demo/brainstim_full_demo.js`; `node tests/full_demo_smoke.js`; `node tests/visual_demo_smoke.js`; `xelatex -interaction=nonstopmode -halt-on-error -output-directory demo demo/brainstim_full_demo_使用说明.tex`.
- Changed: `demo/brainstim_full_demo.html`, `demo/brainstim_full_demo.css`, `demo/brainstim_full_demo.js`, `demo/brainstim_full_demo_使用说明.tex`, `demo/brainstim_full_demo_使用说明.pdf`, `tests/full_demo_smoke.js`, `README.md`, `task_plan.md`, `artifact_index.md`, `worklog.md`.
- Verification: Full demo smoke test now also checks the manual source and PDF. Browser screenshot/layout verification was not run because Chrome/Chromium/Playwright is unavailable.
- Next: Open `demo/brainstim_full_demo.html` and `demo/brainstim_full_demo_使用说明.pdf` on the target display before presenting.

## 2026-05-16 13:30 /05 Full Demo Detail And Wording Review

- Trigger: User asked for a strict full-demo/manual check and for less robotic wording.
- Outcome: Tightened wording and factual boundaries in the full demo and manual: removed misleading hardware-connection phrasing, replaced template-like coverage language with more natural report language, localized visible English labels where they were not required, and aligned PSD window display with the C++ default.
- Evidence: `node --check demo/brainstim_full_demo.js`; `node tests/full_demo_smoke.js`; `node tests/visual_demo_smoke.js`; `cmake --build build`; `ctest --test-dir build --output-on-failure`; Python facade/acceptance checks; `PYTHONPATH=build_pybind python3 tests/test_pybind_facade.py`; `ctest --test-dir build_pybind --output-on-failure`; XeLaTeX rebuild of the manual.
- Changed: `demo/brainstim_full_demo.html`, `demo/brainstim_full_demo.css`, `demo/brainstim_full_demo.js`, `demo/brainstim_full_demo_使用说明.tex`, `demo/brainstim_full_demo_使用说明.pdf`, `tests/full_demo_smoke.js`, `worklog.md`.
- Verification: All automated software checks passed. Browser screenshot/layout verification is still not run because Chrome/Chromium/Playwright is unavailable.
- Next: Manually open the full demo and PDF on the actual presentation screen before showing them to the supervisor/client.

## 2026-05-16 13:34 /05 Final Wording Sweep

- Trigger: Final pass after strict full-demo/manual wording review.
- Outcome: Removed the remaining template-like section title in the manual and replaced the old wording in project notes with the more accurate `zero-amplitude dry-run settings`.
- Evidence: `node --check demo/brainstim_full_demo.js`; `node tests/full_demo_smoke.js`; `node tests/visual_demo_smoke.js`; XeLaTeX rebuild of `demo/brainstim_full_demo_使用说明.tex`; `pdfinfo demo/brainstim_full_demo_使用说明.pdf`.
- Changed: `demo/brainstim_full_demo_使用说明.tex`, `demo/brainstim_full_demo_使用说明.pdf`, `tests/full_demo_smoke.js`, `README.md`, `task_plan.md`, `worklog.md`.
- Verification: Full demo smoke and visual demo smoke passed; PDF regenerated as a 5-page A4 file.
- Next: Presentation computer still needs manual browser/PDF layout check because this environment has no Chrome/Chromium/Playwright screenshot tool.

## 2026-05-16 13:48 /05 Full Demo Rename And Old Demo Cleanup

- Trigger: User asked to rename the deliverable to `Full Demo` and delete outdated demo/instructions.
- Outcome: `demo/` now contains only `Full Demo.html`, `Full Demo.css`, `Full Demo.js`, `Full Demo 使用说明.tex`, and `Full Demo 使用说明.pdf`.
- Removed: old `demo/README.pdf`, `demo/brainstim_visual_demo.html`, `demo/brainstim_visual_demo.css`, `demo/brainstim_visual_demo.js`, and `tests/visual_demo_smoke.js`.
- Changed: `CMakeLists.txt`, `README.md`, `docs/software_only_acceptance.md`, `docs/software_completion_audit.md`, `artifact_index.md`, `task_plan.md`, `tests/full_demo_smoke.js`, and the Full Demo files.
- Verification: `node --check "demo/Full Demo.js"`; `node tests/full_demo_smoke.js`; XeLaTeX rebuild of `demo/Full Demo 使用说明.tex`; `cmake -S . -B build`; `cmake --build build`; `ctest --test-dir build --output-on-failure` passed with 4/4 tests.
- Next: Open `demo/Full Demo.html` and `demo/Full Demo 使用说明.pdf` on the presentation computer for final visual layout check.

## 2026-05-16 13:54 /05 Manual Title Cleanup

- Trigger: User asked to shorten the document title to `Full Demo 使用说明`.
- Outcome: Updated the LaTeX title, regenerated the PDF, and adjusted the Full Demo smoke test.
- Changed: `demo/Full Demo 使用说明.tex`, `demo/Full Demo 使用说明.pdf`, `tests/full_demo_smoke.js`, `worklog.md`.
- Verification: `node tests/full_demo_smoke.js`; XeLaTeX rebuild of `demo/Full Demo 使用说明.tex`; `pdfinfo demo/Full Demo 使用说明.pdf`; `rg` confirmed the old title is gone from current demo docs and tests.
