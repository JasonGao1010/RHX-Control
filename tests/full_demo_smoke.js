"use strict";

const assert = require("assert");
const fs = require("fs");
const path = require("path");
const fullDemo = require("../demo/Full Demo.js");

const root = path.resolve(__dirname, "..");
const html = fs.readFileSync(path.join(root, "demo", "Full Demo.html"), "utf8");
const css = fs.readFileSync(path.join(root, "demo", "Full Demo.css"), "utf8");
const manualTexPath = path.join(root, "demo", "Full Demo 使用说明.tex");
const manualPdfPath = path.join(root, "demo", "Full Demo 使用说明.pdf");
const manualTex = fs.readFileSync(manualTexPath, "utf8");

assert(html.includes("BrainStim 全流程软件演示"));
assert(html.includes('id="electrode-grid"'));
assert(html.includes('id="hardware-strip"'));
assert(html.includes('id="waveform-view"'));
assert(html.includes('id="channel-readout"'));
assert(html.includes('id="hardware-metrics"'));
assert(html.includes('id="event-log"'));
assert(html.includes('id="play-sim"'));
assert(html.includes('id="step-slider"'));
assert(html.includes('id="sim-phase-rail"'));
assert(html.includes('id="step-buttons"'));
assert(html.includes('id="module-grid"'));
assert(html.includes('id="pipeline-list"'));
assert(html.includes('id="psd-bars"'));
assert(html.includes('id="parameter-panel"'));
assert(html.includes('id="psd-heatmap"'));
assert(html.includes('id="loop-table"'));
assert(html.includes('id="api-list"'));
assert(html.includes('id="command-preview"'));
assert(html.includes('id="requirement-coverage"'));
assert(html.includes('id="flowchart-coverage"'));
assert(html.includes('id="quality-list"'));
assert(html.includes('id="acceptance-list"'));
assert(html.includes('id="hardware-list"'));
assert(html.includes('id="claim-requirements"'));
assert(html.includes('id="claim-flowchart"'));
assert(html.includes('id="claim-tests"'));
assert(html.includes('id="claim-hardware"'));
assert(html.includes('id="stakeholder-summary"'));
assert(html.includes('src="Full Demo.js"'));
assert(css.includes("grid-template-areas:"));
assert(css.includes(".claim-board"));
assert(css.includes(".stakeholder-summary"));
assert(css.includes(".electrode.core"));
assert(css.includes(".electrode.subcore"));
assert(css.includes(".electrode.active"));
assert(css.includes(".electrode.stop"));
assert(css.includes(".hardware-strip"));
assert(css.includes(".live-waveform"));
assert(css.includes(".wave-line"));
assert(css.includes(".channel-readout"));
assert(css.includes(".event-log"));
assert(css.includes(".parameter-panel"));
assert(css.includes(".psd-heatmap"));
assert(css.includes(".coverage-card"));
assert(css.includes(".flowchart-list"));
assert(css.includes(".quality-list"));
assert(css.includes(".sim-controls"));
assert(css.includes(".phase-step.active"));
assert(fs.existsSync(manualPdfPath));
assert(manualTex.includes("Full Demo 使用说明"));
assert(manualTex.includes("需求对照"));
assert(manualTex.includes("哪些已验，哪些等硬件"));

const electrodes = fullDemo.buildElectrodes();
assert.strictEqual(electrodes.length, 32);
assert.deepStrictEqual(electrodes[0], {
  id: "E00",
  row: 0,
  col: 0,
  stream: 0,
  channel: 0,
  rhx: "A-000"
});
assert.strictEqual(electrodes[31].id, "E31");
assert.strictEqual(electrodes[31].stream, 1);
assert.strictEqual(electrodes[31].channel, 15);

const counts = fullDemo.moduleCounts();
assert.strictEqual(counts.done, 5);
assert.strictEqual(counts.blocked, 1);
assert.strictEqual(counts.total, 6);

const coverageSummary = fullDemo.coverageSummary();
assert.strictEqual(coverageSummary.requirements, 10);
assert.strictEqual(coverageSummary.flowchartSteps, 8);
assert.strictEqual(coverageSummary.acceptanceChecks, 6);
assert.strictEqual(coverageSummary.hardwareGates, 5);
assert.strictEqual(fullDemo.fullDemoData.stakeholderSummary.length, 4);
assert(fullDemo.fullDemoData.stakeholderSummary.some((item) => item.title.includes("需求逐项")));

assert.strictEqual(fullDemo.fullDemoData.scenario.length, 23);
assert(fullDemo.fullDemoData.scenario[fullDemo.fullDemoData.scenario.length - 1].time >= 4500);
assert(fullDemo.fullDemoData.scenario.some((step) => step.pattern === "artifact"));
assert(fullDemo.fullDemoData.scenario.some((step) => step.pattern === "line_noise"));
assert(fullDemo.fullDemoData.scenario.some((step) => step.pattern === "impedance_drift"));
assert.strictEqual(fullDemo.formatTime(4560), "76:00");

const stimOn = fullDemo.stepByIndex(9);
assert.strictEqual(stimOn.time, 1500);
assert.strictEqual(stimOn.state, "StimOn");
assert.strictEqual(fullDemo.activeTargetsForStep(stimOn).length, 12);
assert.strictEqual(fullDemo.classifyElectrode(stimOn, "E10"), "active");
assert.strictEqual(fullDemo.classifyElectrode(stimOn, "E02"), "active");
assert.strictEqual(fullDemo.classifyElectrode(stimOn, "E00"), "idle");
assert.strictEqual(fullDemo.phaseIndexForStep(stimOn), 3);

