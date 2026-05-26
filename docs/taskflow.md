# RHX_ClosedLoop Taskflow

本文档整理本项目从零开始到当前状态的开发过程、用户需求、实现内容、验证结果和未完成事项，方便后续开发者理解项目脉络。

## 1. 项目目标

本项目用于开发 Intan RHS 128 通道闭环刺激控制系统。

核心目标：

- 通过 Python + TCP 与 Intan RHX Data Acquisition Software 通信。
- 使用 Command TCP 发送启动、停止、刺激触发和 stimulation 参数配置命令。
- 使用 Data TCP 读取实时波形数据。
- 支持 RHS 128 通道，Port A/B/C/D，每个 Port 32 通道。
- 在线计算所选通道的 20-40 Hz PSD。
- 每个通道独立计算 baseline 和 PSD ratio。
- 根据阈值执行闭环刺激控制。
- 多通道、多 Port 刺激必须通过全局同步 trigger 执行，不做按通道异步触发。

当前 RHX 软件版本目标为 RHX Software Version 3.5。

## 2. 初始工程框架需求与完成状态

用户要求从零搭建专业 Python 工程，目录包括：

- `config/`
- `logs/`
- `data/`
- `docs/`
- `src/rhx_closed_loop/`
- `tests/`
- `scripts/`

完成状态：已完成。

已创建项目：

```text
RHX_ClosedLoop/
```

主要文件：

- `README.md`
- `requirements.txt`
- `pyproject.toml`
- `.gitignore`
- `config/default_config.yaml`
- `config/logging_config.yaml`
- `src/rhx_closed_loop/*.py`
- `tests/*.py`
- `scripts/*.py`
- `docs/*.md`

## 3. 配置系统

用户要求所有硬编码参数进入 YAML 配置。

完成状态：已完成。

`config/default_config.yaml` 已包含：

- device
- tcp
- acquisition
- preprocessing
- psd
- baseline
- thresholds
- stimulation
- stimulation protocols
- stimulation test
- logging
- simulate

实现模块：

- `config_loader.py`
  - 读取 YAML
  - 检查必要字段
  - 提供 `get_config()`

## 4. 日志系统

用户要求日志分为：

- runtime log
- event log
- psd log
- error log

完成状态：已完成。

实现模块：

- `logger_setup.py`

日志目录：

```text
logs/runtime/
logs/events/
logs/psd/
logs/errors/
```

PSD log 使用 CSV 格式，字段：

```text
timestamp, channel, psd_value, baseline_value, psd_ratio
```

## 5. 通道映射与选择逻辑

用户要求支持：

- Port A/B/C/D
- 每个 Port 32 通道
- 任意选择参与闭环的 Port
- 任意选择每个 Port 的通道
- 通道命名如 A1-A32、B1-B32、C1-C32、D1-D32

完成状态：已完成。

实现模块：

- `channel_map.py`

注意：

- 工程内部闭环配置使用 `A1` 这类方便命名。
- RHX 原生 TCP command channel 名通常为 `A-000`, `A-001` 等，stimulation 配置脚本使用 RHX 原生命名。

## 6. 数据缓冲、PSD 和 baseline

用户要求：

- 多通道 ring buffer
- Welch PSD 计算
- 每通道 baseline
- PSD ratio

完成状态：已完成。

实现模块：

- `ring_buffer.py`
- `psd_analyzer.py`
- `baseline_manager.py`
- `preprocessing.py`

说明：

- PSD 使用 `scipy.signal.welch`
- 输入数据形状为 `samples x channels`
- band power 计算 20-40 Hz

## 7. 阈值判断与状态机

用户要求当前闭环逻辑：

- 启动刺激：任一所选通道 `PSD_ratio < 1.5` 且连续保持 >= 5 s
- 停止刺激：刺激过程中任一所选通道 `PSD_ratio > 3.0` 立即停止全部刺激
- stop 优先级最高
- 支持 start_rule / stop_rule 为 `any` 或 `all`

完成状态：已完成。

实现模块：

- `threshold_detector.py`
- `state_machine.py`

状态机状态：

```text
INIT
BASELINE
MONITORING
STIM_ON
STOPPING
ERROR
```

## 8. Command TCP 控制框架

用户要求：

- 连接 RHX Command TCP
- `send_command(cmd)`
- `get_status()`
- `start_run()`
- `stop_run()`
- `trigger_stimulation()`
- `stop_stimulation()`
- 命令字符串从配置文件读取，不假设所有 RHX 命令一定正确

完成状态：已完成。

实现模块：

- `rhx_tcp_client.py`

## 9. Data TCP 解析与抓包分析

初始要求：

- Data TCP `parse_packet()` 不要乱写死解析逻辑
- 格式不确定时保留 TODO

完成状态：已完成，并进一步扩展。

实现模块：

- `rhx_data_stream.py`

当前状态：

- `parse_packet()` 仍为 `NotImplementedError`
- 保留 `parse_packet_stub()`
- 新增 provisional parser，但明确不是最终格式

## 10. RHX TCP 原始数据抓取工具

