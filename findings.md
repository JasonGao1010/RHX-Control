<!-- LEGACY FILE — last updated 2026-05-12. Project migrated to Python rhx_closed_loop (2026-05-26). Current state lives in task_plan.md, worklog.md, artifact_index.md. -->

## Session 2026-05-07 21:17 +0800

### Verified Facts
- Official repository inspected: https://github.com/Intan-Technologies/Intan-RHX.
- The RHX README states the software supports Intan RHD and RHS systems, including the RHS stim/recording controller.
- The RHX README states current binaries were built with Qt 6.10.1.
- The RHX README lists required runtime files beside the executable, including `kernel.cl` and controller FPGA bitfiles.
- RHX source headers identify version 3.5.0.
- `ControllerStimRecord` is the RHX enum value for the RHS stimulation/recording controller path.
- `ControllerStimRecord` supports 8 data streams in `AbstractRHXController::maxNumDataStreams()`.
- `ControllerStimRecord` uses 16 channels per stream in `RHXDataBlock::channelsPerStream()`.
- The target 32-channel array can be represented as two RHS streams with 16 channels each, pending physical wiring confirmation.
- The key API path for per-channel stimulation is `configureStimTrigger()`, `configureStimPulses()`, `programStimReg()`, and RHS magnitude command upload through `RHXRegisters` command lists.
- RHX amplifier stimulation parameters include biphasic, biphasic with interphase delay, and triphasic shapes, per-phase amplitudes, timing, trigger source, pulse train settings, amplifier settle, and charge recovery.

### Current Hypotheses
- A standalone C++ core with mock backend is the lowest-risk first implementation path.
- Qt should be added after protocol validation and event compilation are covered by tests.
- The default logical mapping should be `E00..E15 -> stream 0 channels 0..15` and `E16..E31 -> stream 1 channels 0..15` until hardware wiring is supplied.

### Open Questions
- Exact physical wiring from the 4x8 Intan electrode array to RHS stream/channel indices.
- Required safe current, charge, frequency, duty cycle, and charge recovery limits.
- Whether triggering should be manual, digital input, analog input, scheduled by software, or mixed.
- Whether the final deliverable should be CLI, Qt GUI, RHX fork, or library plus app.

### Next Actions
- Create a C++ scaffold with electrode mapping, protocol schema, validator, compiler, mock backend, and offline tests.

## Session 2026-05-07 21:32 +0800

### Verified Facts
- User clarified the real target hardware is RHS acquisition plus stimulation.
- User clarified the first behavior can be threshold-gated stimulation: crossing a threshold starts stimulation, returning below threshold stops stimulation.
- User clarified first-version timing can be loose, with 1 to 3 seconds of latency acceptable.
- User clarified safety limits are not yet known.
- User clarified simulation or demo-mode acceptance is acceptable before real hardware validation.
- Official Intan RHX material describes remote control through TCP commands.
- RHX source includes `TCPCommandSocket` with default host `127.0.0.1` and port `5000`.
- RHX source `CommandParser` supports setting channel parameters, uploading stimulation parameters, loading/saving stimulation settings, run/stop, and manual stimulation trigger commands.
- A first C++ core scaffold now exists with electrode grid mapping, protocol schema, validator, compiler, mock backend, threshold controller, demo, and tests.
- Direct `g++` compilation and execution passed for the core tests and demo in this environment.

### Current Hypotheses
- Remote TCP should be the first hardware-facing integration route to evaluate because it leaves RHX in charge of USB/FPGA communication.
- Native RHX source integration should remain available for deeper control if TCP cannot meet a later requirement.
- Live hardware mode should stay blocked until safety limits and supervisor approval are supplied.

### Open Questions
- Exact 4x8 physical mapping to RHS stream/channel indices.
- Supervisor-approved maximum current, phase duration, pulse frequency, phase charge, and stop behavior.
- Whether RHX Remote TCP can update all required stimulation fields fast enough for the final interaction loop.

### Next Actions
- Add a Remote TCP command generator or stub backend that maps project protocols to RHX command strings.
- Add config loading and experiment log output for simulation runs.

## Session 2026-05-07 21:42 +0800

### Verified Facts
- `ThresholdController` now routes samples by `ThresholdRule::sourceElectrodeId`, so a source electrode can trigger a different target electrode in simulation.
- `RhxTcpCommandBuilder` now emits RHX parser-compatible semicolon-terminated `set` and `execute` commands for amplifier stimulation parameters, per-channel upload, and manual trigger on/off/pulse actions.
- The RHX source creates native TCP channel names from detected SPI ports and per-port native channel numbers; for paired RHS2116 streams on one port, streams 0 and 1 can appear as `A-000..A-031`.
- Direct `g++` builds and execution passed for the core tests and demo after adding the RHX TCP command builder.
- `cmake` is not installed in the current environment.

### Current Hypotheses
- Remote TCP remains the best first hardware-facing route because it lets RHX own USB and FPGA control while this project emits validated command batches.
- If the final threshold workflow needs independent software triggering for more than eight groups, native RHX integration or stimulation-settings file generation may be needed.

### Open Questions
- Actual RHX native channel names for the user's 4x8 electrode array after hardware detection.
- Whether eight manual trigger lanes (`F1..F8`) are enough for the first threshold-gated protocol grouping.
- Supervisor-approved stimulation safety limits and stop/reset requirements.

### Next Actions
- Add config loading or a dry-run CLI that prints RHX TCP command batches from a protocol file.
- Generate a mock threshold experiment log to make the simulation path report-ready.

## Session 2026-05-07 22:19 +0800