const safetyStop = fullDemo.stepByIndex(19);
assert.strictEqual(safetyStop.safetyStop, true);
assert.strictEqual(fullDemo.classifyElectrode(safetyStop, "E10"), "stop");
assert.strictEqual(fullDemo.classifyElectrode(safetyStop, "E02"), "subcore");
assert.strictEqual(fullDemo.ratioForElectrode(safetyStop, "E19"), 3.6);
assert.strictEqual(fullDemo.phaseIndexForStep(safetyStop), 3);
assert.strictEqual(fullDemo.phaseIndexForStep(fullDemo.stepByIndex(0)), 0);
assert.strictEqual(fullDemo.phaseIndexForStep(fullDemo.stepByIndex(7)), 1);
assert.strictEqual(fullDemo.fullDemoData.parameters.coreThreshold, 3.0);
assert.strictEqual(fullDemo.fullDemoData.parameters.psdWindowSeconds, 1.0);
assert.strictEqual(fullDemo.heatClassForRatio(3.1), "hot");
assert.strictEqual(fullDemo.heatClassForRatio(2.1), "warm");
assert.strictEqual(fullDemo.heatClassForRatio(1.4), "elevated");

const indicators = fullDemo.hardwareIndicatorsForStep(stimOn);
assert.strictEqual(indicators.length, 6);
assert.strictEqual(indicators[0].state, "ok");
assert.strictEqual(indicators[5].state, "active");

const artifactStep = fullDemo.fullDemoData.scenario.find((step) => step.pattern === "artifact");
assert(artifactStep);
assert(fullDemo.defaultSignal(artifactStep).artifactChannels.includes("E14"));
assert.strictEqual(fullDemo.hardwareIndicatorsForStep(artifactStep)[4].state, "warn");

const waveform = fullDemo.buildWaveformSeries(stimOn);
assert.strictEqual(waveform.length, fullDemo.fullDemoData.waveformIds.length);
assert.strictEqual(waveform[0].points.length, 180);
assert(Number.isFinite(waveform[0].points[0].x));
assert(Number.isFinite(waveform[0].points[0].y));
assert.strictEqual(waveform[0].state, "active");

const stimCommands = fullDemo.commandPreview(stimOn);
assert(stimCommands.includes("set A-010.StimEnabled true;"));
assert(stimCommands.includes("set A-010.Source KeyPressF1;"));
assert(stimCommands.includes("execute uploadstimparameters A-010;"));
assert(stimCommands.includes("execute uploadstimparameters A-002;"));
assert(stimCommands.includes("execute manualstimtriggerpulse F1;"));

const stopCommands = fullDemo.commandPreview(safetyStop);
assert(stopCommands.includes("execute stop;"));
assert(stopCommands.some((line) => line.includes("hardware_output disabled")));

const logs = fullDemo.eventLogForStep(safetyStop);
assert(logs.some(([, text]) => text.includes("stop_stim")));
assert(logs.some(([, text]) => text.includes("线噪声")));

assert.strictEqual(fullDemo.fullDemoData.requirementCoverage.length, 10);
assert(fullDemo.fullDemoData.requirementCoverage.some((item) => item.requirement.includes("参数调节")));
assert.strictEqual(fullDemo.fullDemoData.flowchartCoverage.length, 8);
assert(fullDemo.fullDemoData.flowchartCoverage.some((item) => item.step.includes("intan.connect")));
const requirementText = fullDemo.fullDemoData.requirementCoverage
  .map((item) => `${item.area} ${item.requirement} ${item.status} ${item.evidence}`)
  .join("\n");
[
  "32 通道",
  "4x8",
  "30000 Hz",
  "2000 Hz",
  "0.1-200 Hz",
  "50/150/200 Hz",
  "滑动窗 PSD",
  "20-40 Hz",
  "2x2",
  "baseline x3",
  "Sub-core",
  "baseline x2",
  "10 min",
  "协议 A",
  "协议 B",
  "15 min ON",
  "10 min OFF",
  "立即停止",
  "实时波形",
  "PSD 热图",
  "参数调节"
].forEach((text) => assert(requirementText.includes(text), `missing requirement coverage: ${text}`));
const flowchartText = fullDemo.fullDemoData.flowchartCoverage
  .map((item) => `${item.step} ${item.layer} ${item.status} ${item.evidence}`)
  .join("\n");
[
  "intan.connect",
  "intan.configure_stim",
  "intan.start",
  "intan.read_data",
  "calculate(data)",
  "feature > threshold",
  "send_trigger",
  "start_stim",
  "stop_stim",
  "闭环反馈回路"
].forEach((text) => assert(flowchartText.includes(text), `missing flowchart coverage: ${text}`));
assert(fullDemo.fullDemoData.apiCalls.includes("start()"));
assert(fullDemo.fullDemoData.apiCalls.includes("calculate(data)"));
assert(fullDemo.fullDemoData.apiCalls.includes("status()"));
assert.strictEqual(fullDemo.fullDemoData.qualityEvidence.length, 6);
assert(fullDemo.fullDemoData.qualityEvidence.some((item) => item.includes("hardware_output=disabled")));
assert(fullDemo.fullDemoData.qualityEvidence.some((item) => item.includes("pybind_facade")));

const rows = fullDemo.loopRows();
assert.strictEqual(rows[0].time, "00:00");
assert.strictEqual(rows[4].action.includes("候选 Core"), true);
assert.strictEqual(rows[9].targets, 12);
assert.strictEqual(rows[13].state, "StimOff");
assert.strictEqual(fullDemo.fullDemoData.acceptanceChecks.length, 6);
assert.strictEqual(fullDemo.fullDemoData.hardwareGates.length, 5);

console.log("full_demo_smoke passed");