用户要求新增工具确认 RHX v3.5 Data TCP 实际 packet 格式。

完成状态：已完成。

新增脚本：

- `scripts/capture_rhx_tcp_raw.py`
  - 连接 `tcp.data_port`
  - 默认抓 10 秒
  - 保存到 `data/raw/rhx_tcp_capture_YYYYMMDD_HHMMSS.bin`
  - 打印总字节数和平均 bytes/sec

- `scripts/inspect_rhx_tcp_raw.py`
  - 读取 raw bin 文件
  - 打印文件大小、前 256 bytes hex
  - 按 uint8 / int16 / uint16 / int32 / uint32 初步解释
  - 搜索可能 header 或固定帧长度
  - 输出到 `logs/runtime/`

## 11. 真实 RHX TCP 抓包结果与 provisional parser

用户提供真实抓包：

```text
data/raw/rhx_tcp_capture_20260517_023139.bin
```

初步观察：

- 文件大小：20442256 bytes
- 前 4 bytes：`08 7a f0 2e`
- 68 bytes 间隔出现连续 timestamp
- 初步推测为 32 通道输出

随后进一步分析发现：

```text
8708 = 4 + 128 * 68
```

即当前抓包更合理结构为：

```text
repeated block:
  4-byte magic/header: 08 7a f0 2e
  128 frames

each frame:
  uint32 timestamp
  32 x uint16 sample
```

完成状态：已完成 provisional block parser。

新增/修改：

- `parse_rhx_tcp_frames_provisional()`
- `parse_rhx_tcp_blocks_provisional()`
- `ParsedRHXFrames`
- `scripts/parse_rhx_tcp_capture.py`
- `scripts/analyze_rhx_frame_alignment.py`
- `tests/test_rhx_tcp_parser.py`

真实抓包验证结果：

```text
parser_mode: block
initial_magic: 08 7a f0 2e
block_count: 2347
frames_per_block: 128
n_frames: 300416
dropped_bytes: 4580
first_timestamp: 2558940
last_timestamp: 2859355
timestamp_continuity: continuous +1 increments
samples_raw min/max: 30172 / 34810
```

重要限制：

- 当前只验证了 32 通道 Data TCP 输出。
- 128 通道、多 Port 输出时必须重新抓包确认 frame size 和 block size。
- `samples_uv = (samples_raw - 32768) * 0.195` 仍需与 RHX `.rhs` 文件和官方文档交叉验证。

## 12. 模拟数据模式

用户要求没有真实 Intan 设备时可测试闭环逻辑。

完成状态：已完成。

实现：

- `SimulatedDataGenerator`
- `scripts/simulate_data_stream.py`
- `main.py --simulate`

模拟逻辑：

- 128 通道假数据
- 可人为设置某些通道 20-40 Hz 功率降低或升高
- 可触发 start 和 stop 逻辑

已验证 event log 中出现：

```text
MONITORING -> STIM_ON
STIM_START
STIM_ON -> STOPPING
STIM_STOP
STOPPING -> MONITORING
```

## 13. RHX stimulation trigger 测试

用户要求新增单次 F1 trigger 测试。

完成状态：已完成并实际运行过。

新增脚本：

- `scripts/test_stimulation_trigger.py`

功能：

- 读取 `tcp.host` 和 `tcp.command_port`
- 连接 RHX Command TCP
- 发送 `get runmode`
- 发送一次 `execute manualstimtriggerpulse F1`
- 写日志到 `logs/events/stimulation_test_*.log`

后续又新增完整配置脚本：

- `scripts/test_configure_stimulation_channel.py`

功能：

- 配置一个 RHX 原生通道，例如 `A-000`
- 设置 `StimEnabled`
- 设置 `Source KeyPressF1`
- 设置刺激形状、极性、phase duration、amplitude 等
- 执行 `execute uploadstimparameters A-000`
- 默认执行一次 `execute manualstimtriggerpulse F1`

实际运行状态：

第一次运行时 `127.0.0.1:5000` 连接超时。

随后确认端口监听：

```text
127.0.0.1:5000 LISTENING
```

再次运行成功连接：

```text
get runmode response: Return: RunMode Run
```

配置、上传、trigger 命令均已发送。多数 `set/execute` 命令无返回文本，当前脚本记录为 `<no response before timeout>`。

## 14. RHX TCP command reference 调研

用户要求确认以下命令是否存在：

- `set <channel> stimenabled true/false`
- `set <channel> stimtriggersource F1`
- `set <channel> stimulation参数`
- `execute manualstimtriggerpulse F1`

完成状态：已完成，基于本地 RHX 3.5.0 源码确认。

结论：

1. `set <channel>.StimEnabled true/false` 存在。
2. `StimTriggerSource` 这个参数名未发现；正确参数名为 `Source`。
3. F1 trigger source 值应为 `KeyPressF1`。
4. `execute manualstimtriggerpulse F1` 存在。
5. 设置 stimulation 参数后通常需要执行：

```text
execute uploadstimparameters A-000
```

RHX 原生命令示例：

```text
set A-000.StimEnabled true
set A-000.Source KeyPressF1
execute uploadstimparameters A-000
execute manualstimtriggerpulse F1
```

