<!-- LEGACY FILE — last updated 2026-05-12. Project migrated to Python rhx_closed_loop (2026-05-26). Current state lives in task_plan.md, worklog.md, artifact_index.md. -->

# Workspace Manifest

| Timestamp | Phase | File | Change | Description |
|-----------|-------|------|--------|-------------|
| 2026-05-07 21:17 +0800 | /02 | README.md | created | Initial project overview and safety boundary |
| 2026-05-07 21:17 +0800 | /02 | task_plan.md | created | Current goal, blockers, constraints, and next step |
| 2026-05-07 21:17 +0800 | /02 | docs/intan_rhx_api_notes.md | created | Intan RHX source-derived stimulation API notes |
| 2026-05-07 21:17 +0800 | /02 | docs/system_architecture.md | created | Draft system architecture, data model, roadmap, and test plan |
| 2026-05-07 21:17 +0800 | /02 | findings.md | created | Durable API facts and open questions |
| 2026-05-07 21:17 +0800 | /02 | progress.md | created | Detailed session log for initial project recovery and planning |
| 2026-05-07 21:17 +0800 | /02 | MANIFEST.md | created | Workspace artifact manifest |
| 2026-05-07 21:32 +0800 | /03 | CMakeLists.txt | created | CMake project scaffold for brainstim core, demo, and tests |
| 2026-05-07 21:32 +0800 | /03 | include/brainstim/ | created | Public C++ headers for grid, protocol, validator, compiler, mock backend, and threshold controller |
| 2026-05-07 21:32 +0800 | /03 | src/ | created | C++ implementation for core scaffold and demo executable |
| 2026-05-07 21:32 +0800 | /03 | tests/test_core.cpp | created | Offline unit tests for mapping, validation, compilation, and threshold controller |
| 2026-05-07 21:32 +0800 | /03 | docs/first_version_plan.md | created | First-version plan from user clarifications and Remote TCP analysis |
| 2026-05-07 21:32 +0800 | /03 | docs/system_architecture.md | updated | Added threshold-gated control and backend route options |
| 2026-05-07 21:32 +0800 | /03 | docs/intan_rhx_api_notes.md | updated | Added RHX Remote TCP source findings |
| 2026-05-07 21:32 +0800 | /03 | task_plan.md | updated | Moved project to /03 implementation scaffold status |
| 2026-05-07 21:32 +0800 | /03 | README.md | updated | Added build commands and first-version control baseline |
| 2026-05-07 21:32 +0800 | /03 | .gitignore | created | Ignored build outputs and object files |
| 2026-05-07 21:32 +0800 | /03 | build_brainstim_core_tests | generated | Direct g++ test binary used because cmake is unavailable |
| 2026-05-07 21:32 +0800 | /03 | build_brainstim_demo | generated | Direct g++ demo binary used for threshold simulation output |
| 2026-05-07 21:42 +0800 | /03 | include/brainstim/rhx_tcp_commands.h | created | Public RHX Remote TCP command builder interface and mapping config |
| 2026-05-07 21:42 +0800 | /03 | src/rhx_tcp_commands.cpp | created | Offline RHX TCP set/execute command generation implementation |
| 2026-05-07 21:42 +0800 | /03 | include/brainstim/threshold_controller.h | updated | Added source-electrode routing table for threshold samples |
| 2026-05-07 21:42 +0800 | /03 | src/threshold_controller.cpp | updated | Routed threshold decisions by source electrode and target stimulation electrode |
| 2026-05-07 21:42 +0800 | /03 | tests/test_core.cpp | updated | Added source-electrode threshold and RHX TCP command builder tests |
| 2026-05-07 21:42 +0800 | /03 | CMakeLists.txt | updated | Added RHX TCP command source to core library |
| 2026-05-07 21:42 +0800 | /03 | README.md | updated | Added fallback build command and RHX TCP command artifact |
| 2026-05-07 21:42 +0800 | /03 | docs/first_version_plan.md | updated | Documented current Remote TCP scaffold and manual trigger limitation |
| 2026-05-07 21:42 +0800 | /03 | docs/system_architecture.md | updated | Documented offline Remote TCP command builder in architecture and roadmap |
| 2026-05-07 21:42 +0800 | /03 | docs/intan_rhx_api_notes.md | updated | Added RHX TCP parser syntax and channel naming facts |
| 2026-05-07 21:42 +0800 | /03 | task_plan.md | updated | Refreshed dashboard with current /03 status and next step |
| 2026-05-07 21:42 +0800 | /03 | progress.md | updated | Added detailed session log for RHX TCP command generation work |
| 2026-05-07 21:42 +0800 | /03 | findings.md | updated | Added durable facts on threshold routing, RHX TCP commands, and blockers |
| 2026-05-07 22:19 +0800 | /03 | src/brainstim_demo.cpp | updated | Expanded demo into multi-electrode threshold timeline simulation with grid state and RHX TCP preview |
| 2026-05-07 22:19 +0800 | /03 | README.md | updated | Documented functional simulation demo behavior |
| 2026-05-07 22:19 +0800 | /03 | task_plan.md | updated | Marked threshold simulation as multi-electrode demo ready |
| 2026-05-07 22:19 +0800 | /03 | progress.md | updated | Added session log for simulation-demo expansion |
| 2026-05-07 22:19 +0800 | /03 | findings.md | updated | Added verified facts for current simulation capability |
| 2026-05-07 22:19 +0800 | /03 | build/brainstim_demo | generated | CMake-built offline functional simulation executable |
| 2026-05-07 22:22 +0800 | /04 | progress.md | updated | Added status-synthesis session log after build, test, and demo verification |
| 2026-05-07 22:22 +0800 | /04 | findings.md | updated | Added verified current progress facts and next engineering step |
| 2026-05-07 22:30 +0800 | /03 | demo/brainstim_visual_demo.html | created | Static browser entrypoint for the visual simulation demo |
| 2026-05-07 22:30 +0800 | /03 | demo/brainstim_visual_demo.css | created | Responsive visual styling for the simulation dashboard |
| 2026-05-07 22:30 +0800 | /03 | demo/brainstim_visual_demo.js | created | Browser simulation data, playback, grid rendering, trace drawing, and event rendering |
| 2026-05-07 22:30 +0800 | /03 | tests/visual_demo_smoke.js | created | Node smoke test for visual demo hooks, mapping, states, and event sequence |
| 2026-05-07 22:30 +0800 | /03 | CMakeLists.txt | updated | Registered visual demo smoke test with CTest when Node is available |
| 2026-05-07 22:30 +0800 | /03 | README.md | updated | Documented how to open and use the visual simulation demo |
| 2026-05-07 22:30 +0800 | /03 | task_plan.md | updated | Marked the stage goal as a visual simulation demo artifact |
| 2026-05-07 22:30 +0800 | /03 | docs/system_architecture.md | updated | Added the browser-based static visual demo to the UI architecture path |
| 2026-05-07 22:30 +0800 | /03 | progress.md | updated | Added detailed session log for visual demo implementation |
| 2026-05-07 22:30 +0800 | /03 | findings.md | updated | Added verified facts for the visual simulation demo and verification commands |
| 2026-05-07 23:01 +0800 | /03 | demo/brainstim_visual_demo.html | updated | Expanded dashboard structure with summary metrics, protocol matrix, phase rail, and longer scenario controls |
| 2026-05-07 23:01 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Improved visual hierarchy, responsive layout, transition states, protocol table, and trace/event panels |
| 2026-05-07 23:01 +0800 | /03 | demo/brainstim_visual_demo.js | updated | Expanded scenario to 24 seconds, 4 sources, 8 targets, richer event simulation, metrics, and 200 RHX TCP commands |
| 2026-05-07 23:01 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added smoke checks for expanded timeline, metrics, command count, and trigger event ordering |
| 2026-05-07 23:01 +0800 | /03 | README.md | updated | Documented the polished visual demo scope and longer scenario |
| 2026-05-07 23:01 +0800 | /03 | task_plan.md | updated | Marked the visual demo as polished and current initial delivery artifact |
| 2026-05-07 23:01 +0800 | /03 | progress.md | updated | Added session log for visual demo polish work |
| 2026-05-07 23:01 +0800 | /03 | findings.md | updated | Added verified facts for the polished visual demo and checks |
| 2026-05-11 13:18 +0800 | /04 | progress.md | updated | Added `$00` workspace status synthesis session after build, test, demo, and repository metadata checks |
| 2026-05-11 13:38 +0800 | /03 | demo/brainstim_visual_demo.html | updated | Added expanded metric cards, closed-loop cycle panel, channel map, safety monitor, and RHX command filter controls |
| 2026-05-11 13:38 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Added responsive styling for new loop, decision, safety, channel-map, and command-filter sections |
| 2026-05-11 13:38 +0800 | /03 | demo/brainstim_visual_demo.js | updated | Added event statistics, active-time calculation, source routing summary, channel rows, safety report, command bundles, and target-filtered command rendering |
| 2026-05-11 13:38 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added smoke checks for new visual demo hooks, event counts, active time, command filtering, source routes, channel map, and safety report |
| 2026-05-11 13:38 +0800 | /03 | README.md | updated | Documented the expanded visual demo capabilities |
| 2026-05-11 13:38 +0800 | /03 | task_plan.md | updated | Refreshed current demo status and next step after visual demo enhancement |
| 2026-05-11 13:38 +0800 | /03 | findings.md | updated | Added verified facts and remaining verification gap for the expanded visual demo |
| 2026-05-11 13:38 +0800 | /03 | progress.md | updated | Added detailed session log for the expanded visual demo implementation |
| 2026-05-11 13:50 +0800 | /03 | demo/brainstim_visual_demo.html | updated | Localized visible browser demo labels, panel headings, buttons, legends, table headers, ARIA labels, and initial status text to Chinese while preserving technical identifiers |
| 2026-05-11 13:50 +0800 | /03 | demo/brainstim_visual_demo.js | updated | Localized dynamic browser demo status text, loop labels, safety report, backend stats, frame counters, detail rows, event counts, and empty-state messages while preserving RHX commands and protocol tokens |
| 2026-05-11 13:50 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added Chinese UI assertions and updated localized safety/loop expectations while preserving protocol and command checks |
| 2026-05-11 13:50 +0800 | /03 | findings.md | updated | Added verified facts for browser demo localization and preserved technical tokens |
| 2026-05-11 13:50 +0800 | /03 | progress.md | updated | Added detailed session log for browser demo localization |
| 2026-05-11 13:56 +0800 | /03 | demo/brainstim_visual_demo.html | updated | Reorganized the primary demo controls into a top `主观察区` cockpit containing the electrode grid, playback controls, selected-electrode details, sample readout, loop cycle, and decisions |
| 2026-05-11 13:56 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Enlarged fonts, electrode cells, playback controls, tables, logs, and command text; removed viewport-scaled font sizing; added cockpit layout styling |
| 2026-05-11 13:56 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added smoke checks for the new cockpit layout markers |
| 2026-05-11 13:56 +0800 | /03 | findings.md | updated | Added verified facts for layout and readability optimization |
| 2026-05-11 13:56 +0800 | /03 | progress.md | updated | Added detailed session log for visual demo layout/readability optimization |
| 2026-05-11 14:03 +0800 | /03 | demo/brainstim_visual_demo.html | updated | Refactored the visual demo from stacked panels into a one-screen layout with array, trace, side control/event panel, and tabbed detail panel |
| 2026-05-11 14:03 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Rewrote desktop layout CSS for one-screen 100vh display, compact grid areas, internal panel scrolling, and responsive vertical fallback |
| 2026-05-11 14:03 +0800 | /03 | demo/brainstim_visual_demo.js | updated | Added detail-tab switching for protocol, channel map, safety, and RHX command views |
| 2026-05-11 14:03 +0800 | /03 | tests/visual_demo_smoke.js | updated | Updated smoke checks for one-screen panel markers and detail tab controls |
| 2026-05-11 14:03 +0800 | /03 | findings.md | updated | Added verified facts for one-screen dashboard refactor |
| 2026-05-11 14:03 +0800 | /03 | progress.md | updated | Added detailed session log for one-screen visual demo refactor |
| 2026-05-11 14:07 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Gave the center threshold trace panel more desktop width and added a wide-screen breakpoint to reduce canvas text squeezing |
| 2026-05-11 14:07 +0800 | /03 | demo/brainstim_visual_demo.js | updated | Redraws the threshold trace canvas at its actual rendered size and device pixel ratio instead of letting CSS compress a fixed drawing buffer |
| 2026-05-11 14:07 +0800 | /03 | findings.md | updated | Added verified facts for the threshold trace readability fix |
| 2026-05-11 14:07 +0800 | /03 | progress.md | updated | Added detailed session log for the threshold trace panel width/canvas scaling fix |
| 2026-05-11 14:17 +0800 | /03 | demo/brainstim_visual_demo.html | updated | Added a topbar `演示模式` toggle button while keeping the existing simulation status indicator |
| 2026-05-11 14:17 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Added presentation-mode layout that hides secondary panels and expands the electrode array, threshold trace, controls, and decision area |
| 2026-05-11 14:17 +0800 | /03 | demo/brainstim_visual_demo.js | updated | Added presentation-mode toggle behavior, accessible pressed state, label switching, and trace redraw after mode changes |
| 2026-05-11 14:17 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added smoke assertions for the presentation-mode toggle |
| 2026-05-11 14:17 +0800 | /03 | findings.md | updated | Added verified facts for the presentation-mode implementation |
| 2026-05-11 14:17 +0800 | /03 | progress.md | updated | Added detailed session log for the presentation-mode implementation |
| 2026-05-11 14:23 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Changed desktop and presentation layouts to a two-column grid with array/trace/detail stacked on the left and the right side panel unchanged |
| 2026-05-11 14:23 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added CSS grid-area assertions for the new left-stacked complete and presentation layouts |
| 2026-05-11 14:23 +0800 | /03 | findings.md | updated | Added verified facts for the two-column left-stacked visual demo layout |
| 2026-05-11 14:23 +0800 | /03 | progress.md | updated | Added detailed session log for the two-column visual demo layout adjustment |
| 2026-05-11 14:25 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Flattened the 4x8 electrode array by reducing row share, cell height, and spacing while giving more room to the lower trace/detail panels |
| 2026-05-11 14:25 +0800 | /03 | findings.md | updated | Added verified facts for the electrode-array height reduction |
| 2026-05-11 14:25 +0800 | /03 | progress.md | updated | Added detailed session log for the electrode-array flattening pass |
| 2026-05-11 14:33 +0800 | /03 | demo/brainstim_visual_demo.html | updated | Added key-moment jump container and live current-frame explanation card to the right-side control area |
| 2026-05-11 14:33 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Added compact styles for key-moment buttons and the current-frame explanation card |
| 2026-05-11 14:33 +0800 | /03 | demo/brainstim_visual_demo.js | updated | Added key-moment definitions, jump handling, active button state, and plain-language frame explanation generation |
| 2026-05-11 14:33 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added smoke assertions for key-moment buttons and frame explanation output |
| 2026-05-11 14:33 +0800 | /03 | findings.md | updated | Added verified facts for guided demo key moments and current-frame explanation |
| 2026-05-11 14:33 +0800 | /03 | progress.md | updated | Added detailed session log for the guided demo feature implementation |
| 2026-05-11 14:35 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Adjusted complete and presentation workspace columns to an approximate 2:1 left/right ratio so the right panel is wider |
| 2026-05-11 14:35 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added a smoke assertion for the main 2:1 workspace column setting |
| 2026-05-11 14:35 +0800 | /03 | findings.md | updated | Added verified facts for the visual demo 2:1 column ratio adjustment |
| 2026-05-11 14:35 +0800 | /03 | progress.md | updated | Added detailed session log for the column-ratio layout tuning pass |
| 2026-05-11 14:44 +0800 | /03 | demo/brainstim_visual_demo.css | updated | Fixed electrode-array text overlap by separating array-panel rows, making electrode cells shrink within the grid, and limiting compact detail rows |
| 2026-05-11 14:44 +0800 | /03 | tests/visual_demo_smoke.js | updated | Added smoke assertions for the array-panel internal row layout and compact-detail hiding rule |
| 2026-05-11 14:44 +0800 | /03 | findings.md | updated | Added verified facts for the electrode-array overlap bug and fix |
| 2026-05-11 14:44 +0800 | /03 | progress.md | updated | Added detailed session log for the electrode-array text-overlap bug fix |
| 2026-05-11 14:50 +0800 | /05 | demo/brainstim_visual_demo_使用说明.md | added | Added client-facing usage and feature documentation for the visual demo, including how to open it, how to interpret each panel, implemented features, limits, acceptance questions, and verification status |
| 2026-05-11 14:50 +0800 | /05 | findings.md | updated | Added verified facts for the client-facing visual demo documentation |
| 2026-05-11 14:50 +0800 | /05 | progress.md | updated | Added detailed session log for the visual demo usage/feature documentation pass |
| 2026-05-11 14:54 +0800 | /05 | demo/brainstim_visual_demo_使用说明.tex | added | Added XeLaTeX source for the client-facing BrainStim visual demo usage and feature instructions |
| 2026-05-11 14:54 +0800 | /05 | demo/brainstim_visual_demo_使用说明.pdf | added | Compiled a 6-page PDF version of the client-facing BrainStim visual demo instructions with XeLaTeX |
| 2026-05-11 14:54 +0800 | /05 | demo/brainstim_visual_demo_使用说明.md | deleted | Removed the Markdown version per user request to deliver XeLaTeX/PDF instead of Markdown |
| 2026-05-11 14:54 +0800 | /05 | findings.md | updated | Added verified facts for XeLaTeX/PDF documentation conversion |
| 2026-05-11 14:54 +0800 | /05 | progress.md | updated | Added detailed session log for XeLaTeX/PDF documentation conversion |
| 2026-05-11 15:00 +0800 | /05 | demo/brainstim_visual_demo_使用说明.tex | updated | Restructured the client-facing XeLaTeX instruction document into a compact formal 7-section format and removed informal/internal wording |
| 2026-05-11 15:00 +0800 | /05 | demo/brainstim_visual_demo_使用说明.pdf | updated | Regenerated the compact instruction PDF, reducing it from 6 pages to 3 pages |
| 2026-05-11 15:00 +0800 | /05 | findings.md | updated | Added verified facts for the compact documentation restructure |
| 2026-05-11 15:00 +0800 | /05 | progress.md | updated | Added detailed session log for the compact documentation restructure |
| 2026-05-11 15:03 +0800 | /05 | demo/brainstim_visual_demo_使用说明.tex | updated | Removed the requested sections: document purpose, version boundary, acceptance checks, and verification record; retained a compact safety note in feature scope |
| 2026-05-11 15:03 +0800 | /05 | demo/brainstim_visual_demo_使用说明.pdf | updated | Regenerated the instruction PDF after section removal; output is now 2 pages |
| 2026-05-11 15:03 +0800 | /05 | findings.md | updated | Added verified facts for the instruction document section deletion |
| 2026-05-11 15:03 +0800 | /05 | progress.md | updated | Added detailed session log for the instruction document section deletion |
| 2026-05-11 15:05 +0800 | /05 | demo/brainstim_visual_demo_使用说明.tex | updated | Renamed the first section to avoid `交付文件` wording and widened the filename column in the first table |
| 2026-05-11 15:05 +0800 | /05 | demo/brainstim_visual_demo_使用说明.pdf | updated | Regenerated the 2-page instruction PDF after first-section title and table-width changes |
| 2026-05-11 15:05 +0800 | /05 | findings.md | updated | Added verified facts for the first-section/table-width documentation polish |
| 2026-05-11 15:05 +0800 | /05 | progress.md | updated | Added detailed session log for the first-section/table-width documentation polish |
| 2026-05-11 15:06 +0800 | /05 | demo/brainstim_visual_demo_使用说明.tex | updated | Widened the `功能范围` table content column by changing the column split to 0.16/0.76 |
| 2026-05-11 15:06 +0800 | /05 | demo/brainstim_visual_demo_使用说明.pdf | updated | Regenerated the 2-page instruction PDF after widening the `功能范围` content column |
| 2026-05-11 15:06 +0800 | /05 | findings.md | updated | Added verified facts for the `功能范围` table-width adjustment |
| 2026-05-11 15:06 +0800 | /05 | progress.md | updated | Added detailed session log for the `功能范围` table-width adjustment |
| 2026-05-11 15:08 +0800 | /05 | demo/brainstim_visual_demo_使用说明.tex | updated | Inserted a page break before section 3 `界面说明` |
| 2026-05-11 15:08 +0800 | /05 | demo/brainstim_visual_demo_使用说明.pdf | updated | Regenerated the instruction PDF after forcing section 3 onto a new page |
| 2026-05-11 15:08 +0800 | /05 | findings.md | updated | Added verified facts for the section 3 pagination change |
| 2026-05-11 15:08 +0800 | /05 | progress.md | updated | Added detailed session log for the section 3 pagination change |
| 2026-05-11 15:13 +0800 | /05 | demo/brainstim_visual_demo_使用说明.tex | updated | Changed the visible/PDF metadata title to `Demo说明书` and removed title-page author/date output |
| 2026-05-11 15:13 +0800 | /05 | demo/brainstim_visual_demo_使用说明.pdf | updated | Regenerated the instruction PDF after title block changes |
| 2026-05-11 15:13 +0800 | /05 | findings.md | updated | Added verified facts for the instruction document title update |
| 2026-05-11 15:13 +0800 | /05 | progress.md | updated | Added detailed session log for the instruction document title update |
| 2026-05-11 15:15 +0800 | /05 | demo/README.pdf | added | Renamed the final 2-page demo instruction PDF to README.pdf for the shareable demo folder |
| 2026-05-11 15:15 +0800 | /05 | demo/brainstim_visual_demo_使用说明.pdf | deleted | Replaced by demo/README.pdf per user request |
| 2026-05-11 15:15 +0800 | /05 | demo/brainstim_visual_demo_使用说明.tex | deleted | Removed XeLaTeX source so the demo folder contains only the PDF and runnable demo files |
| 2026-05-11 15:15 +0800 | /05 | findings.md | updated | Added verified facts for demo folder cleanup and PDF rename |
| 2026-05-11 15:15 +0800 | /05 | progress.md | updated | Added detailed session log for demo folder cleanup and PDF rename |
| 2026-05-11 16:52 +0800 | /03 | include/brainstim/signal_processing.h | created | Added public interface for dependency-free band-power calculation over configurable frequency ranges |
| 2026-05-11 16:52 +0800 | /03 | src/signal_processing.cpp | created | Implemented offline DFT band-power calculation for PSD-path unit tests |
| 2026-05-11 16:52 +0800 | /03 | include/brainstim/spatial_hotspot.h | created | Added Core/Sub-core hotspot analyzer public types and interface |
| 2026-05-11 16:52 +0800 | /03 | src/spatial_hotspot.cpp | created | Implemented 2x2 Core detection, surrounding Sub-core selection, quiet checks, and Core stop-threshold checks |
| 2026-05-11 16:52 +0800 | /03 | include/brainstim/closed_loop_controller.h | created | Added requirement V1 closed-loop state-machine public interface and decisions |
| 2026-05-11 16:52 +0800 | /03 | src/closed_loop_controller.cpp | created | Implemented Monitoring, StimOn, and StimOff state transitions for 10 min quiet gate, 15 min ON / 10 min OFF cycle, and Core-threshold stop |
| 2026-05-11 16:52 +0800 | /03 | CMakeLists.txt | updated | Added signal processing, spatial hotspot, and closed-loop controller sources to brainstim_core |
| 2026-05-11 16:52 +0800 | /03 | tests/test_core.cpp | updated | Added tests for band-power DFT, Core/Sub-core detection, missing-sample quiet rejection, closed-loop timing, and safety stop |
| 2026-05-11 16:52 +0800 | /03 | README.md | updated | Documented the new requirement V1 offline core logic and refreshed the direct g++ fallback build command |
| 2026-05-11 16:52 +0800 | /03 | docs/first_version_plan.md | updated | Added current requirement V1 scaffold status and pending live preprocessing/hardware gaps |
| 2026-05-11 16:52 +0800 | /03 | docs/system_architecture.md | updated | Added signal processing, spatial hotspot analysis, and closed-loop controller architecture sections |
| 2026-05-11 16:52 +0800 | /03 | task_plan.md | updated | Refreshed current goal, active tasks, blockers, artifacts, and next step around requirement V1 PSD/Core/Sub-core logic |
| 2026-05-11 16:52 +0800 | /03 | findings.md | updated | Added verified facts for requirement V1 extraction and offline core implementation |
| 2026-05-12 00:10 +0800 | /03 | include/brainstim/stream_processor.h | created | Added public interface for requirement V1 simulated 32-channel preprocessing, baseline calibration, and PSD window output |
| 2026-05-12 00:10 +0800 | /03 | src/stream_processor.cpp | created | Implemented integer-ratio downsampling, lightweight band-pass/notch filtering, sliding-window 20-40 Hz band power, and baseline calibration |
| 2026-05-12 00:10 +0800 | /03 | CMakeLists.txt | updated | Added `src/stream_processor.cpp` to the `brainstim_core` library |
| 2026-05-12 00:10 +0800 | /03 | tests/test_core.cpp | updated | Added synthetic 32-channel preprocessing test that feeds PSD output into Core/Sub-core detection |
| 2026-05-12 00:10 +0800 | /03 | src/brainstim_demo.cpp | updated | Added requirement V1 demo output from simulated raw LFP through preprocessing, hotspot detection, and closed-loop decisions |
| 2026-05-12 00:10 +0800 | /03 | README.md | updated | Documented the stream processor, V1 demo output, remaining live-use gaps, and refreshed the fallback `g++` command |
| 2026-05-12 00:10 +0800 | /03 | docs/first_version_plan.md | updated | Refreshed V1 scaffold status to include offline preprocessing and baseline calibration |
| 2026-05-12 00:10 +0800 | /03 | docs/system_architecture.md | updated | Updated signal-processing architecture and roadmap status for the offline simulated-input preprocessing path |
| 2026-05-12 00:10 +0800 | /03 | task_plan.md | updated | Refreshed current plan, blockers, artifacts, and next step after adding the V1 stream processor and demo bridge |
| 2026-05-12 00:10 +0800 | /03 | findings.md | updated | Added verified facts and remaining open questions for the V1 preprocessing implementation |
| 2026-05-12 00:10 +0800 | /03 | progress.md | updated | Added detailed session log for the requirement V1 preprocessing and demo bridge pass |
| 2026-05-12 00:10 +0800 | /03 | MANIFEST.md | updated | Added artifact rows for the requirement V1 preprocessing and demo bridge pass |
| 2026-05-12 00:19 +0800 | /03 | python/brainstim_api.py | created | Added no-hardware Python controller facade matching the reference closed-loop flow shape |
| 2026-05-12 00:19 +0800 | /03 | python/run_closed_loop_demo.py | created | Added runnable Python demo for hotspot detection, quiet gate, stimulation cycling, and safety stop |
| 2026-05-12 00:19 +0800 | /03 | tests/test_python_facade.py | created | Added Python facade regression test and registered it in CTest |
| 2026-05-12 00:19 +0800 | /03 | bindings/intan_api_pybind.cpp | created | Added optional pybind11 binding source for dry-run `intan_api.IntanController` |
| 2026-05-12 00:19 +0800 | /03 | CMakeLists.txt | updated | Added optional `BRAINSTIM_BUILD_PYTHON_BINDINGS` path and Python facade CTest registration |
| 2026-05-12 00:19 +0800 | /03 | README.md | updated | Documented Python facade commands, optional pybind11 build flag, and new working artifacts |
| 2026-05-12 00:19 +0800 | /03 | docs/first_version_plan.md | updated | Added Python facade and optional pybind11 binding to the software deliverable plan |
| 2026-05-12 00:19 +0800 | /03 | docs/system_architecture.md | updated | Added Python/pybind11 facade architecture section and roadmap status |
| 2026-05-12 00:19 +0800 | /03 | docs/software_only_acceptance.md | created | Added no-hardware requirement coverage and verification checklist |
| 2026-05-12 00:19 +0800 | /03 | task_plan.md | updated | Updated dashboard after adding Python facade, optional binding source, and software-only acceptance checklist |
| 2026-05-12 00:19 +0800 | /03 | findings.md | updated | Added verified facts and next software-only step for the Python facade pass |
| 2026-05-12 00:19 +0800 | /03 | progress.md | updated | Added detailed session log for the no-hardware Python/pybind11 facade pass |
| 2026-05-12 00:19 +0800 | /03 | MANIFEST.md | updated | Added artifact rows for the no-hardware Python/pybind11 facade pass |
| 2026-05-12 01:35 +0800 | /03 | python/brainstim_api.py | updated | Added JSON-backed demo config loading, validation, controller construction, protocol extraction, and scenario parsing |
| 2026-05-12 01:35 +0800 | /03 | python/run_closed_loop_demo.py | updated | Added `--config` CLI option and switched the demo to file-driven timing, protocol, and scenario inputs |
| 2026-05-12 01:35 +0800 | /03 | config/software_demo_config.json | created | Added software-only protocol A/B placeholder, timing, threshold, and scenario configuration |
| 2026-05-12 01:35 +0800 | /03 | tests/test_python_facade.py | updated | Added config loader, protocol placeholder, custom ratio, and configured scenario assertions |
| 2026-05-12 01:35 +0800 | /03 | .gitignore | updated | Ignored Python `__pycache__/` and `*.pyc` generated files |
| 2026-05-12 01:35 +0800 | /03 | README.md | updated | Documented running the Python closed-loop demo with the config file and listed the config artifact |
| 2026-05-12 01:35 +0800 | /03 | docs/software_only_acceptance.md | updated | Added file-based dry-run config coverage and verification command |
| 2026-05-12 01:35 +0800 | /03 | docs/first_version_plan.md | updated | Added file-based dry-run configuration to the first-version deliverables |
| 2026-05-12 01:35 +0800 | /03 | docs/system_architecture.md | updated | Documented config-driven Python facade status in the architecture |
| 2026-05-12 01:35 +0800 | /03 | task_plan.md | updated | Updated dashboard after adding software-only config loading and scenario selection |
| 2026-05-12 01:35 +0800 | /03 | findings.md | updated | Added verified facts for the config-driven software-only workflow |
| 2026-05-12 01:35 +0800 | /03 | progress.md | updated | Added detailed session log for the software-only config loading pass |
| 2026-05-12 01:35 +0800 | /03 | MANIFEST.md | updated | Added artifact rows for the software-only config loading pass |
| 2026-05-12 01:46 +0800 | /03 | python/brainstim_acceptance.py | added | Added software-only acceptance report generator for config validation, 32-channel scenario decisions, coverage flags, and event logs |
| 2026-05-12 01:46 +0800 | /03 | python/run_software_acceptance.py | added | Added CLI for exporting a dry-run JSON acceptance report |
| 2026-05-12 01:46 +0800 | /03 | python/brainstim_api.py | updated | Tightened scenario config validation for allowed patterns, custom ratios, and known electrode ids |
| 2026-05-12 01:46 +0800 | /03 | tests/test_python_facade.py | updated | Added acceptance report regression checks and JSON write verification |
| 2026-05-12 01:46 +0800 | /03 | CMakeLists.txt | updated | Registered the software acceptance report CLI as a CTest test |
| 2026-05-12 01:46 +0800 | /03 | README.md | updated | Documented the software acceptance report command and artifacts |
| 2026-05-12 01:46 +0800 | /03 | docs/software_only_acceptance.md | updated | Added acceptance report coverage and verification command |
| 2026-05-12 01:46 +0800 | /03 | docs/first_version_plan.md | updated | Added acceptance report export to current scaffold status and deliverables |
| 2026-05-12 01:46 +0800 | /03 | docs/system_architecture.md | updated | Documented acceptance report CLI status in the Python facade and roadmap sections |
| 2026-05-12 01:46 +0800 | /03 | task_plan.md | updated | Marked the software-only acceptance report export complete and moved next step to completion audit |
| 2026-05-12 01:46 +0800 | /03 | findings.md | updated | Added verified facts for the acceptance report export |
| 2026-05-12 01:46 +0800 | /03 | progress.md | updated | Added detailed session log for the acceptance report export |
| 2026-05-12 01:50 +0800 | /05 | docs/software_completion_audit.md | added | Added requirement-by-requirement audit showing software completion evidence and remaining hardware gates |
| 2026-05-12 01:50 +0800 | /05 | docs/software_only_acceptance.md | updated | Linked the completion audit from the software-only acceptance checklist |
| 2026-05-12 01:50 +0800 | /05 | task_plan.md | updated | Marked software-only completion audit complete and moved next step to hardware preparation |
| 2026-05-12 01:52 +0800 | /03 | CMakeLists.txt | updated | Enabled position-independent code on brainstim_core so the optional pybind11 module can link |
| 2026-05-12 01:52 +0800 | /05 | docs/software_completion_audit.md | updated | Marked the dry-run pybind11 binding build verified and added the optional build commands |
| 2026-05-12 01:52 +0800 | /03 | task_plan.md | updated | Updated pybind11 facade status after optional binding build verification |
| 2026-05-12 01:53 +0800 | /03 | python/brainstim_acceptance.py | updated | Added full per-step 32-channel sample data to the software acceptance report |
| 2026-05-12 01:53 +0800 | /03 | tests/test_python_facade.py | updated | Added assertion that the acceptance report saves 32 samples per scenario step |
| 2026-05-12 01:53 +0800 | /05 | docs/software_completion_audit.md | updated | Clarified that report export saves 32-channel sample data along with decisions and events |
| 2026-05-12 10:54 +0800 | /03 | demo/brainstim_full_demo.html | added | Standalone full-scope software-only browser demo entrypoint |
| 2026-05-12 10:54 +0800 | /03 | demo/brainstim_full_demo.css | added | Full demo layout and status styling for module, pipeline, loop, interface, and acceptance views |
| 2026-05-12 10:54 +0800 | /03 | demo/brainstim_full_demo.js | added | Full demo data, 4x8 grid state rendering, view switching, PSD bars, closed-loop rows, API list, command preview, and acceptance lists |
| 2026-05-12 10:54 +0800 | /03 | tests/full_demo_smoke.js | added | Node smoke test for the full-scope software demo |
| 2026-05-12 10:54 +0800 | /03 | CMakeLists.txt | updated | Registered `full_demo_smoke` as a CTest target when Node is available |
| 2026-05-12 10:54 +0800 | /03 | README.md | updated | Documented the new full-scope software-only demo and what it shows |
| 2026-05-12 10:54 +0800 | /03 | task_plan.md | updated | Added the full-scope demo to active tasks and current artifacts |
| 2026-05-12 10:54 +0800 | /03 | progress.md | updated | Added session log for the full-scope demo implementation |
| 2026-05-12 10:54 +0800 | /03 | findings.md | updated | Added verified facts for the full-scope demo implementation and verification |
| 2026-05-12 10:54 +0800 | /03 | MANIFEST.md | updated | Added artifact rows for the full-scope software demo pass |
| 2026-05-12 11:05 +0800 | /03 | demo/brainstim_full_demo.html | updated | Added playback controls, timeline slider, and phase rail for software-simulation presentation |
| 2026-05-12 11:05 +0800 | /03 | demo/brainstim_full_demo.css | updated | Added styling for simulation controls, phase rail, active output emphasis, and mobile fallback |
| 2026-05-12 11:05 +0800 | /03 | demo/brainstim_full_demo.js | updated | Added automatic playback, manual slider stepping, phase-index rendering, and exported phase helper |
| 2026-05-12 11:05 +0800 | /03 | tests/full_demo_smoke.js | updated | Added assertions for playback controls, phase rail, and phase-index behavior |
| 2026-05-12 11:05 +0800 | /03 | README.md | updated | Documented playback controls and timeline slider for the full demo |
| 2026-05-12 11:05 +0800 | /03 | task_plan.md | updated | Refreshed full-demo active task status with simulation playback details |
| 2026-05-12 11:05 +0800 | /03 | progress.md | updated | Added session log for the full-demo simulation interaction pass |
| 2026-05-12 11:05 +0800 | /03 | findings.md | updated | Added verified facts for the full-demo simulation interaction pass |
| 2026-05-12 11:05 +0800 | /03 | MANIFEST.md | updated | Added artifact rows for the full-demo simulation interaction pass |
| 2026-05-12 12:45 +0800 | /03 | python/brainstim_api.py | updated | Added reference-flowchart `start()`, `calculate()`, software acquisition cache, read count, and expanded status fields |
| 2026-05-12 12:45 +0800 | /03 | python/run_closed_loop_demo.py | updated | Switched the demo loop to `start -> read_data -> calculate -> update` |
| 2026-05-12 12:45 +0800 | /03 | python/brainstim_acceptance.py | updated | Added `start()` and `calculate(data)` to the acceptance path and exported per-step feature summaries |
| 2026-05-12 12:45 +0800 | /03 | bindings/intan_api_pybind.cpp | updated | Added pybind11 `start()`, `calculate()`, `status()`, sample caching, and read-count support |
| 2026-05-12 12:45 +0800 | /03 | tests/test_pybind_facade.py | added | Added optional pybind11 regression test for the dry-run flowchart API |
| 2026-05-12 12:45 +0800 | /03 | tests/test_python_facade.py | updated | Added Python assertions for acquisition start, feature calculation, cache status, and report feature output |
| 2026-05-12 12:45 +0800 | /03 | CMakeLists.txt | updated | Registered `pybind_facade` CTest when `BRAINSTIM_BUILD_PYTHON_BINDINGS=ON` |
| 2026-05-12 12:45 +0800 | /03 | README.md | updated | Documented the completed Python facade API and pybind11 test command |
| 2026-05-12 12:45 +0800 | /03 | docs/software_completion_audit.md | updated | Updated the completion audit for the now-tested start/calculate pybind11 flow |
| 2026-05-12 12:45 +0800 | /03 | docs/software_only_acceptance.md | updated | Updated acceptance coverage for feature calculation and pybind11 integration |
| 2026-05-12 12:45 +0800 | /03 | docs/first_version_plan.md | updated | Updated the first-version plan with the completed flowchart facade API |
| 2026-05-12 12:45 +0800 | /03 | docs/system_architecture.md | updated | Updated Python/pybind11 architecture status with start and calculate steps |
| 2026-05-12 12:45 +0800 | /03 | task_plan.md | updated | Refreshed project dashboard after completing the currently possible flowchart API |
| 2026-05-12 13:10 +0800 | /03 | demo/brainstim_full_demo.js | updated | Aligned full demo API list, quality evidence, and RHX dry-run command preview with the completed start/calculate/status flow |
| 2026-05-12 13:10 +0800 | /03 | tests/full_demo_smoke.js | updated | Added requirement keyword and flowchart keyword assertions plus stricter RHX command preview checks |
| 2026-05-12 13:10 +0800 | /03 | progress.md | updated | Added session log for the full demo and requirement coverage review |
