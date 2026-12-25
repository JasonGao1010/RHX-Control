# Offline verification

[Overview](README.md) · [Signal processing](theory.md) · [CI workflow](.github/workflows/ci.yml)

The Python suite passed all **59 tests**. The waveform fixtures cover 1, 4, 32 and 128 channels. The 128-channel case checks the decoder on a complete block.

| Test group | Checks | Example |
| --- | ---: | --- |
| [Waveform decoding](tests/test_rhx_data_stream.py) | 11 | Preserve partial blocks and recover alignment |
| [Channel mapping](tests/test_channel_map.py) | 10 | Select and identify all 128 channels |
| [Ring buffer](tests/test_ring_buffer.py) | 7 | Read across wraparound in time order |
| [Signal processing and state](tests/test_signal_control.py) | 17 | Compare in-band and out-of-band tones, check baseline ratios and transitions |
| [Configuration](tests/test_config_loader.py) | 5 | Detect missing fields and invalid channel settings |
| [Command construction](tests/test_stimulation.py) | 9 | Check generated commands for one or more channels |

## Default simulation

The [simulator](main.py) generated 128 channels and completed all 120 monitoring blocks. It logged the first three selected channels, Ch10, Ch11 and Ch18. The run produced 360 measurements in `logs/psd/psd.csv`, each with current power, baseline and ratio. The signal includes random noise, so the values vary across runs.

## Reproduce

After [installing the package](README.md#run-the-simulation), run the checks separately or use [CTest](README.md#verify-the-software).

```bash
python -m pytest -q
node tests/full_demo_smoke.js
mkdir -p build
python python/run_software_acceptance.py --config config/software_demo_config.json --report build/software_acceptance_report.json
```

All three CTest entries passed. The [offline check](python/run_software_acceptance.py) generated a report with `software_acceptance_passed` set to `true` and `hardware_output` set to `false`. The report covers software behavior with [simulated inputs](config/software_demo_config.json).