## 15. Protocol A / Protocol B 刺激协议框架

用户要求补充 stimulation protocol 配置与执行框架：

- Protocol A: LTP-like theta burst
- Protocol B: LTD-like 1 Hz
- RHX/FPGA 只接收基础 pulse 或 pulse train 参数
- 复杂 LTP/LTD 时序由 Python 外层循环控制
- 不允许把 LTP、LTD、theta burst、5 min cycle 等自定义语义写成 RHX/FPGA 参数

完成状态：已完成。

配置位置：

- `config/default_config.yaml` 中 `stimulation.protocol_A`
- `config/default_config.yaml` 中 `stimulation.protocol_B`

新增模块：

- `stimulation_protocols.py`

实现：

- `StimulationProtocol`
- `load_protocol_A(config)`
- `load_protocol_B(config)`
- `validate_rhx_stim_params(protocol)`

验证规则：

- phase duration > 0
- amplitude > 0
- `pulse_train_period_ms <= 1000`
- `number_of_stim_pulses <= 256`
- `pulse_repetition` 只能是 `single_stim_pulse` 或 `stim_pulse_train`
- `stimulation_shape` 只能是 `biphasic` 或 `monophasic`
- `stimulation_polarity` 只能是 `cathodic_current_first` 或 `anodic_current_first`
- `trigger_source` 必须存在
- `python_schedule` 不发送给 RHX

修改模块：

- `stimulation_controller.py`

新增：

- `build_rhx_stim_commands(channel_name, protocol)`
- `upload_protocol_to_channel(channel_name, protocol)`
- `trigger_global(protocol)`
- `run_protocol_A(protocol, stop_event, state_machine)`
- `run_protocol_B(protocol, stop_event, state_machine)`

Protocol A Python 调度：

- 3 个 cycle
- 每个 cycle 300 秒
- 每个 cycle 内 5 个 burst
- burst 间隔 200 ms
- 每个 burst 触发一次 F1
- 剩余时间 sleep 到 5 min cycle 结束

Protocol B Python 调度：

- duration 900 秒
- frequency 1 Hz
- 每秒触发一次 F1

关键原则：

- 所有目标通道预先绑定同一个 `KeyPressF1`
- Python 只发全局 `execute manualstimtriggerpulse F1`
- 不逐通道异步触发
- 不把 900 pulses 或 15 min 长刺激塞进 RHX pulse train

## 16. 测试状态

已建立 pytest 测试，包括：

- `test_config_loader.py`
- `test_channel_map.py`
- `test_ring_buffer.py`
- `test_psd_analyzer.py`
- `test_baseline_manager.py`
- `test_threshold_detector.py`
- `test_state_machine.py`
- `test_rhx_tcp_parser.py`
- `test_stimulation_protocols.py`

最近一次测试结果：

```text
24 passed
```

## 17. 当前项目已完成能力

当前项目已具备：

- 完整 Python 工程结构
- 配置系统
- 日志系统
- 通道选择逻辑
- PSD/baseline/threshold 逻辑
- 状态机
- 模拟闭环模式
- RHX Command TCP client
- RHX Data TCP raw capture
- RHX Data TCP provisional block parser
- RHX stimulation trigger 测试脚本
- RHX 单通道 stimulation 配置、上传、触发测试脚本
- Protocol A/B Python 外层调度框架
- 单元测试覆盖核心逻辑

## 18. 当前限制和风险

1. `RHXDataStream.parse_packet()` 仍未作为最终 parser 实现。
2. 当前 Data TCP parser 仍为 provisional，只验证过 32 通道输出。
3. 128 通道、多 Port Data TCP 输出必须重新抓包确认。
4. 单位换算必须与 RHX `.rhs` 文件对照验证。
5. RHX stimulation 命令虽已基于 RHX 3.5 源码确认，但真实硬件输出仍需：
   - RHX GUI 确认
   - 假负载测试
   - 示波器验证
6. Protocol A/B 的长期调度尚未在真实闭环运行中验证。
7. 当前无 GUI。
8. 当前闭环主流程尚未把真实 Data TCP parser、Protocol A/B、实时 stop condition 完整整合为硬件闭环实验流程。

## 19. 建议下一步

建议优先顺序：

1. 使用假负载和示波器验证 `test_configure_stimulation_channel.py` 实际输出。
2. 对多个目标通道执行相同 `Source KeyPressF1` 配置，确认 F1 同步触发相位一致。
3. 抓取 128 通道 Data TCP 输出，重新运行：

```powershell
python scripts/capture_rhx_tcp_raw.py
python scripts/analyze_rhx_frame_alignment.py <capture.bin>
python scripts/parse_rhx_tcp_capture.py <capture.bin>
```

4. 与 RHX `.rhs` 文件对照验证：
   - channel order
   - timestamp
   - voltage scaling
5. 将 confirmed parser 接入 `main.py` 真实闭环流程。
6. 在真实闭环中先使用 simulation/mock stimulation，再切换到真实 stimulation。
7. 最后再启用 Protocol A/B 的长期调度。

