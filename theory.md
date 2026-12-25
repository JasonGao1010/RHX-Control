# From a waveform block to a power ratio

[Overview](README.md) · [Tests](results.md) · [Python package](src/rhx_closed_loop)

## Keep channel identity across TCP reads

A TCP read can end in the middle of a block or contain several blocks. The [parser](src/rhx_closed_loop/rhx_data_stream.py) buffers incomplete input and locates the next block marker. Each block contains 128 timestamped frames. The number of channels in a frame is a separate setting.

The [ring buffer](src/rhx_closed_loop/ring_buffer.py) stores samples by row and channels by column. The analysis window can span multiple blocks. When the buffer wraps, the recent window stays in chronological order.

## Estimate power within a band

The [preprocessor](src/rhx_closed_loop/preprocessing.py) filters and downsamples the window. For each channel, the [analyzer](src/rhx_closed_loop/psd_analyzer.py) estimates the power spectral density with Welch’s method. It selects the frequency bins inside the requested band and integrates their density using the trapezoidal rule.

For example, the [frequency test](tests/test_signal_control.py) supplies two equal-amplitude sinusoids. One oscillates at 30 Hz, the other at 100 Hz. Their total power is similar, but only the first lies inside the 20–40 Hz analysis band.

## Compare each channel to itself

The [baseline manager](src/rhx_closed_loop/baseline_manager.py) stores one power estimate per channel for every baseline window. It takes the median or mean across windows, then divides the current power by the corresponding channel baseline. A ratio of 2 means the measured band power has doubled relative to that channel’s reference.

The implementation substitutes a denominator of 1 for a zero or missing baseline. In that case the returned number is the original power, so it has no fold-change interpretation.
