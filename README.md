# RHX Closed-Loop Stimulation Controller

Python 项目，通过 TCP 与 Intan RHX Data Acquisition Software 通信，实现 128 通道闭环刺激控制。

## 目标

- TCP 命令控制 RHX（启动、停止、刺激参数配置、触发）
- Data TCP 实时读取波形数据
- 在线计算 20-40 Hz PSD band power
- 每通道独立 baseline 和 PSD ratio 计算
- 根据阈值执行闭环刺激（Protocol A: theta burst / Protocol B: 1Hz）
- 全局同步 F1 触发，不逐通道异步触发

## 快速开始

```bash
# 环境准备
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 模拟模式（无需 Intan 硬件）
python main.py --simulate

# 实时模式（需 Intan RHX 运行 + TCP 开启）
# Windows: 直接运行   |   WSL: 通过 Windows Python 桥接
python main.py --live
```

WSL2 → Windows RHX 桥接方式：
```bash
cmd.exe /c "cd /d C:\Users\JasonGao\brain_scripts && \
  %LOCALAPPDATA%\Programs\Python\Python312\python.exe main.py --live"
```

## 项目结构

```
src/rhx_closed_loop/    # 核心 Python 包
├── config_loader.py        # YAML 配置加载 + 校验
├── logger_setup.py         # 四路日志（runtime/events/PSD/errors）
├── channel_map.py          # 128 通道 Port A/B/C/D 映射
├── ring_buffer.py          # 多通道环形缓冲
├── preprocessing.py        # 带通/陷波/降采样
├── psd_analyzer.py         # Welch PSD, 20-40Hz band power
├── baseline_manager.py     # 每通道 baseline + ratio
├── threshold_detector.py   # 阈值判断（start/stop 规则）
├── state_machine.py        # 六状态状态机
├── rhx_tcp_client.py       # Command TCP 客户端
├── rhx_data_stream.py      # Data TCP 解析器
├── stimulation_protocols.py # Protocol A/B + 调度器
├── stimulation_controller.py # 刺激控制器
└── simulated_data.py       # 模拟数据生成器
config/                 # 配置文件
tests/                  # pytest 测试（48 tests）
scripts/                # 工具脚本
main.py                 # 主入口
```

## 测试

```bash
source venv/bin/activate
python3 -m pytest tests/ -v   # 59 passed
```

## 已验证的能力

### Command TCP (127.0.0.1:5000)
- 刺激通道配置：StimEnabled, Source, Shape, Polarity, Amplitudes, Durations
- 参数上传：`execute uploadstimparameters`
- 触发脉冲：`execute manualstimtriggerpulse F1`
- 采集控制：`set runmode run/stop`
- 数据输出控制：TCPDataOutputEnabled

### Data TCP (127.0.0.1:5001)
- 数据格式：4-byte magic (`0x2ef07a08`) + 128 frames/block
- 每帧：uint32 timestamp + N×uint16 sample
- 电压换算：`(sample - 32768) × 0.195 uV`
- 1/32/128 通道均支持

### 闭环逻辑
- PSD 计算 → baseline → ratio → 阈值检测 → 状态机 → 刺激触发
- 模拟模式完整跑通：INIT→BASELINE→MONITORING→STIM_ON→STOPPING 循环
- 真实模式完整跑通：Command TCP + Data TCP + 触发

## 关键参考

- `docs/taskflow.md` — 甲方提供的开发流程文档
- Intan RHX 源码：`/tmp/Intan-RHX/`（参数名从源码确认）
- 参数名参考：`Engine/Processing/stimparameters.cpp`
- TCP 端口定义：`Engine/Processing/systemstate.cpp`

## 安全边界

此项目用于软件开发和台架验证。真实硬件刺激必须在电极、负载模型、电荷限制、实验方案和紧急停止行为经主管审查后方可启用。
