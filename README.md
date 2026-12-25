# RHX-Control

How do you compare a change in signal power across 128 channels with different noise floors? RHX-Control estimates a baseline for each channel, then tracks how its band power changes over time.

[Signal processing](theory.md) · [Software checks](results.md) · [Waveform parser](src/rhx_closed_loop/rhx_data_stream.py) · [Browser demo](demo/full_demo.html)

**Partial implementation.** The Python package handles Intan RHX TCP streams, signal processing and state transitions. The C++17 library validates protocols and generates commands offline. The examples use simulated signals with hardware output disabled.

## Run the simulation

Use Python 3.10 or later. From the repository root, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
python main.py --simulate
```

The simulator generates a baseline and 120 monitoring blocks. Inspect power and baseline ratios for the three logged channels in `logs/psd/` and state transitions in `logs/events/`. For a browser walkthrough, open [demo/full_demo.html](demo/full_demo.html) locally.

## Follow one block

| Stage | Source | Output |
| --- | --- | --- |
| Decode | [Waveform stream](src/rhx_closed_loop/rhx_data_stream.py) | Timestamped samples in channel order |
| Buffer | [Ring buffer](src/rhx_closed_loop/ring_buffer.py) | The most recent samples across block boundaries |
| Filter | [Preprocessing](src/rhx_closed_loop/preprocessing.py) | Filtered and downsampled windows |
| Estimate | [Welch spectrum](src/rhx_closed_loop/psd_analyzer.py) | Integrated power in the selected band |
| Compare | [Baseline](src/rhx_closed_loop/baseline_manager.py) | Each channel’s power relative to its own baseline |

## Verify the software

The [test record](results.md) covers Python, the static demo and the offline acceptance report. CMake 3.16+, a C++17 compiler and Node.js are needed for the full check.

```bash
cmake -S . -B build -DBUILD_TESTING=ON
cmake --build build
ctest --test-dir build --output-on-failure
```

The [C++ architecture notes](docs/system_architecture.md) describe a 32-channel prototype. The 128-channel stream and signal tests use the Python implementation. See [SECURITY.md](SECURITY.md) for the hardware safety requirements.

## License and citation

[MIT](LICENSE) covers the original code in this release. Intan RHX, third-party libraries and partner materials retain their own terms. See [CITATION.cff](CITATION.cff) to cite the software.
