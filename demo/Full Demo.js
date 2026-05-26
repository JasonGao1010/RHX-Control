"use strict";

const CORE_IDS = ["E10", "E11", "E18", "E19"];
const SUBCORE_IDS = ["E02", "E03", "E26", "E27", "E09", "E17", "E12", "E20"];
const STIM_TARGET_IDS = [...CORE_IDS, ...SUBCORE_IDS];

const fullDemoData = {
  electrodes: 32,
  hardware: {
    device: "RHS/RHX 模拟器",
    controller: "Intan RHS 32ch",
    connection: "RHS/RHX 接入路径模拟",
    rawSampleRateHz: 30000,
    processSampleRateHz: 2000,
    streams: 2,
    channelsPerStream: 16,
    bufferSeconds: 2.0,
    playbackStepSeconds: 1.1,
    outputMode: "dry-run"
  },
  parameters: {
    coreThreshold: 3.0,
    quietThreshold: 2.0,
    psdWindowSeconds: 1.0,
    psdStepSeconds: 0.5,
    bandHz: "20-40"
  },
  coreIds: CORE_IDS,
  subcoreIds: SUBCORE_IDS,
  stimTargetIds: STIM_TARGET_IDS,
  waveformIds: ["E10", "E11", "E18", "E19", "E02", "E20"],
  modules: [
    {
      key: "cpp",
      title: "C++ 核心",
      status: "done",
      text: "处理 32 通道模拟输入，完成 PSD、Core/Sub-core 判断和闭环状态切换。"
    },
    {
      key: "python",
      title: "Python 控制层",
      status: "done",
      text: "按参考流程保留 connect、configure、start、read、calculate、update、start/stop。"
    },
    {
      key: "pybind",
      title: "pybind11 封装",
      status: "done",
      text: "保留 intan_api 形态，当前用模拟数据验证接口调用顺序。"
    },
    {
      key: "rhx",
      title: "RHX 命令预览",
      status: "done",
      text: "按当前闭环时刻生成 RHX Remote TCP dry-run 命令。"
    },
    {
      key: "visual",
      title: "浏览器可视化",
      status: "done",
      text: "集中展示连接状态、波形、阵列、PSD、命令和日志。"
    },
    {
      key: "hardware",
      title: "真实硬件闭环",
      status: "blocked",
      text: "还需要真实接线、协议 A/B 安全参数、台架采集和刺激验证。"
    }
  ],
  pipeline: [
    ["32 通道输入", "按 Intan RHS/RHX 的 32 通道结构组织模拟 LFP"],
    ["降采样", "30000 Hz 到 2000 Hz"],
    ["滤波", "0.1-200 Hz 带通，50/150/200 Hz 陷波"],
    ["PSD", "滑动窗计算 20-40 Hz band power"],
    ["空间判断", "2x2 Core 和周边 8 个 Sub-core"]
  ],
  scenario: [
    {
      time: 0,
      label: "连接检查",
      state: "Monitoring",
      pattern: "check",
      action: "进入模拟连接状态，检查 32 通道缓存和阻抗状态",
      startTargets: [],
      stopTargets: [],
      ratios: {},
      signal: { lineNoiseUv: 7.2, droppedPacketsPct: 0.0, impedanceKohm: 860, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 60,
      label: "基线采集",
      state: "Monitoring",
      pattern: "baseline",
      action: "采一段安静数据，记录各通道 20-40 Hz baseline",
      startTargets: [],
      stopTargets: [],
      ratios: {},
      signal: { lineNoiseUv: 5.6, droppedPacketsPct: 0.0, impedanceKohm: 830, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 180,
      label: "线噪声升高",
      state: "Monitoring",
      pattern: "line_noise",
      action: "50 Hz 及谐波升高，陷波后 PSD 判断仍保持监测",
      startTargets: [],
      stopTargets: [],
      ratios: { E04: 1.8, E05: 1.9, E12: 1.7 },
      signal: { lineNoiseUv: 18.5, droppedPacketsPct: 0.1, impedanceKohm: 850, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 300,
      label: "运动伪迹",
      state: "Monitoring",
      pattern: "artifact",
      action: "局部大幅瞬态被标记为伪迹，不满足 2x2 Core 判定",
      startTargets: [],
      stopTargets: [],
      ratios: { E06: 2.4, E14: 2.6, E22: 2.2 },
      signal: { lineNoiseUv: 10.4, droppedPacketsPct: 0.0, impedanceKohm: 920, artifactChannels: ["E06", "E14", "E22"], saturationPct: 1.1 },
      safetyStop: false
    },
    {
      time: 480,
      label: "热点形成",
      state: "Monitoring",
      pattern: "hotspot",
      action: "E10/E11/E18 开始超过 baseline x3，记录候选 Core 并保持输出关闭",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 3.3, E11: 3.2, E18: 3.1, E19: 2.4, E02: 2.0, E20: 2.1 },
      signal: { lineNoiseUv: 8.1, droppedPacketsPct: 0.0, impedanceKohm: 875, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: true
    },
    {
      time: 600,
      label: "Core 锁定",
      state: "Monitoring",
      pattern: "hotspot",
      action: "2x2 Core 条件成立；系统仍处于监测阶段，真实输出保持关闭",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 3.8, E11: 3.6, E18: 3.5, E19: 3.4, E02: 2.3, E20: 2.2 },
      signal: { lineNoiseUv: 8.8, droppedPacketsPct: 0.0, impedanceKohm: 880, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: true
    },
    {
      time: 780,
      label: "热点衰退",
      state: "Monitoring",
      pattern: "decay",
      action: "Core 下降到停止阈值以下，但还未稳定低于 baseline x2",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 2.4, E11: 2.2, E18: 2.1, E19: 1.9, E02: 1.8, E20: 1.7 },
      signal: { lineNoiseUv: 7.9, droppedPacketsPct: 0.0, impedanceKohm: 870, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 900,
      label: "稳定计时开始",
      state: "Monitoring",
      pattern: "quiet",
      action: "Core/Sub-core 全部低于 baseline x2，开始累计 10 分钟稳定时间",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.7, E11: 1.6, E18: 1.5, E19: 1.6 },
      signal: { lineNoiseUv: 6.4, droppedPacketsPct: 0.0, impedanceKohm: 860, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 1200,
      label: "稳定中段",
      state: "Monitoring",
      pattern: "quiet",
      action: "稳定计时进行中，未达到 10 分钟门控",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.4, E11: 1.5, E18: 1.4, E19: 1.5 },
      signal: { lineNoiseUv: 5.9, droppedPacketsPct: 0.0, impedanceKohm: 845, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 1500,
      label: "启动刺激",
      state: "StimOn",
      pattern: "quiet",
      action: "稳定 10 分钟后，Core 执行 A，Sub-core 执行 B",
      startTargets: STIM_TARGET_IDS,
      stopTargets: [],
      ratios: { E10: 1.3, E11: 1.4, E18: 1.3, E19: 1.4 },
      signal: { lineNoiseUv: 6.0, droppedPacketsPct: 0.0, impedanceKohm: 852, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 1680,
      label: "刺激伪迹",
      state: "StimOn",
      pattern: "stim_artifact",
      action: "dry-run 刺激窗口内出现短暂伪迹，软件继续按滑动窗 PSD 判断",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.5, E11: 1.4, E18: 1.5, E19: 1.4, E02: 1.6, E20: 1.6 },
      signal: { lineNoiseUv: 7.5, droppedPacketsPct: 0.0, impedanceKohm: 865, artifactChannels: ["E10", "E11", "E18", "E19"], saturationPct: 0.4 },
      safetyStop: false
    },
    {
      time: 1860,
      label: "ON 稳定运行",
      state: "StimOn",
      pattern: "quiet",
      action: "刺激 ON 阶段中段，PSD 保持低于稳定阈值",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.3, E11: 1.3, E18: 1.2, E19: 1.3 },
      signal: { lineNoiseUv: 6.2, droppedPacketsPct: 0.0, impedanceKohm: 850, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 2160,
      label: "接触波动",
      state: "StimOn",
      pattern: "impedance_drift",
      action: "Sub-core 周边通道阻抗升高，记录质量提示但不触发停止",
      startTargets: [],
      stopTargets: [],
      ratios: { E20: 2.1, E21: 2.0, E28: 1.9, E10: 1.5, E11: 1.4 },
      signal: { lineNoiseUv: 9.6, droppedPacketsPct: 0.2, impedanceKohm: 1320, artifactChannels: ["E20"], saturationPct: 0.2 },
      safetyStop: false
    },
    {
      time: 2400,
      label: "Stim OFF",
      state: "StimOff",
      pattern: "quiet",
      action: "15 分钟 ON 到期，停止所有刺激，进入 10 分钟 OFF",
      startTargets: [],
      stopTargets: STIM_TARGET_IDS,
      ratios: { E10: 1.4, E11: 1.4, E18: 1.3, E19: 1.4 },
      signal: { lineNoiseUv: 6.1, droppedPacketsPct: 0.0, impedanceKohm: 855, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 2700,
      label: "OFF 恢复",
      state: "StimOff",
      pattern: "quiet",
      action: "OFF 阶段中，持续采集并维持刺激关闭",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.5, E11: 1.4, E18: 1.5, E19: 1.4 },
      signal: { lineNoiseUv: 6.5, droppedPacketsPct: 0.0, impedanceKohm: 842, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 3000,
      label: "循环重启",
      state: "StimOn",
      pattern: "quiet",
      action: "10 分钟 OFF 到期，重新进入 Stim ON",
      startTargets: STIM_TARGET_IDS,
      stopTargets: [],
      ratios: { E10: 1.6, E11: 1.5, E18: 1.4, E19: 1.5 },
      signal: { lineNoiseUv: 5.8, droppedPacketsPct: 0.0, impedanceKohm: 838, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 3060,
      label: "第二轮初期",
      state: "StimOn",
      pattern: "quiet",
      action: "第二轮刺激已启动，继续监测输入质量和 PSD",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.4, E11: 1.4, E18: 1.3, E19: 1.4 },
      signal: { lineNoiseUv: 6.0, droppedPacketsPct: 0.0, impedanceKohm: 845, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 3300,
      label: "第二轮 ON",
      state: "StimOn",
      pattern: "quiet",
      action: "第二轮 ON 稳定运行，继续监测 Core 和 Sub-core",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.5, E11: 1.4, E18: 1.4, E19: 1.5 },
      signal: { lineNoiseUv: 6.3, droppedPacketsPct: 0.1, impedanceKohm: 860, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 3600,
      label: "Core 预警",
      state: "StimOn",
      pattern: "resurgence",
      action: "Core beta 功率逐步抬升，尚未超过停止阈值",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 2.5, E11: 2.4, E18: 2.3, E19: 2.2, E02: 2.0, E20: 1.9 },
      signal: { lineNoiseUv: 7.4, droppedPacketsPct: 0.0, impedanceKohm: 890, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 3780,
      label: "安全停止",
      state: "Monitoring",
      pattern: "custom",
      action: "Core 再次超过 baseline x3，立即停止全部刺激并回到监测",
      startTargets: [],
      stopTargets: STIM_TARGET_IDS,
      ratios: { E10: 3.9, E11: 3.8, E18: 3.7, E19: 3.6, E02: 2.5, E20: 2.4 },
      signal: { lineNoiseUv: 8.2, droppedPacketsPct: 0.0, impedanceKohm: 900, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: true
    },
    {
      time: 3960,
      label: "回到监测",
      state: "Monitoring",
      pattern: "decay",
      action: "停止后继续采集，等待 Core/Sub-core 再次低于稳定阈值",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 2.2, E11: 2.1, E18: 2.0, E19: 1.9 },
      signal: { lineNoiseUv: 7.1, droppedPacketsPct: 0.0, impedanceKohm: 870, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 4320,
      label: "稳定不足",
      state: "Monitoring",
      pattern: "quiet",
      action: "PSD 已低于 baseline x2，但稳定时间还不够 10 分钟",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.7, E11: 1.6, E18: 1.5, E19: 1.6 },
      signal: { lineNoiseUv: 6.3, droppedPacketsPct: 0.0, impedanceKohm: 845, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    },
    {
      time: 4560,
      label: "长时程结束",
      state: "Monitoring",
      pattern: "quiet",
      action: "演示结束，系统回到监测，真实硬件输出仍关闭",
      startTargets: [],
      stopTargets: [],
      ratios: { E10: 1.5, E11: 1.5, E18: 1.4, E19: 1.5 },
      signal: { lineNoiseUv: 5.9, droppedPacketsPct: 0.0, impedanceKohm: 840, artifactChannels: [], saturationPct: 0.0 },
      safetyStop: false
    }
  ],
  apiCalls: [
    "connect()",
    "configure_stim(...)",
    "start()",
    "read_data()",
    "calculate(data)",
    "detect_region(data)",
    "update(time, samples)",
    "send_trigger()",
    "start_stim(targets)",
    "stop_stim()",
    "status()"
  ],
  acceptanceChecks: [
    "C++ core tests 通过",
    "Python facade tests 通过",
    "software_acceptance=PASS",
    "浏览器 demo 检查通过",
    "pybind11 源码保留，现有 intan_api 模块快速检查通过",
    "hardware_output=disabled"
  ],
  hardwareGates: [
    "4x8 电极到 RHS stream/channel 的真实接线",
    "协议 A/B 的幅值、脉宽、频率、电荷恢复等安全参数",
    "真实 Intan 32 通道实时采集",
    "真实 RHX 上传、触发、停止和急停",
    "台架验证 DSP 设置和通道命名"
  ],
  stakeholderSummary: [
    {
      title: "需求逐项可查",
      text: "需求对照页把 V1 要求、参考流程图、代码位置和测试结果放在一起。"
    },
    {
      title: "主流程可播放",
      text: "时间线覆盖连接、基线、噪声、热点、启动、循环、停止和恢复。"
    },
    {
      title: "安全边界清楚",
      text: "页面里所有刺激动作都是 dry-run，真实硬件输出没有打开。"
    },
    {
      title: "检查入口明确",
      text: "acceptance report、C++/Python 测试、页面检查和 pybind 检查都有入口。"
    }
  ],
  requirementCoverage: [
    {
      area: "运行与架构",
      requirement: "C++ 开发，兼容 Windows/Linux，预留 Intan RHS/RHX 接入路径",
      status: "已实现",
      evidence: "CMake C++ core、RHX TCP dry-run、pybind11 源码、跨平台构建路径"
    },
    {
      area: "实时采集",
      requirement: "32 通道 4x8 LFP 采集、缓存和通道映射",
      status: "仿真可演示",
      evidence: "RHS/RHX 路径模拟、2 streams x 16 ch、4x8 阵列、2.0 s buffer"
    },
    {
      area: "数据预处理",
      requirement: "30000 Hz 输入降采样至 2000 Hz，0.1-200 Hz 带通，50/150/200 Hz 陷波",
      status: "已实现",
      evidence: "信号处理链路、RequirementV1StreamProcessor、C++ core tests"
    },
    {
      area: "频谱分析",
      requirement: "滑动窗 PSD，重点分析 20-40 Hz，窗长与步长可配置",
      status: "已实现",
      evidence: "参数面板、PSD 热图、PSD ratio 条形图"
    },
    {
      area: "空间识别",
      requirement: "3-4 个相邻 2x2 通道超过 baseline x3，定义 Core，周边 8 点为 Sub-core",
      status: "已实现",
      evidence: "4x8 阵列着色、Core/Sub-core 目标列表、SpatialHotspotAnalyzer tests"
    },
    {
      area: "闭环控制",
      requirement: "默认监测；Core/Sub-core 低于 baseline x2 持续 10 min 后启动刺激",
      status: "已实现",
      evidence: "闭环时间线、Monitoring -> StimOn 场景、Python facade tests"
    },
    {
      area: "刺激时序",
      requirement: "Core 执行协议 A，Sub-core 执行协议 B，15 min ON / 10 min OFF 循环",
      status: "dry-run 可演示",
      evidence: "Stim ON/OFF 时间线、RHX upload/trigger dry-run 命令"
    },
    {
      area: "安全逻辑",
      requirement: "任意时间 Core > baseline x3 立即停止全部刺激并回到监测",
      status: "已实现",
      evidence: "安全停止场景、stop_stim 事件日志、execute stop dry-run"
    },
    {
      area: "GUI",
      requirement: "实时波形、PSD 热图、Core/Sub-core 可视化、刺激状态显示、参数调节",
      status: "页面可演示",
      evidence: "实时 LFP 波形、PSD 热图、阵列状态、顶部状态、参数面板"
    },
    {
      area: "数据与报告",
      requirement: "保存/导出软件验收数据、决策、事件和覆盖状态",
      status: "已实现",
      evidence: "run_software_acceptance.py、software_acceptance_report.json、事件日志"
    }
  ],
  flowchartCoverage: [
    {
      step: "1. intan.connect()",
      layer: "Python 闭环控制层",
      status: "仿真可演示",
      evidence: "connect:simulation，顶部显示 RHS/RHX 路径模拟"
    },
    {
      step: "2. intan.configure_stim(...)",
      layer: "Python -> pybind11",
      status: "dry-run 可演示",
      evidence: "协议 A/B 配置保留，hardware_output=false"
    },
    {
      step: "3. intan.start() / 开始采集",
      layer: "C++ Intan API 层",
      status: "仿真可演示",
      evidence: "30 kHz 原始流、2 kHz 处理流、2.0 s buffer"
    },
    {
      step: "4. data = intan.read_data()",
      layer: "采集通道",
      status: "仿真可演示",
      evidence: "32 通道样本、实时波形、通道读数"
    },
    {
      step: "5. feature = calculate(data)",
      layer: "Signal Processing / Spatial Analysis",
      status: "已实现",
      evidence: "滤波、陷波、20-40 Hz PSD、Core/Sub-core 识别"
    },
    {
      step: "6. feature > threshold ?",
      layer: "Closed-loop Controller",
      status: "已实现",
      evidence: "baseline x2/x3 参数、10/15/10 min 状态机、安全停止"
    },
    {
      step: "7. send_trigger() / start_stim() / stop_stim()",
      layer: "RHX Remote TCP dry-run",
      status: "dry-run 可演示",
      evidence: "按当前时刻生成 upload、manualstimtriggerpulse、stop 命令"
    },
    {
      step: "闭环反馈回路",
      layer: "Python 决策循环",
      status: "已实现",
      evidence: "播放仿真循环展示 Monitoring、StimOn、StimOff 和安全停止"
    }
  ],
  qualityEvidence: [
    "C++ core tests 检查电极模型、DSP、空间识别和闭环状态机",
    "Python facade tests 检查 connect/configure/start/read_data/calculate/update/start/stop/status",
    "pybind_facade 检查 intan_api 绑定层 start/read/calculate/update/status",
    "software_acceptance_report 记录 config、32 通道样本、feature、决策、事件和覆盖标志",
    "full_demo_smoke 检查展示页关键元素、覆盖统计和 dry-run 命令",
    "hardware_output=disabled，真实刺激输出没有被打开"
  ]
};

let selectedStepIndex = 0;
let playTimer = null;

const phaseDefinitions = [
  ["采集", "读取 32 通道"],
  ["处理", "滤波和 PSD"],
  ["判断", "Core/Sub-core"],
  ["输出", "start/stop"]
];

function formatHz(value) {
  return value >= 1000 ? `${value / 1000} kHz` : `${value} Hz`;
}

function formatTime(seconds) {
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = Math.round(seconds % 60);
  return `${String(minutes).padStart(2, "0")}:${String(remainingSeconds).padStart(2, "0")}`;
}

function defaultSignal(step) {
  return {
    lineNoiseUv: step.signal?.lineNoiseUv ?? 6.0,
    droppedPacketsPct: step.signal?.droppedPacketsPct ?? 0.0,
    impedanceKohm: step.signal?.impedanceKohm ?? 850,
    artifactChannels: step.signal?.artifactChannels ?? [],
    saturationPct: step.signal?.saturationPct ?? 0.0
  };
}

function buildElectrodes() {
  return Array.from({ length: 32 }, (_, index) => ({
    id: `E${String(index).padStart(2, "0")}`,
    row: Math.floor(index / 8),
    col: index % 8,
    stream: index < 16 ? 0 : 1,
    channel: index % 16,
    rhx: `A-${String(index).padStart(3, "0")}`
  }));
}

function stepByIndex(index) {
  return fullDemoData.scenario[Math.max(0, Math.min(index, fullDemoData.scenario.length - 1))];
}

function activeTargetsForStep(step) {
  if (step.activeTargets) return step.activeTargets;
  return step.state === "StimOn" ? fullDemoData.stimTargetIds : [];
}

function outputLabelForStep(step) {
  if (step.safetyStop) return "停止 dry-run";
  if (activeTargetsForStep(step).length) return "刺激 dry-run";
  return "输出关闭";
}

function sampleCountPerBuffer() {
  return Math.round(fullDemoData.hardware.rawSampleRateHz * fullDemoData.hardware.bufferSeconds);
}

function electrodeRhxId(id) {
  return `A-${id.slice(1).padStart(3, "0")}`;
}

function ratioForElectrode(step, id) {
  if (Object.prototype.hasOwnProperty.call(step.ratios, id)) {
    return step.ratios[id];
  }
  const electrodeNumber = Number(id.slice(1));
  const ripple = Math.sin(step.time * 0.006 + electrodeNumber * 0.73) * 0.12;
  const drift = Math.sin(step.time * 0.0013 + electrodeNumber * 0.19) * 0.08;
  let base = 1.0 + ripple + drift;

  if (step.pattern === "baseline" || step.pattern === "check") base += 0.05;
  if (step.pattern === "quiet") base += 0.38;
  if (step.pattern === "line_noise") base += 0.45;
  if (step.pattern === "artifact") base += defaultSignal(step).artifactChannels.includes(id) ? 1.4 : 0.3;
  if (step.pattern === "decay") {
    if (fullDemoData.coreIds.includes(id)) base += 0.85;
    else if (fullDemoData.subcoreIds.includes(id)) base += 0.55;
    else base += 0.2;
  }
  if (step.pattern === "hotspot") {
    if (fullDemoData.coreIds.includes(id)) base += 2.15;
    else if (fullDemoData.subcoreIds.includes(id)) base += 1.05;
    else base += 0.25;
  }
  if (step.pattern === "stim_artifact") {
    if (activeTargetsForStep(step).includes(id)) base += 0.48;
    else base += 0.2;
  }
  if (step.pattern === "impedance_drift") {
    if (id === "E20" || id === "E21" || id === "E28") base += 0.9;
    else base += 0.28;
  }
  if (step.pattern === "resurgence") {
    if (fullDemoData.coreIds.includes(id)) base += 1.45;
    else if (fullDemoData.subcoreIds.includes(id)) base += 0.75;
    else base += 0.25;
  }
  if (step.pattern === "custom") {
    if (fullDemoData.coreIds.includes(id)) base += 2.2;
    else if (fullDemoData.subcoreIds.includes(id)) base += 1.0;
    else base += 0.25;
  }
  return Number(Math.max(0.65, Math.min(base, 4.3)).toFixed(2));
}

function heatClassForRatio(ratio) {
  if (ratio >= fullDemoData.parameters.coreThreshold) return "hot";
  if (ratio >= fullDemoData.parameters.quietThreshold) return "warm";
  if (ratio >= 1.2) return "elevated";
  return "baseline";
}

function classifyElectrode(step, id) {
  const activeTargets = activeTargetsForStep(step);
  if (step.safetyStop && fullDemoData.coreIds.includes(id)) return "stop";
  if (activeTargets.includes(id)) return "active";
  if (fullDemoData.coreIds.includes(id)) return "core";
  if (fullDemoData.subcoreIds.includes(id)) return "subcore";
  return "idle";
}

function moduleCounts() {
  const done = fullDemoData.modules.filter((item) => item.status === "done").length;
  const blocked = fullDemoData.modules.filter((item) => item.status === "blocked").length;
  return { done, blocked, total: fullDemoData.modules.length };
}

function coverageSummary() {
  return {
    requirements: fullDemoData.requirementCoverage.length,
    flowchartSteps: fullDemoData.flowchartCoverage.length,
    acceptanceChecks: fullDemoData.acceptanceChecks.length,
    hardwareGates: fullDemoData.hardwareGates.length
  };
}

function hardwareIndicatorsForStep(step) {
  const activeCount = activeTargetsForStep(step).length;
  const signal = defaultSignal(step);
  return [
    {
      label: "控制器",
      value: fullDemoData.hardware.controller,
      detail: fullDemoData.hardware.connection,
      state: "ok"
    },
    {
      label: "采集",
      value: `${fullDemoData.hardware.streams} streams / ${fullDemoData.electrodes} ch`,
      detail: `${formatHz(fullDemoData.hardware.rawSampleRateHz)} 原始采样`,
      state: "ok"
    },
    {
      label: "缓存",
      value: `${sampleCountPerBuffer().toLocaleString()} 点`,
      detail: `${fullDemoData.hardware.bufferSeconds.toFixed(1)} s 时间窗`,
      state: "ok"
    },
    {
      label: "噪声",
      value: `${signal.lineNoiseUv.toFixed(1)} uV`,
      detail: `丢包 ${signal.droppedPacketsPct.toFixed(1)}%`,
      state: signal.lineNoiseUv > 12 || signal.droppedPacketsPct > 0.5 ? "warn" : "ok"
    },
    {
      label: "阻抗",
      value: `${signal.impedanceKohm} kOhm`,
      detail: signal.artifactChannels.length ? `伪迹 ${signal.artifactChannels.join(", ")}` : "稳定",
      state: signal.impedanceKohm > 1200 || signal.artifactChannels.length ? "warn" : "ok"
    },
    {
      label: "刺激",
      value: outputLabelForStep(step),
      detail: activeCount ? `${activeCount} 个目标` : "真实输出关闭",
      state: step.safetyStop ? "stop" : activeCount ? "active" : "idle"
    }
  ];
}

function buildWaveformSeries(step, ids = fullDemoData.waveformIds) {
  const width = 840;
  const samples = 180;
  const left = 16;
  const usableWidth = width - 32;
  const signal = defaultSignal(step);
  return ids.map((id, channelIndex) => {
    const ratio = ratioForElectrode(step, id);
    const electrodeNumber = Number(id.slice(1));
    const baseline = 30 + channelIndex * 38;
    const amplitude = 6 + Math.min(ratio, 4.2) * 5.2;
    const hasArtifact = signal.artifactChannels.includes(id);
    const isStimTarget = activeTargetsForStep(step).includes(id);
    const points = Array.from({ length: samples }, (_, sampleIndex) => {
      const x = left + (sampleIndex / (samples - 1)) * usableWidth;
      const t = sampleIndex / (samples - 1);
      const phase = t * Math.PI * 2 + step.time / 90 + electrodeNumber * 0.31;
      const beta = Math.sin(phase * (14 + (electrodeNumber % 4))) * (0.28 + ratio * 0.12);
      const theta = Math.sin(phase * 3.5 + channelIndex) * 0.35;
      const slow = Math.sin(phase * 0.55 + step.time * 0.005) * 0.42;
      const lineNoise = Math.sin(phase * 25) * (signal.lineNoiseUv / 80);
      const broadband = Math.sin(sampleIndex * 1.73 + channelIndex * 2.1) * (0.08 + signal.saturationPct / 50);
      const pulse = isStimTarget && step.state === "StimOn" && sampleIndex % 30 < 2 ? (sampleIndex % 30 === 0 ? 2.5 : -1.5) : 0;
      const artifact = hasArtifact && sampleIndex > 72 && sampleIndex < 92 ? Math.sin((sampleIndex - 72) * 0.55) * 2.3 : 0;
      const dropout = signal.droppedPacketsPct > 0.15 && sampleIndex > 118 && sampleIndex < 132 ? 0.15 : 1;
      const y = baseline - (beta + theta + slow + lineNoise + broadband + pulse + artifact) * amplitude * dropout;
      return { x: Number(x.toFixed(1)), y: Number(y.toFixed(1)) };
    });
    return {
      id,
      ratio,
      state: classifyElectrode(step, id),
      baseline,
      microvolts: Math.round(28 + ratio * 42 + signal.lineNoiseUv * 1.2 + (hasArtifact ? 95 : 0) + channelIndex * 4),
      psd: Number((ratio * (1.08 + signal.lineNoiseUv / 120)).toFixed(2)),
      points
    };
  });
}

function pointsToString(points) {
  return points.map((point) => `${point.x},${point.y}`).join(" ");
}

function eventLogForStep(step) {
  const signal = defaultSignal(step);
  const events = [
    [`t=${formatTime(step.time)}`, `read_data() 收到 ${fullDemoData.electrodes} 通道模拟 LFP 数据`],
    ["缓存", `${formatHz(fullDemoData.hardware.rawSampleRateHz)} 原始流进入 ${fullDemoData.hardware.bufferSeconds.toFixed(1)} s 缓存`],
    ["质量", `线噪声 ${signal.lineNoiseUv.toFixed(1)} uV，丢包 ${signal.droppedPacketsPct.toFixed(1)}%，阻抗 ${signal.impedanceKohm} kOhm`],
    ["处理", `${formatHz(fullDemoData.hardware.processSampleRateHz)} 处理流完成滤波、陷波和 ${fullDemoData.parameters.bandHz} Hz PSD`],
    ["判断", step.action]
  ];
  if (signal.artifactChannels.length) {
    events.push(["伪迹", `伪迹通道 ${signal.artifactChannels.join(", ")}，饱和比例 ${signal.saturationPct.toFixed(1)}%`]);
  }
  if (step.safetyStop) {
    events.push(["保护", "Core > baseline x3，保持刺激关闭，并执行 stop_stim() 保护命令"]);
  } else if (step.startTargets.length) {
    events.push(["刺激", `start_stim(${step.startTargets.length} 个目标)，Core=A，Sub-core=B`]);
  } else if (step.stopTargets.length) {
    events.push(["刺激", `stop_stim(${step.stopTargets.length} 个目标)，进入 OFF 计时`]);
  } else {
    events.push(["监测", "未满足启动条件，继续监测"]);
  }
  return events;
}

function commandPreview(step = stepByIndex(selectedStepIndex)) {
  const commands = [
    `# ${fullDemoData.hardware.device} / ${step.label}`,
    "set runmode run;",
    `# 读取 ${fullDemoData.hardware.streams} streams, ${fullDemoData.electrodes} channels, ${formatHz(fullDemoData.hardware.rawSampleRateHz)}`,
    `# t=${formatTime(step.time)}, 线噪声=${defaultSignal(step).lineNoiseUv.toFixed(1)}uV, 丢包=${defaultSignal(step).droppedPacketsPct.toFixed(1)}%`
  ];
  if (step.startTargets.length) {
    step.startTargets.forEach((id) => {
      const protocol = fullDemoData.coreIds.includes(id) ? "A" : "B";
      const rhxId = electrodeRhxId(id);
      commands.push(`# ${id} 使用 dry-run 协议 ${protocol}`);
      commands.push(`set ${rhxId}.StimEnabled true;`);
      commands.push(`set ${rhxId}.Source KeyPressF1;`);
      commands.push(`execute uploadstimparameters ${rhxId};`);
    });
    commands.push("execute manualstimtriggerpulse F1;");
  } else if (step.stopTargets.length || step.safetyStop) {
    commands.push("execute stop;");
    commands.push("# 保护停止：demo 中 hardware_output disabled");
  } else if (activeTargetsForStep(step).length) {
    commands.push("# 刺激状态保持，本窗口没有新的 upload 命令");
    commands.push("# 控制器继续监测 PSD 和安全停止阈值");
  } else {
    commands.push("# 仅监测：本窗口不发送刺激命令");
  }
  return commands;
}

function loopRows() {
  return fullDemoData.scenario.map((step) => ({
    time: formatTime(step.time),
    state: step.state,
    input: step.pattern,
    action: step.action,
    targets: [...step.startTargets, ...step.stopTargets].length
  }));
}

function phaseIndexForStep(step) {
  if (step.safetyStop) return 3;
  if (step.state === "StimOn" || step.state === "StimOff") return 3;
  if (step.pattern === "hotspot" || step.pattern === "decay" || step.pattern === "resurgence" || step.pattern === "custom") return 2;
  if (step.pattern === "check" || step.pattern === "baseline") return 0;
  return 1;
}

function renderSummary(step) {
  document.getElementById("metric-device").textContent = "模拟就绪";
  document.getElementById("metric-sample-rate").textContent = formatHz(fullDemoData.hardware.rawSampleRateHz);
  document.getElementById("metric-process-rate").textContent = formatHz(fullDemoData.hardware.processSampleRateHz);
  document.getElementById("metric-state").textContent = step.state;
  document.getElementById("metric-output").textContent = outputLabelForStep(step);
}

function renderClaimBoard() {
  const summary = coverageSummary();
  document.getElementById("claim-requirements").textContent = `${summary.requirements} 项已对照`;
  document.getElementById("claim-flowchart").textContent = `${summary.flowchartSteps} 步已映射`;
  document.getElementById("claim-tests").textContent = `${summary.acceptanceChecks} 项已跑`;
  document.getElementById("claim-hardware").textContent = `${summary.hardwareGates} 项待硬件`;
}

function renderHardwareStrip(step) {
  document.getElementById("hardware-strip").innerHTML = hardwareIndicatorsForStep(step)
    .map((item) => `
      <article class="hardware-card ${item.state}">
        <span>${item.label}</span>
        <strong>${item.value}</strong>
        <small>${item.detail}</small>
      </article>
    `)
    .join("");
}

function renderElectrodes(step) {
  const grid = document.getElementById("electrode-grid");
  grid.innerHTML = "";
  buildElectrodes().forEach((electrode) => {
    const state = classifyElectrode(step, electrode.id);
    const cell = document.createElement("button");
    cell.type = "button";
    cell.className = `electrode ${state}`;
    cell.innerHTML = `<strong>${electrode.id}</strong><span>${electrode.rhx} · ${ratioForElectrode(step, electrode.id).toFixed(1)}x</span>`;
    grid.appendChild(cell);
  });
  document.getElementById("active-target-count").textContent = `${activeTargetsForStep(step).length} 个刺激目标`;
  document.getElementById("step-summary").textContent = `t=${formatTime(step.time)}，${step.action}`;
}

function renderWaveform(step) {
  const series = buildWaveformSeries(step);
  const gridLines = series.map((item) => `
    <line class="wave-grid-line" x1="16" y1="${item.baseline}" x2="824" y2="${item.baseline}"></line>
    <text class="wave-label" x="20" y="${item.baseline - 12}">${item.id}</text>
  `);
  const traces = series.map((item, index) => `
    <polyline class="wave-line c${index} ${item.ratio >= fullDemoData.parameters.coreThreshold ? "hot" : ""}" points="${pointsToString(item.points)}"></polyline>
  `);
  document.getElementById("waveform-view").innerHTML = `
    <rect class="wave-bg" x="0" y="0" width="840" height="270"></rect>
    ${gridLines.join("")}
    ${traces.join("")}
    <text class="wave-time-label" x="710" y="252">${fullDemoData.hardware.bufferSeconds.toFixed(1)} s window</text>
  `;
  document.getElementById("sample-window").textContent = `${sampleCountPerBuffer().toLocaleString()} 点 / ${fullDemoData.hardware.bufferSeconds.toFixed(1)} s`;
}

function renderChannelReadout(step) {
  document.getElementById("channel-readout").innerHTML = buildWaveformSeries(step)
    .map((item) => `
      <article class="readout-card ${item.state}">
        <strong>${item.id}</strong>
        <span>${item.microvolts} uV</span>
        <small>PSD ${item.psd.toFixed(2)} / ${item.ratio.toFixed(1)}x</small>
      </article>
    `)
    .join("");
}

function renderHardwareMetrics(step) {
  const signal = defaultSignal(step);
  const metrics = [
    ["连接", fullDemoData.hardware.connection],
    ["采集", `${fullDemoData.hardware.streams} streams x ${fullDemoData.hardware.channelsPerStream} ch`],
    ["缓存", `${sampleCountPerBuffer().toLocaleString()} 点 / ${fullDemoData.hardware.bufferSeconds.toFixed(1)} s`],
    ["界面步进", `${fullDemoData.hardware.playbackStepSeconds.toFixed(1)} s/frame`],
    ["当前窗口", `t=${formatTime(step.time)}，${step.pattern}`],
    ["线噪声", `${signal.lineNoiseUv.toFixed(1)} uV / 丢包 ${signal.droppedPacketsPct.toFixed(1)}%`],
    ["阻抗", `${signal.impedanceKohm} kOhm`],
    ["输出", outputLabelForStep(step)]
  ];
  document.getElementById("hardware-metrics").innerHTML = metrics
    .map(([label, value]) => `<article><span>${label}</span><strong>${value}</strong></article>`)
    .join("");
}

function renderStakeholderSummary() {
  document.getElementById("stakeholder-summary").innerHTML = fullDemoData.stakeholderSummary
    .map((item) => `
      <article class="stakeholder-item">
        <strong>${item.title}</strong>
        <span>${item.text}</span>
      </article>
    `)
    .join("");
}

function renderEventLog(step) {
  document.getElementById("event-log").innerHTML = eventLogForStep(step)
    .map(([label, text]) => `<div class="event-row"><span>${label}</span><p>${text}</p></div>`)
    .join("");
}

function renderStepButtons() {
  const holder = document.getElementById("step-buttons");
  holder.innerHTML = "";
  fullDemoData.scenario.forEach((step, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = index === selectedStepIndex ? "active" : "";
    button.textContent = `${formatTime(step.time)} ${step.label}`;
    button.addEventListener("click", () => {
      selectedStepIndex = index;
      renderSelectedStep();
    });
    holder.appendChild(button);
  });
}

function renderPhaseRail(step) {
  const activeIndex = phaseIndexForStep(step);
  document.getElementById("sim-phase-rail").innerHTML = phaseDefinitions
    .map(([title, text], index) => {
      const active = index === activeIndex ? " active" : "";
      return `<div class="phase-step${active}"><strong>${title}</strong><span>${text}</span></div>`;
    })
    .join("");
}

function renderStepDetail(step) {
  const signal = defaultSignal(step);
  document.getElementById("selected-time").textContent = `t=${formatTime(step.time)}`;
  document.getElementById("step-detail").innerHTML = `
    <h3>${step.label}</h3>
    <dl>
      <dt>状态</dt><dd>${step.state}</dd>
      <dt>输入</dt><dd>${step.pattern}</dd>
      <dt>动作</dt><dd>${step.action}</dd>
      <dt>线噪声</dt><dd>${signal.lineNoiseUv.toFixed(1)} uV，丢包 ${signal.droppedPacketsPct.toFixed(1)}%</dd>
      <dt>阻抗</dt><dd>${signal.impedanceKohm} kOhm${signal.artifactChannels.length ? `，伪迹 ${signal.artifactChannels.join(", ")}` : ""}</dd>
      <dt>安全停止</dt><dd>${step.safetyStop ? "是" : "否"}</dd>
    </dl>
  `;
  const decisions = [];
  if (step.startTargets.length) decisions.push(["start", `启动 ${step.startTargets.length} 个目标`]);
  if (step.stopTargets.length) decisions.push(["stop", `停止 ${step.stopTargets.length} 个目标`]);
  if (!decisions.length) decisions.push(["monitor", "继续监测，不输出刺激"]);
  document.getElementById("decision-list").innerHTML = decisions
    .map(([kind, text]) => `<div class="decision-item ${kind}">${text}</div>`)
    .join("");
}

function renderSelectedStep() {
  const step = stepByIndex(selectedStepIndex);
  renderSummary(step);
  renderHardwareStrip(step);
  renderStepButtons();
  renderElectrodes(step);
  renderWaveform(step);
  renderChannelReadout(step);
  renderStepDetail(step);
  renderParameterPanel();
  renderPsdHeatmap(step);
  renderPsdBars(step);
  renderPhaseRail(step);
  renderHardwareMetrics(step);
  renderEventLog(step);
  renderInterfaces(step);
  const slider = document.getElementById("step-slider");
  if (slider) slider.value = String(selectedStepIndex);
}

function renderModules() {
  document.getElementById("module-grid").innerHTML = fullDemoData.modules
    .map((item) => `<article class="module-card ${item.status}"><h3>${item.title}</h3><p>${item.text}</p></article>`)
    .join("");
}

function renderPipeline() {
  document.getElementById("pipeline-list").innerHTML = fullDemoData.pipeline
    .map(([title, text]) => `<li><strong>${title}</strong><span>${text}</span></li>`)
    .join("");
}

function renderParameterPanel() {
  const params = fullDemoData.parameters;
  const values = [
    ["core-threshold", params.coreThreshold],
    ["quiet-threshold", params.quietThreshold],
    ["window-seconds", params.psdWindowSeconds],
    ["step-seconds", params.psdStepSeconds]
  ];
  values.forEach(([id, value]) => {
    const input = document.getElementById(id);
    if (input && input.value === "") input.value = String(value);
  });
  document.getElementById("parameter-readout").innerHTML = `
    <strong>当前参数</strong>
    <span>PSD ${params.bandHz} Hz，Core 阈值 baseline x${params.coreThreshold.toFixed(1)}，稳定阈值 baseline x${params.quietThreshold.toFixed(1)}，窗长 ${params.psdWindowSeconds.toFixed(2)} s，步长 ${params.psdStepSeconds.toFixed(2)} s。</span>
  `;
}

function renderPsdHeatmap(step) {
  document.getElementById("psd-heatmap").innerHTML = buildElectrodes()
    .map((electrode) => {
      const ratio = ratioForElectrode(step, electrode.id);
      const state = classifyElectrode(step, electrode.id);
      return `
        <article class="heat-cell ${heatClassForRatio(ratio)} ${state}">
          <strong>${electrode.id}</strong>
          <span>${ratio.toFixed(1)}x</span>
        </article>
      `;
    })
    .join("");
}

function renderPsdBars(step) {
  const ids = [...fullDemoData.coreIds, ...fullDemoData.subcoreIds];
  document.getElementById("psd-bars").innerHTML = ids
    .map((id) => {
      const ratio = ratioForElectrode(step, id);
      const width = Math.min(100, Math.round((ratio / 4) * 100));
      const hot = ratio >= fullDemoData.parameters.coreThreshold ? " hot" : "";
      return `<div class="psd-row${hot}"><strong>${id}</strong><div class="bar-track"><div class="bar-fill" style="width:${width}%"></div></div><span>${ratio.toFixed(1)}x</span></div>`;
    })
    .join("");
}

function renderLoopTable() {
  document.querySelector("#loop-table tbody").innerHTML = loopRows()
    .map((row) => `<tr><td>${row.time}</td><td>${row.state}</td><td>${row.input}</td><td>${row.action}</td><td>${row.targets || "-"}</td></tr>`)
    .join("");
}

function renderInterfaces(step = stepByIndex(selectedStepIndex)) {
  document.getElementById("api-list").innerHTML = fullDemoData.apiCalls
    .map((call) => `<li>${call}</li>`)
    .join("");
  document.getElementById("command-preview").textContent = commandPreview(step).join("\n");
}

function renderCoverage() {
  document.getElementById("requirement-coverage").innerHTML = fullDemoData.requirementCoverage
    .map((item) => `
      <article class="coverage-card">
        <span>${item.area}</span>
        <strong>${item.requirement}</strong>
        <em>${item.status}</em>
        <p>${item.evidence}</p>
      </article>
    `)
    .join("");
  document.getElementById("flowchart-coverage").innerHTML = fullDemoData.flowchartCoverage
    .map((item) => `
      <li>
        <strong>${item.step}</strong>
        <span>${item.layer}</span>
        <em>${item.status}</em>
        <p>${item.evidence}</p>
      </li>
    `)
    .join("");
}

function renderAcceptance() {
  document.getElementById("quality-list").innerHTML = fullDemoData.qualityEvidence
    .map((item) => `<li>${item}</li>`)
    .join("");
  document.getElementById("acceptance-list").innerHTML = fullDemoData.acceptanceChecks
    .map((item) => `<li>${item}</li>`)
    .join("");
  document.getElementById("hardware-list").innerHTML = fullDemoData.hardwareGates
    .map((item) => `<li>${item}</li>`)
    .join("");
}

function bindParameterControls() {
  const bindings = [
    ["core-threshold", "coreThreshold"],
    ["quiet-threshold", "quietThreshold"],
    ["window-seconds", "psdWindowSeconds"],
    ["step-seconds", "psdStepSeconds"]
  ];
  bindings.forEach(([id, key]) => {
    const input = document.getElementById(id);
    if (!input) return;
    input.value = String(fullDemoData.parameters[key]);
    input.addEventListener("input", () => {
      const value = Number(input.value);
      if (!Number.isFinite(value) || value <= 0) return;
      fullDemoData.parameters[key] = value;
      renderParameterPanel();
      renderPsdHeatmap(stepByIndex(selectedStepIndex));
      renderPsdBars(stepByIndex(selectedStepIndex));
    });
  });
}

function bindViewTabs() {
  document.querySelectorAll("[data-view]").forEach((button) => {
    button.addEventListener("click", () => {
      const view = button.dataset.view;
      document.querySelectorAll("[data-view]").forEach((item) => item.classList.toggle("active", item === button));
      document.querySelectorAll(".view-pane").forEach((pane) => {
        pane.classList.toggle("active", pane.id === `view-${view}`);
      });
    });
  });
}

function setPlaying(isPlaying) {
  const button = document.getElementById("play-sim");
  if (!button) return;
  button.setAttribute("aria-pressed", isPlaying ? "true" : "false");
  button.textContent = isPlaying ? "暂停仿真" : "播放仿真";
}

function stopSimulation() {
  if (playTimer !== null) {
    clearInterval(playTimer);
    playTimer = null;
  }
  setPlaying(false);
}

function advanceSimulation() {
  selectedStepIndex = (selectedStepIndex + 1) % fullDemoData.scenario.length;
  renderSelectedStep();
}

function toggleSimulation() {
  if (playTimer !== null) {
    stopSimulation();
    return;
  }
  setPlaying(true);
  playTimer = setInterval(advanceSimulation, 1100);
}

function bindSimulationControls() {
  const button = document.getElementById("play-sim");
  const slider = document.getElementById("step-slider");
  if (button) button.addEventListener("click", toggleSimulation);
  if (slider) {
    slider.max = String(fullDemoData.scenario.length - 1);
    slider.addEventListener("input", () => {
      selectedStepIndex = Number(slider.value);
      stopSimulation();
      renderSelectedStep();
    });
  }
}

function initFullDemo() {
  renderClaimBoard();
  renderStakeholderSummary();
  renderModules();
  renderPipeline();
  renderLoopTable();
  renderCoverage();
  renderAcceptance();
  bindViewTabs();
  bindParameterControls();
  bindSimulationControls();
  renderSelectedStep();
}

if (typeof window !== "undefined") {
  window.addEventListener("DOMContentLoaded", initFullDemo);
}

if (typeof module !== "undefined") {
  module.exports = {
    fullDemoData,
    formatTime,
    defaultSignal,
    buildElectrodes,
    stepByIndex,
    activeTargetsForStep,
    ratioForElectrode,
    heatClassForRatio,
    classifyElectrode,
    moduleCounts,
    coverageSummary,
    hardwareIndicatorsForStep,
    buildWaveformSeries,
    eventLogForStep,
    commandPreview,
    loopRows,
    phaseIndexForStep
  };
}
