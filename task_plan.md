# Task Plan

Last updated: 2026-05-26 14:04 CST

## Current State

- Goal: 基于 Intan RHS 128 通道闭环刺激控制系统（整合甲方 Python RHX_ClosedLoop 方案）
- Status: Phase /03 — WSL-RHX 桥接打通，Command TCP 和 Data TCP 均验证通过
- Active blocker: 无真实 Intan 硬件（Demo 模式单通道已跑通，128 通道需硬件抓包确认）
- Next step: 多通道 TCP 数据输出验证，或等待甲方提供 Python 源码后整合

## 已验证的能力 (2026-05-26)

### WSL ↔ RHX 桥接
- Windows Python 3.12.10 安装于 `C:\Users\JasonGao\AppData\Local\Programs\Python\Python312\`
- 从 WSL 通过 `cmd.exe /c` 调用 Windows Python，绕过 WSL2 网络隔离
- 桥接脚本: `scripts/win_python.sh`

### Command TCP (端口 5000)
- `get runmode` → `Return: RunMode Stop/Run` ✓
- `execute manualstimtriggerpulse F1` — F1 触发脉冲 ✓
- `set A-000.StimEnabled true` — 通道使能 ✓
- `set A-000.Source KeyPressF1` — 触发源配置 ✓
- `set A-000.Shape Biphasic` — 波形形状 ✓
- `set A-000.Polarity NegativeFirst` — 极性 ✓
- `set A-000.FirstPhaseAmplitudeMicroAmps 10` — 振幅 ✓
- `set A-000.FirstPhaseDurationMicroseconds 200` — 脉宽 ✓
- `set A-000.PulseOrTrain SinglePulse` — 脉冲模式 ✓
- `execute uploadstimparameters A-000` — 参数上传 ✓
- `set runmode run/stop` — 启动/停止采集 ✓
- `set A-000.TCPDataOutputEnabled true` — 开启数据输出 ✓

### Data TCP (端口 5001)
- 数据格式验证通过:
  - Magic: `08 7a f0 2e` (uint32: 0x2ef07a08)
  - Block = 4B magic + 128 frames
  - Frame = uint32 timestamp + N×uint16 sample (N=通道数)
  - 1通道: frame=6B, block=772B
  - 32通道: frame=68B, block=8708B (与 taskflow.md 一致)
  - 128通道: frame=260B, block=33284B (待硬件验证)
- 电压换算: `samples_uv = (samples_raw - 32768) * 0.195`
- 时间戳连续递增，block 间间隔 = 128 (采样周期数)

### RHX 参数名映射 (从 Intan RHX 3.5 源码确认)
完整参数列表见 `Engine/Processing/stimparameters.cpp`:
- Shape: Biphasic, BiphasicWithInterphaseDelay, Triphasic, Monophasic
- Polarity: NegativeFirst, PositiveFirst
- Source: KeyPressF1-F8, 或通道名
- PulseOrTrain: SinglePulse, PulseTrain
- TriggerEdgeOrLevel: Edge, Level
- TriggerHighOrLow: High, Low
- FirstPhaseAmplitudeMicroAmps / SecondPhaseAmplitudeMicroAmps
- FirstPhaseDurationMicroseconds / SecondPhaseDurationMicroseconds
- InterphaseDelayMicroseconds
- PostTriggerDelayMicroseconds
- PulseTrainPeriodMicroseconds
- RefractoryPeriodMicroseconds
- PreStimAmpSettleMicroseconds / PostStimAmpSettleMicroseconds
- PostStimChargeRecovOnMicroseconds / PostStimChargeRecovOffMicroseconds
- EnableAmpSettle / MaintainAmpSettle / EnableChargeRecovery
- NumberOfStimPulses (0-256)
- StimEnabled (boolean)
- TCPDataOutputEnabled (boolean)

### TCP 端口架构
- TCPCommandSocket: 127.0.0.1:5000 (命令)
- TCPWaveformDataSocket: 127.0.0.1:5001 (波形数据)
- TCPSpikeDataSocket: 127.0.0.1:5002 (尖峰数据)

## 测试脚本位置

- `C:\Users\JasonGao\brain_scripts\test_stim_trigger.py` — F1 触发测试
- `C:\Users\JasonGao\brain_scripts\test_config_channel.py` — 通道配置测试
- `C:\Users\JasonGao\brain_scripts\capture_and_analyze.py` — 数据抓包+分析
- `C:\Users\JasonGao\brain_scripts\enable_data_tcp.py` — 数据端口状态查询
- `scripts/win_python.sh` — WSL→Windows Python 桥接器

## Known Risks

- `.git/` 为空无效目录
- Data TCP 只验证了 1 通道（Demo 模式），128 通道需真实硬件
- 甲方 Python 源码尚未获取（taskflow.md 记录了完整架构但无源码）
- 电压换算公式 `*0.195` 需与 .rhs 文件对照确认
- Protocol A/B 长期调度未在真实闭环中验证

## Recommended Next Command

`/00 继续推进当前课题`