### Verified Facts
- `brainstim_demo` now runs a multi-electrode offline system simulation.
- The demo compiles protocols for `E00`, `E05`, `E16`, and `E31`.
- `E00` threshold samples can trigger both `E00` and `E05`, demonstrating source-electrode to target-electrode routing.
- The demo prints a five-frame threshold timeline with active electrode states on a 4x8 grid.
- The demo previews 100 generated RHX TCP dry-run commands for the four compiled plans.
- System CMake is installed at `/usr/bin/cmake`, version 3.28.3.
- CMake build and CTest verification pass in the current workspace.

### Current Hypotheses
- The current built-in demo is sufficient for a functional offline presentation of the system concept.
- File-based protocol loading is the most useful next improvement for showing custom scenarios.

### Open Questions
- Which sample thresholds and electrode groups should appear in the final presentation scenario.
- Whether the next demo surface should remain CLI-only or include a simple Qt grid view.

### Next Actions
- Add a user-editable protocol and timeline config file format.
- Save simulation output as a report artifact after config loading exists.

## Session 2026-05-07 22:22 +0800

### Verified Facts
- CMake build passes in the current workspace with targets `brainstim_core`, `brainstim_demo`, and `brainstim_core_tests` built successfully.
- CTest passes with 1/1 test passing for `brainstim_core_tests`.
- `./build/brainstim_demo` runs successfully and prints the 4x8 electrode mapping, four compiled stimulation plans, a five-frame threshold timeline, 100 generated RHX TCP dry-run commands, and mock backend trigger events.
- The workspace directory is not currently initialized as a Git repository.

### Current Hypotheses
- The implementation is ready for a functional offline demo checkpoint.
- Config-file driven simulation is the highest-value next engineering step because it will make scenarios editable without recompiling.

### Open Questions
- Which final demo scenario, thresholds, and electrode groups should be used for presentation.
- Whether the next user-facing layer should remain CLI-based or move toward a simple grid UI.

### Next Actions
- Add user-editable protocol and timeline config loading.
- Generate a saved simulation output artifact after config loading exists.

## Session 2026-05-07 22:30 +0800

### Verified Facts
- `demo/brainstim_visual_demo.html` is now the initial browser-based visual simulation artifact.
- The visual demo includes a 4x8 electrode grid, threshold playback controls, source-signal trace canvas, mock backend trigger event log, selected-electrode details, and RHX TCP dry-run command preview.
- `tests/visual_demo_smoke.js` verifies the visual demo HTML hooks, 32-electrode mapping, expected threshold activation states, and expected trigger event sequence.
- CTest now runs two tests in this workspace when Node is available: `brainstim_core_tests` and `visual_demo_smoke`.
- `cmake -S . -B build`, `cmake --build build`, `ctest --test-dir build --output-on-failure`, `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, and `./build/brainstim_demo` all passed after the visual demo update.

### Current Hypotheses
- The project now meets the current stage goal for an initial simulation demo with visualization.
- The next highest-value improvement is editable protocol/timeline config loading, especially if the demo scenario needs to change for a presentation.

### Open Questions
- Whether the presentation scenario should use the current four target electrodes or a different electrode group.
- Whether a browser static demo is sufficient for the upcoming checkpoint or a Qt grid view is needed later.

### Next Actions
- Present the current visual demo from `demo/brainstim_visual_demo.html`.
- Add config loading after the target demo scenario is confirmed.

## Session 2026-05-07 23:01 +0800

### Verified Facts
- The visual demo now runs a 24-second simulated timeline with 13 frames.
- The visual demo scenario now includes 4 threshold source electrodes and 8 target stimulation electrodes.
- The browser page now shows summary metrics, transition-highlighted 4x8 grid state, protocol matrix, threshold trace canvas with active-period shading, phase rail, detailed event timeline, and 200 generated RHX TCP dry-run commands.
- `tests/visual_demo_smoke.js` now verifies the 13-frame scenario, 24-second duration, 4 sources, 8 targets, peak active count of 8, 200 generated commands, and representative trigger event ordering.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, `cmake --build build`, `ctest --test-dir build --output-on-failure`, and `./build/brainstim_demo` all passed after the demo polish update.

### Current Hypotheses
- The polished browser visual demo is sufficient for the current initial delivery checkpoint.
- External scenario config loading is the next useful improvement if multiple presentation cases are needed.

### Open Questions
- Whether the current 24-second scenario matches the story the user wants to present.
- Whether a browser-only artifact is enough for the evaluator, or whether a packaged executable will be requested later.

### Next Actions
- Use `demo/brainstim_visual_demo.html` as the initial delivery demo.
- Add JSON scenario loading when the exact presentation dataset or electrode groups are confirmed.

## Session 2026-05-11 13:38 +0800

### Verified Facts
- The browser visual demo now includes a closed-loop cycle panel for acquire, evaluate, actuate, and log state per frame.
- The visual demo now includes total event count, trigger-on count, trigger-off count, and active electrode-seconds in its computed simulation summary.
- The visual demo now includes a full 32-channel map with logical electrode ID, RHS stream/channel, RHX name, source/target role, current state, and driven targets.
- The visual demo now includes a safety monitor showing simulation-only live output status, configured amplitude bound, pulse-train targets, and mock stop path.
- The RHX TCP dry-run command preview can now be filtered by target electrode while preserving the 200-command full scenario.
- `tests/visual_demo_smoke.js` now verifies the new DOM hooks, 32-event summary, 16 trigger-on events, 16 trigger-off events, 96 active electrode-seconds, source-to-target routes, channel-map rows, safety report, and command filtering.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, `cmake --build build`, `ctest --test-dir build --output-on-failure`, and `./build/brainstim_demo` passed after the visual demo enhancement.

### Current Hypotheses
- The expanded visual demo is better suited for explaining the system as a closed-loop control workflow, not just a threshold animation.
- External JSON scenario loading remains the next highest-value usability improvement because the scenario is still embedded in JavaScript.

### Open Questions
- Whether the final presentation needs custom electrode groups or a different sample timeline.
- Whether browser screenshot verification should be added after Chrome, Chromium, or Playwright is available in the environment.

### Next Actions
- Use `demo/brainstim_visual_demo.html` as the improved current demo artifact.
- Add editable scenario/config loading when custom presentation cases are needed.

## Session 2026-05-11 13:50 +0800

### Verified Facts
- The browser visual demo UI is now localized to Chinese for user-facing headings, buttons, metrics, legends, table headers, panel descriptions, state labels, and dynamic status text.
- Technical names and command tokens remain untranslated, including `BrainStim`, `RHS/RHX`, `RHX TCP Dry Run`, `E00`, `A-000`, `trigger_on`, `trigger_off`, `SinglePulse`, `PulseTrain`, `uV`, `uA`, `KeyPressF*`, and generated RHX `set` / `execute` commands.
- `tests/visual_demo_smoke.js` now checks the Chinese UI hooks while preserving command and protocol assertions.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, `cmake --build build`, `ctest --test-dir build --output-on-failure`, and `./build/brainstim_demo` passed after localization.

### Current Hypotheses
- Keeping hardware/protocol/command identifiers in English is clearer because they match RHX/API terms and generated command syntax.
- The visual demo is easier for a Chinese-speaking evaluator to navigate after localization.

### Open Questions
- Whether the CLI demo should also be localized later, or whether it should stay English as developer/debug output.

### Next Actions
- Open `demo/brainstim_visual_demo.html` in a browser to review the Chinese UI.
- If the Chinese wording still feels too technical, simplify panel labels further without changing protocol identifiers.

## Session 2026-05-11 13:56 +0800

### Verified Facts
- The browser visual demo layout now has a top-level `主观察区` / `cockpit-panel` that keeps the 4x8 electrode array, playback controls, selected-electrode details, sample readout, closed-loop cycle, and current-frame decisions together.
- The visual demo CSS now uses larger fixed font sizes instead of viewport-scaled `clamp(...)` font sizing.
- Key readable elements were enlarged: metric values, panel headings, metric pills, electrode IDs, electrode cells, playback buttons, loop cards, event logs, tables, and command preview text.
- The lower panels remain available for details: threshold trace, protocol matrix, simulation events, channel map, safety monitor, and RHX TCP command preview.
- `tests/visual_demo_smoke.js` now checks that the cockpit layout is present.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, `cmake --build build`, `ctest --test-dir build --output-on-failure`, and `./build/brainstim_demo` passed after the layout/readability optimization.

### Current Hypotheses
- The demo is now easier to watch from a single area because the main control loop state and electrode grid are no longer split into separate distant panels.
- Further layout tuning should be based on an actual browser screenshot or user visual feedback.

### Open Questions
- Whether the user wants a presentation mode that hides lower technical panels and keeps only the grid, curve, and event summary on screen.

### Next Actions
- Open `demo/brainstim_visual_demo.html` and review whether the top `主观察区` is readable enough on the target display.
- Add a one-click presentation mode if the page is still too dense.

## Session 2026-05-11 14:03 +0800

### Verified Facts
- The browser visual demo is now organized as a single-screen dashboard on desktop-width viewports: left electrode array, center threshold trace, right playback/closed-loop/events, and bottom detail switcher.
- Protocol matrix, channel map, safety monitor, and RHX TCP commands are no longer separate stacked panels; they are available through the `详情切换` tab panel.
- Desktop CSS sets the page shell to `height: 100vh` and `overflow: hidden`, while detailed tables/logs/commands scroll inside their own panel regions.
- Narrow screens still fall back to a vertical layout with page scrolling through a media query.
- `tests/visual_demo_smoke.js` now verifies the new array/side/detail panel markers and detail-tab controls.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, `cmake --build build`, `ctest --test-dir build --output-on-failure`, and `./build/brainstim_demo` passed after the one-screen dashboard refactor.

### Current Hypotheses
- This layout should reduce wasted blank space and make live explanation easier because the main grid, curve, controls, loop state, and event log stay visible together.
- If the target display is small, a dedicated presentation mode may still be useful to hide metrics and detail tabs.

### Open Questions
- Whether the target presentation screen is desktop widescreen, laptop, or projector; this affects final sizing.
- Whether the detail tabs should default to `事件` or `协议` during presentation.

### Next Actions
- Open `demo/brainstim_visual_demo.html` in the target browser and verify whether the desktop view fits in one screen.
- If there is still vertical scrolling on the target display, reduce the metric strip or add a presentation-mode toggle.

## Session 2026-05-11 14:07 +0800

### Verified Facts
- The threshold trace panel now receives a larger share of the desktop dashboard width through updated `workspace-grid` column sizing.
- The trace canvas now redraws using its actual rendered CSS size and device pixel ratio, instead of relying on the fixed `width="1100" height="420"` drawing buffer that could be scaled down by CSS.
- `node --check demo/brainstim_visual_demo.js` and `node tests/visual_demo_smoke.js` passed after the trace layout/readability fix.

### Current Hypotheses
- The threshold curve labels should no longer appear horizontally squeezed on desktop-width displays because the browser is no longer shrinking a fixed-size canvas drawing into a narrower panel.

### Open Questions
- Exact visual fit still depends on the target browser window width and display scaling.

### Next Actions
- Open `demo/brainstim_visual_demo.html` in the target browser and check whether the threshold curve text is readable without horizontal compression.

## Session 2026-05-11 14:17 +0800

### Verified Facts
- The browser demo now has a top-level `演示模式` toggle button.
- Enabling presentation mode adds the `presentation-mode` class to the app shell, hides the metric strip, detail tabs, event panel, and source sample readout, and gives the main space to the electrode array, threshold curve, playback controls, and closed-loop decision panel.
- The toggle changes to `完整模式` while presentation mode is active, so the full technical dashboard can be restored without reloading the page.
- The threshold curve is redrawn after mode switches so the canvas uses the new visible panel size.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, and `ctest --test-dir build --output-on-failure` passed after adding presentation mode.

### Current Hypotheses
- Presentation mode should better match explanation/demo use because it removes secondary technical panels and keeps the main closed-loop story visible together.

### Open Questions
- Final visual fit still needs manual browser inspection on the target display because browser screenshot tooling is unavailable in this environment.

### Next Actions
- Open `demo/brainstim_visual_demo.html`, click `演示模式`, and verify whether the array, threshold trace, controls, and closed-loop decisions fit comfortably on one screen.

## Session 2026-05-11 14:23 +0800

### Verified Facts
- The desktop visual demo workspace now uses two columns: a wide left column and a fixed-width right side panel.
- In complete mode, the left column is ordered from top to bottom as `4x8 电极阵列`, `阈值曲线`, and `详情切换`; the right side panel remains assigned to the full height of the workspace.
- In presentation mode, the left column is ordered from top to bottom as `4x8 电极阵列` and `阈值曲线`; the existing right-side presentation content remains unchanged.
- The threshold trace is now wide and shallow in both modes instead of being a narrow center panel.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, and `ctest --test-dir build --output-on-failure` passed after the layout change.

### Current Hypotheses
- The new two-column layout should look cleaner because the trace panel has more horizontal room and less vertical dominance.

### Open Questions
- Final visual fit still depends on the target display height and browser zoom level.

### Next Actions
- Open `demo/brainstim_visual_demo.html` and verify both complete mode and presentation mode on the target display.

## Session 2026-05-11 14:25 +0800

### Verified Facts
- The visual demo CSS now gives the electrode-array row a smaller share of the left column and gives more height to the threshold trace and detail sections below it.
- Complete-mode electrode cells were reduced from 58px minimum height to 48px, with tighter electrode-grid and legend spacing.
- Presentation-mode electrode cells were reduced from 68px minimum height to 56px, and the presentation left-column row split now reserves more height for the threshold trace.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, and `ctest --test-dir build --output-on-failure` passed after the CSS-only layout change.

### Current Hypotheses
- The 4x8 electrode array should now feel flatter and leave more vertical room for the trace/detail panels below it without changing the right-side control panel.

### Open Questions
- Exact visual balance still needs manual browser inspection on the target display.

### Next Actions
- Open `demo/brainstim_visual_demo.html` and confirm whether the array height is now low enough in both complete mode and presentation mode.

## Session 2026-05-11 14:33 +0800

### Verified Facts
- The browser demo now includes a `关键时刻跳转` button row under the timeline with five predefined moments: `初始`, `首次触发`, `多电极触发`, `恢复关闭`, and `反向触发`.
- The right-side control area now includes a live `当前帧解释` card that explains the current frame in plain language, including source sample values, threshold crossing/release, opened/closed targets, and current active targets.
- The explanation logic groups multiple targets driven by the same source into one sentence, for example `E16=132.0 uV 超过 120 uV，打开 E16 / E17 / E18`.
- Presentation mode still shows the key moment buttons and frame explanation card, while secondary sample/detail/event views remain hidden as before.
- `buildKeyMoments` and `explainFrame` are exported and covered by `tests/visual_demo_smoke.js`.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, and `ctest --test-dir build --output-on-failure` passed after adding the new demo guidance features.

### Current Hypotheses
- The demo should be easier to explain live because users can jump directly to representative frames and read a one-card explanation instead of inferring everything from the curve and tables.

### Open Questions
- Final visual fit of the added controls on the target display still needs browser inspection.

### Next Actions
- Open `demo/brainstim_visual_demo.html`, try each key moment button, and verify whether the explanation card wording is clear enough for a non-technical viewer.

## Session 2026-05-11 14:35 +0800

### Verified Facts
- The visual demo desktop workspace columns now use an approximate 2:1 ratio: left column `minmax(680px, 2fr)`, right column `minmax(340px, 1fr)`.
- Presentation mode uses the same 2:1 left/right column ratio.
- The intermediate 1181px-1380px desktop breakpoint now keeps the same proportional intent with `minmax(660px, 2fr)` and `minmax(320px, 1fr)`.
- `tests/visual_demo_smoke.js` now asserts the main 2:1 grid column setting.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, and `ctest --test-dir build --output-on-failure` passed after the column-ratio change.

### Current Hypotheses
- The right-side control/explanation panel should now have more room, while the left array/trace/detail column remains wide enough for the 4x8 grid and threshold trace.

### Open Questions
- Exact perceived balance still needs manual browser inspection at the target window size and zoom level.

### Next Actions
- Open `demo/brainstim_visual_demo.html` and check whether the right column feels wide enough in complete mode and presentation mode.

## Session 2026-05-11 14:44 +0800

### Verified Facts
- The visible text under the `4x8 电极阵列` was a layout bug caused by flattening the array panel while leaving the electrode grid, legend, and selected-electrode detail block competing for too little vertical space.
- The array panel now uses an internal grid layout with rows `auto minmax(0, 1fr) auto auto`, so the header, electrode grid, legend, and compact details occupy separate rows instead of visually overlapping.
- The electrode grid now uses explicit 4-row sizing with `grid-template-rows: repeat(4, minmax(0, 1fr))`, and electrode cells no longer enforce a fixed minimum height that can overflow the panel.
- The compact selected-electrode detail block now shows only the first four detail pairs in the array panel; full details remain available through `详情切换`.
- `tests/visual_demo_smoke.js` now asserts the internal array-panel row layout and compact-detail hiding rule.
- `node --check demo/brainstim_visual_demo.js`, `node tests/visual_demo_smoke.js`, and `ctest --test-dir build --output-on-failure` passed after the layout-overlap fix.

### Current Hypotheses
- The array panel should no longer show detail text underneath or through the electrode-grid background at the target screen size.

### Open Questions
- Manual browser inspection is still needed because no browser screenshot tool is available in this environment.

### Next Actions
- Open `demo/brainstim_visual_demo.html` and confirm the `4x8 电极阵列` panel no longer has overlapping text at the bottom.

## Session 2026-05-11 14:50 +0800

### Verified Facts
- A client-facing demo usage and feature document was added at `demo/brainstim_visual_demo_使用说明.md`.
- The document explains how to open the static browser demo, how to use presentation mode, how to interpret the electrode array, threshold curve, playback controls, key moments, current-frame explanation, closed-loop panel, and detail tabs.
- The document lists implemented capabilities, current simulation-only boundaries, client acceptance questions, a recommended demonstration flow, and verification commands/results.
- The document explicitly states that the current demo is offline simulation, does not connect to real RHS/RHX hardware, and does not output real stimulation.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed after adding the documentation.

### Current Hypotheses
- The new document should be suitable for sending to a client for review because it separates usage, feature coverage, limitations, and acceptance points in plain Chinese.

### Open Questions
- Whether the client prefers a Word/PDF version instead of Markdown.

### Next Actions
- Share `demo/brainstim_visual_demo_使用说明.md` with the client together with the `demo/` folder, or convert it to PDF/Word if needed.

## Session 2026-05-11 14:54 +0800

### Verified Facts
- The client-facing demo instructions were converted from Markdown to XeLaTeX source at `demo/brainstim_visual_demo_使用说明.tex`.
- A compiled PDF was generated at `demo/brainstim_visual_demo_使用说明.pdf`; `pdfinfo` reports 6 pages and title `BrainStim 可视化仿真 Demo 使用说明`.
- The previous Markdown file `demo/brainstim_visual_demo_使用说明.md` was removed per the user's request to avoid Markdown delivery.
- XeLaTeX compiled successfully twice with `xelatex -interaction=nonstopmode -halt-on-error -output-directory=demo demo/brainstim_visual_demo_使用说明.tex`.
- Generated auxiliary files `.aux`, `.log`, and `.out` were removed after successful compilation.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed after the documentation format conversion.

### Current Hypotheses
- The PDF is now suitable as the client-facing handout while the `.tex` file preserves the editable XeLaTeX source.

### Open Questions
- Whether the user wants additional branding, screenshots, or a cover page with company/project metadata.

### Next Actions
- Send `demo/brainstim_visual_demo_使用说明.pdf` with the `demo/` folder, or further polish the PDF with screenshots if requested.

## Session 2026-05-11 14:58 +0800

### Verified Facts
- The XeLaTeX demo instruction document was revised to remove informal/internal wording such as `甲方`, `推荐`, `建议`, `怎么看`, `怎么打开`, and similar phrasing.
- The document title and PDF metadata now use the formal title `BrainStim 可视化仿真演示系统说明书`.
- Sections were renamed or reworded to formal delivery language, including `系统概述`, `运行方式`, `使用方式`, `验收关注点`, and `演示流程`.
- The PDF was regenerated successfully with XeLaTeX and remains 6 pages.
- Generated XeLaTeX auxiliary files were removed; only `demo/brainstim_visual_demo_使用说明.tex` and `demo/brainstim_visual_demo_使用说明.pdf` remain for the instruction document.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed during this documentation revision pass.

### Current Hypotheses
- The instruction PDF is now more appropriate for direct external delivery because it avoids internal role references and conversational wording.

### Open Questions
- Whether additional project branding or screenshots are required for the final client-facing package.

### Next Actions
- Visually inspect `demo/brainstim_visual_demo_使用说明.pdf` in a PDF viewer before sending.

## Session 2026-05-11 15:00 +0800

### Verified Facts
- The XeLaTeX instruction document was restructured into a compact 7-section format: `文档目的`, `交付文件与运行方式`, `功能范围`, `界面说明`, `标准演示流程`, `验收检查项`, and `验证记录`.
- The document was reduced from 6 PDF pages to 3 PDF pages while preserving run instructions, feature coverage, version boundaries, acceptance checks, and verification commands.
- Informal/internal wording checks found no matches for `甲方`, `推荐`, `建议`, `怎么看`, `怎么打开`, or similar terms in the `.tex` source.
- The regenerated PDF metadata reports title `BrainStim 可视化仿真演示系统说明书` and 3 pages.
- Only `demo/brainstim_visual_demo_使用说明.tex` and `demo/brainstim_visual_demo_使用说明.pdf` remain for the instruction document; auxiliary XeLaTeX files were removed.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed after the documentation restructuring.

### Current Hypotheses
- The revised PDF is more suitable for direct external delivery because it is shorter, more structured, and avoids internal/口语 phrasing.

### Open Questions
- Whether screenshots should be added later; this would improve visual clarity but increase page count.

### Next Actions
- Visually inspect the 3-page PDF and send it with the `demo/` folder if the layout is acceptable.

## Session 2026-05-11 15:03 +0800

### Verified Facts
- The XeLaTeX instruction document no longer contains the sections `文档目的`, `版本边界`, `验收检查项`, or `验证记录`.
- The remaining document structure is `交付文件与运行方式`, `功能范围`, `界面说明`, and `标准演示流程`.
- A one-line `安全说明` entry was retained inside `功能范围` to avoid implying real RHS/RHX hardware output is enabled.
- The regenerated PDF metadata reports title `BrainStim 可视化仿真演示系统说明书` and 2 pages.
- Only `demo/brainstim_visual_demo_使用说明.tex` and `demo/brainstim_visual_demo_使用说明.pdf` remain for the instruction document; auxiliary XeLaTeX files were removed.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed after the section deletion.

### Current Hypotheses
- The revised 2-page PDF now matches the user's request for a shorter document without the removed sections.

### Open Questions
- Whether the remaining `安全说明` row should also be removed or kept for clarity before external delivery.

### Next Actions
- Visually inspect `demo/brainstim_visual_demo_使用说明.pdf` and confirm the two-page layout before sending.

## Session 2026-05-11 15:05 +0800

### Verified Facts
- The first section title in `demo/brainstim_visual_demo_使用说明.tex` was changed from `交付文件与运行方式` to `文件说明与运行方式`.
- The first table column widths were adjusted from `0.28/0.64` to `0.42/0.50`, giving the filename column enough width for long filenames.
- The regenerated PDF remains 2 pages with title `BrainStim 可视化仿真演示系统说明书`.
- XeLaTeX no longer reports the previous overfull hbox warning for the long filename; only existing fontspec warnings remain.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed after the documentation layout update.

### Current Hypotheses
- The first section now reads less like internal delivery packaging and the table should look less cramped in the PDF.

### Open Questions
- Whether the filename table should be removed entirely if the document needs to be even more presentation-oriented.

### Next Actions
- Visually inspect the first table in `demo/brainstim_visual_demo_使用说明.pdf`.

## Session 2026-05-11 15:06 +0800

### Verified Facts
- The `功能范围` table in `demo/brainstim_visual_demo_使用说明.tex` now uses `0.16\linewidth` for the category column and `0.76\linewidth` for the content column, widened from the previous `0.22/0.70` split.
- The regenerated PDF remains 2 pages with title `BrainStim 可视化仿真演示系统说明书`.
- XeLaTeX compilation no longer reports overfull/underfull table warnings for this document; only existing fontspec warnings remain.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed after the table-width adjustment.

### Current Hypotheses
- The wider content column should reduce or remove unwanted line wrapping in the `功能范围` table.

### Open Questions
- Final confirmation requires visual inspection in a PDF viewer.

### Next Actions
- Open `demo/brainstim_visual_demo_使用说明.pdf` and verify the `功能范围` table line breaks visually.

## Session 2026-05-11 15:08 +0800

### Verified Facts
- A `\newpage` was inserted immediately before `\section{界面说明}` in `demo/brainstim_visual_demo_使用说明.tex`.
- The regenerated PDF remains 2 pages with title `BrainStim 可视化仿真演示系统说明书`.
- XeLaTeX compilation succeeded; only existing fontspec warnings remain.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed after the pagination change.

### Current Hypotheses
- Section 3 `界面说明` now starts on a new page as requested.

### Open Questions
- Final confirmation requires visual inspection in a PDF viewer.

### Next Actions
- Open `demo/brainstim_visual_demo_使用说明.pdf` and verify that `界面说明` starts at the top of page 2.

## Session 2026-05-11 15:13 +0800

### Verified Facts
- The instruction document title in `demo/brainstim_visual_demo_使用说明.tex` was changed to `Demo说明书`.
- The title-page author and date fields were set empty, removing the visible `BrainStim 项目` and date from below the title.
- PDF metadata title now reports `Demo说明书`, and metadata author is empty.
- The title was wrapped with an empty `\CJKecglue` override so the visible/extracted title appears as `Demo说明书` without an inserted space between `Demo` and `说明书`.
- The regenerated PDF remains 2 pages.
- `ctest --test-dir build --output-on-failure` passed after the title update.

### Current Hypotheses
- The title area now matches the requested direct-delivery format.

### Open Questions
- Whether the filename should also be renamed from `brainstim_visual_demo_使用说明.pdf` to a shorter external-facing name.

### Next Actions
- Open the PDF and visually confirm the cover/title block before sending.

## Session 2026-05-11 15:15 +0800

### Verified Facts
- The demo instruction PDF was renamed from `demo/brainstim_visual_demo_使用说明.pdf` to `demo/README.pdf`.
- The XeLaTeX source `demo/brainstim_visual_demo_使用说明.tex` was deleted per the user's request to keep only PDF and demo files.
- No `demo/brainstim_visual_demo_使用说明.md`, `.tex`, or old `.pdf` remains.
- The `demo/` directory now contains only `README.pdf`, `brainstim_visual_demo.html`, `brainstim_visual_demo.css`, and `brainstim_visual_demo.js`.
- `demo/README.pdf` is a 2-page PDF with metadata title `Demo说明书`.
- `node tests/visual_demo_smoke.js` and `ctest --test-dir build --output-on-failure` passed after the cleanup.

### Current Hypotheses
- The `demo/` folder is now cleaner for external sharing because it contains only the runnable demo files and the README PDF.

### Open Questions
- Whether the root `README.md` should be updated to mention `demo/README.pdf`; not changed in this pass.

### Next Actions
- Share the `demo/` folder containing the three static demo files plus `README.pdf`.

## Session 2026-05-11 16:52 +0800

### Verified Facts
- `docs/项目需求说明 V1.docx` requires a PSD-based closed-loop workflow: 32-channel LFP acquisition, 2000 Hz downsampling, 0.1-200 Hz band-pass filtering, 50/150/200 Hz notch filtering, 20-40 Hz PSD, 2x2 Core detection, surrounding Sub-core selection, a 10 min quiet gate, 15 min Stim ON / 10 min Stim OFF cycling, and immediate stop when Core exceeds `baseline x3`.
- `include/brainstim/signal_processing.h` and `src/signal_processing.cpp` now provide `bandPowerDft` for dependency-free offline band-power checks over configurable frequency ranges.
- `include/brainstim/spatial_hotspot.h` and `src/spatial_hotspot.cpp` now provide `SpatialHotspotAnalyzer`, which detects the strongest qualifying 2x2 Core region when at least 3 of 4 electrodes exceed `baseline x3` and returns valid surrounding Sub-core electrode IDs.
- `SpatialHotspotAnalyzer::quiet` now treats missing Core/Sub-core PSD samples as not quiet, so incomplete data cannot satisfy the 10 min stimulation-start gate.
- `include/brainstim/closed_loop_controller.h` and `src/closed_loop_controller.cpp` now provide an offline state machine for Monitoring, StimOn, and StimOff with 10 min quiet-stability, 15 min ON / 10 min OFF cycling, protocol labels `A` for Core and `B` for Sub-core, and safety-stop decisions when Core exceeds `baseline x3`.
- `tests/test_core.cpp` now covers 30 Hz vs 10 Hz band-power discrimination, 2x2 Core/Sub-core detection, missing-sample quiet rejection, the 10/15/10 min closed-loop cycle, and Core-threshold stop behavior.
- `cmake --build build && ctest --test-dir build --output-on-failure`, the README fallback `g++` command plus `./build_brainstim_core_tests`, `node tests/visual_demo_smoke.js`, and `./build/brainstim_demo` passed after this change.

### Current Hypotheses
- The most useful next implementation step is connecting the new PSD/Core/Sub-core state machine to a demo or stream-processing path before attempting live RHX stimulation.

### Open Questions
- The concrete stimulation protocol values for requirement labels `A` and `B` are still undefined: current, phase duration, pulse count/frequency, charge recovery, and safety limits need lab confirmation.
- The physical 4x8-to-RHS channel wiring remains unconfirmed.
- The exact baseline calibration method and sliding PSD window length/step are not specified in the requirement document.

### Next Actions
- Add a small PSD/Core/Sub-core scenario to `brainstim_demo`, or build the live preprocessing input path: acquisition buffer, 2000 Hz downsampling, 0.1-200 Hz band-pass, 50/150/200 Hz notch, sliding-window PSD, and baseline calibration.

## Session 2026-05-12 00:10 +0800

### Verified Facts
- `include/brainstim/stream_processor.h` and `src/stream_processor.cpp` now provide `RequirementV1StreamProcessor` for the V1 simulated-input preprocessing path.
- The stream processor validates 32 equal-length channels, downsamples integer-ratio input from 30000 Hz to 2000 Hz, applies lightweight 0.1-200 Hz filtering plus 50/150/200 Hz notch filters, computes sliding-window 20-40 Hz band power, and calibrates per-channel baselines.
- `tests/test_core.cpp` now covers the preprocessing path with synthetic 32-channel LFP blocks and verifies that a 3-channel 30 Hz hotspot is converted into the expected 2x2 Core region.
- `src/brainstim_demo.cpp` now prints a requirement V1 scenario from simulated raw LFP input through PSD/Core/Sub-core detection and 10 min quiet, 15 min ON, 10 min OFF, and safety-stop controller decisions.
- `cmake --build build`, `ctest --test-dir build --output-on-failure`, `node tests/visual_demo_smoke.js`, `./build/brainstim_demo`, the README fallback `g++` command, and `./build_brainstim_core_tests` passed after this change.

### Current Hypotheses
- The largest remaining software gap is no longer offline PSD/Core/Sub-core logic; it is connecting the core to either a Python/pybind11 facade like the reference flowchart or a live Intan acquisition adapter.
- A pybind11 facade should first wrap mock/dry-run behavior before exposing live hardware controls.

### Open Questions
- The exact protocol A/B stimulation values remain undefined: current, phase duration, pulse count/frequency, charge recovery, refractory limits, and emergency stop policy need lab approval.
- Physical 4x8 electrode-to-RHS channel wiring remains unconfirmed.
- The current filters are lightweight offline DSP scaffolding; final live use needs validation on bench recordings.

### Next Actions
- Add a Python/pybind11-compatible facade for `connect`, `configure_stim`, `read_data`, `send_trigger`, `start_stim`, and `stop_stim`, or connect a live Intan input buffer if hardware integration is the next priority.

## Session 2026-05-12 00:19 +0800

### Verified Facts
- The local Python environment does not currently provide `pybind11`; `python3 -c 'import pybind11'` failed with `ModuleNotFoundError`.
- `python/brainstim_api.py` now implements a no-hardware `IntanSoftwareController` facade with `connect`, `configure_stim`, `read_data`, `detect_region`, `update`, `apply_decision`, `send_trigger`, `start_stim`, and `stop_stim`.
- `python/run_closed_loop_demo.py` runs a full no-hardware Python closed-loop scenario: hotspot detection, quiet monitoring, 10 min start gate, 15 min ON, 10 min OFF, restart, and safety stop.
- `bindings/intan_api_pybind.cpp` now provides optional pybind11 binding source for a dry-run `intan_api.IntanController`; it is disabled by default in CMake and requires pybind11 before it can be built.
- `CMakeLists.txt` now has `BRAINSTIM_BUILD_PYTHON_BINDINGS` defaulting to OFF and registers `tests/test_python_facade.py` as a CTest test when Python3 is available.
- `docs/software_only_acceptance.md` records which V1 requirements are software-verifiable without hardware and which remain hardware-gated.
- `cmake --build build`, `ctest --test-dir build --output-on-failure`, `python3 python/run_closed_loop_demo.py`, `python3 -m py_compile ...`, the README fallback `g++` command plus `./build_brainstim_core_tests`, and `./build/brainstim_demo` passed after this change.

### Current Hypotheses
- With no hardware available, the next useful software-only step is adding file-based protocol/config loading and dry-run scenario selection, so protocol A/B placeholders can be reviewed without editing code.
- Building the optional pybind11 module should wait until pybind11 is intentionally installed in the environment.

### Open Questions
- Whether the final software deliverable should prioritize a CLI/config workflow or a Qt desktop shell next.
- Protocol A/B biological and hardware safety values remain undefined.
- Physical wiring and live RHX stream/channel naming still need hardware confirmation later.

### Next Actions
- Add JSON/YAML-like config loading for protocol A/B dry-run parameters and closed-loop scenario selection, then validate it through CTest and the Python facade.

## Session 2026-05-12 01:35 +0800

### Verified Facts
- `python/brainstim_api.py` now supports JSON-backed demo configuration through `load_demo_config`, `controller_from_config`, `protocols_from_config`, and `scenario_from_config`.
- `python/run_closed_loop_demo.py` now accepts `--config` and can run the no-hardware closed-loop scenario from a file instead of hard-coded steps.
- `config/software_demo_config.json` now defines closed-loop timing, threshold ratios, protocol A/B dry-run placeholders, and scenario steps including custom per-electrode PSD ratios.
- `tests/test_python_facade.py` now verifies config loading, protocol placeholder propagation, custom scenario ratios, and the resulting start/stop event path.
- `.gitignore` now excludes `__pycache__/` and `*.pyc`; generated Python bytecode caches were removed from the workspace.
- `python3 python/run_closed_loop_demo.py --config config/software_demo_config.json`, `python3 tests/test_python_facade.py`, `python3 -m py_compile ...`, `cmake --build build`, `ctest --test-dir build --output-on-failure`, `node tests/visual_demo_smoke.js`, the README fallback `g++` command plus `./build_brainstim_core_tests`, and `./build/brainstim_demo` passed after this change.

### Current Hypotheses
- The software-only workflow is now ready for a small report/export layer that records each dry-run decision and protocol placeholder into a shareable artifact.
- A Qt or richer UI should wait until the CLI/config workflow is stable enough to be a backend for the UI.

### Open Questions
- Whether the next deliverable should be a command-line dry-run report generator or a desktop GUI shell.
- Protocol A/B real stimulation values remain undefined and must stay placeholders until lab approval.
- Live hardware channel naming and DSP validation still require device access later.

### Next Actions
- Add a dry-run report export command that reads `config/software_demo_config.json`, runs the Python facade, and writes a timestamped software verification report.

## Session 2026-05-12 01:46 +0800

### Verified Facts
- Added a software-only acceptance report path through `python/brainstim_acceptance.py` and `python/run_software_acceptance.py`.
- The report records config validation, 32-channel sample summaries, Core/Sub-core region decisions, start/stop decisions, event logs, and coverage flags without enabling hardware output.
- `python/brainstim_api.py` now rejects unknown scenario patterns, custom steps without ratios, and ratio entries for unknown electrode ids.
- Verification target added to CTest as `software_acceptance_report`; report output path is `build/software_acceptance_report.json`.
- Added `docs/software_completion_audit.md`, which maps each V1/reference-flowchart software requirement to concrete artifacts and leaves only live hardware gates open.
- Optional pybind11 build initially failed because `brainstim_core` was not compiled with position-independent code; `CMakeLists.txt` now sets `POSITION_INDEPENDENT_CODE ON` for `brainstim_core`.

### Current Hypotheses
- The remaining work before declaring the software-only scope complete is an explicit audit against the V1 requirement document and reference flowchart.

### Open Questions
- Exact physical wiring and lab-approved stimulation parameters remain hardware-gated.
- Optional pybind11 build depends on installing pybind11, but was verified with a temporary `/tmp/brainstim_pybind_venv` environment.

### Next Actions
- Hardware preparation only: collect physical wiring, safe protocol A/B values, live acquisition route, and bench-test plan.

## Session 2026-05-12 10:54 +0800

### Verified Facts
- Added `demo/brainstim_full_demo.html`, a standalone browser demo for the full no-hardware software scope.
- The full demo shows the 32-channel 4x8 grid, Core/Sub-core labels, active stimulation targets, safety-stop state, signal-processing chain, closed-loop scenario, Python/pybind11 API calls, RHX TCP dry-run commands, acceptance checks, and remaining hardware gates.
- Added `tests/full_demo_smoke.js` to verify the new demo hooks, 32-electrode mapping, module counts, six-step closed-loop scenario, safety-stop classification, RHX command preview, acceptance checks, and hardware-gate count.
- Registered `full_demo_smoke` in CTest. After reconfiguring CMake, `ctest --test-dir build --output-on-failure` passed 5/5 tests.
- `python3 python/run_software_acceptance.py --config config/software_demo_config.json --report build/software_acceptance_report.json` still reports `software_acceptance=PASS` and `hardware_output=disabled`.

### Current Hypotheses
- The new full demo is better for showing project completion scope, while `demo/brainstim_visual_demo.html` remains better for a focused stimulation-timeline presentation.

### Open Questions
- Final browser visual fit still needs manual inspection because no browser screenshot tool is available in this environment.
- Hardware validation questions remain unchanged: physical wiring, protocol A/B safety values, live acquisition, and real stimulation control.

### Next Actions
- Open `demo/brainstim_full_demo.html` locally and check whether the layout is clear enough for the target presentation screen.

## Session 2026-05-12 11:05 +0800

### Verified Facts
- `demo/brainstim_full_demo.html` now includes `播放仿真`, a timeline slider, and a four-stage phase rail for acquisition, processing, judgment, and output.
- `demo/brainstim_full_demo.js` advances through the six closed-loop scenario steps automatically every 1.1 seconds while updating the 4x8 grid, selected step detail, PSD bars, phase rail, and timeline slider.
- Manual slider input stops playback and jumps to the selected scenario step.
- `tests/full_demo_smoke.js` verifies the new playback controls, phase rail hooks, and phase-index logic.
- Verification passed: full demo JS syntax check, full demo smoke test, original visual demo smoke test, Python facade test, CMake build, CTest 5/5, and software acceptance report PASS with hardware output disabled.

### Current Hypotheses
- The full demo is now suitable for a software-simulation presentation of current no-hardware capabilities.
- The original `demo/brainstim_visual_demo.html` remains useful if the presentation needs a more detailed threshold-curve playback view.

### Open Questions
- Manual browser inspection is still needed to confirm layout fit on the actual presentation display.

### Next Actions
- Open `demo/brainstim_full_demo.html` and use `播放仿真` for the full-scope software simulation demo.
