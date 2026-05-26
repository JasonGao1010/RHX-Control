#!/usr/bin/env python3
"""RHX Closed-Loop Stimulation Controller — Main Entry Point.

Modes:
  --simulate     Use simulated data generator (no Intan hardware required)
  --live         Connect to Intan RHX via TCP (requires RHX running with TCP enabled)

Usage:
  python main.py --simulate
  python main.py --live --config config/default_config.yaml
"""

import sys
import os
import time
import argparse
import threading

# Add src/ to path so package imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from rhx_closed_loop.config_loader import load_config
from rhx_closed_loop.logger_setup import LoggerSetup
from rhx_closed_loop.channel_map import ChannelMap
from rhx_closed_loop.ring_buffer import RingBuffer
from rhx_closed_loop.preprocessing import preprocess
from rhx_closed_loop.psd_analyzer import PSDAnalyzer
from rhx_closed_loop.baseline_manager import BaselineManager
from rhx_closed_loop.threshold_detector import ThresholdDetector
from rhx_closed_loop.state_machine import StateMachine, State
from rhx_closed_loop.simulated_data import SimulatedDataGenerator
from rhx_closed_loop.rhx_tcp_client import RHXTCPClient
from rhx_closed_loop.rhx_data_stream import DataStreamReader
from rhx_closed_loop.stimulation_controller import StimulationController


def build_pipeline(config, log):
    """Construct all signal-processing and control components from config."""

    # Channel selection
    ch_map = ChannelMap()
    ch_map.select_ports(config["device"]["ports"])
    # Select all channels on all ports (128 total)
    for port in config["device"]["ports"]:
        ch_map.select_all_channels(port)
    n_channels = ch_map.total_active
    log.runtime.info(f"Channels active: {n_channels} ({ch_map.get_names()[:5]}...)")

    # Ring buffer (1 second of data at full sample rate before downsampling)
    fs = config["acquisition"]["sample_rate"]
    buffer_capacity = fs  # 1 second
    ring = RingBuffer(n_channels, buffer_capacity)

    # PSD analyzer (operates on downsampled data)
    ds_rate = config["acquisition"]["downsampled_rate"]
    psd = PSDAnalyzer(
        fs=ds_rate,
        freq_range=config["psd"]["freq_range"],
        window_size=config["psd"]["window_size"],
        overlap=config["psd"]["overlap"],
    )

    # Baseline
    baseline = BaselineManager(n_channels, mode=config["baseline"]["mode"])

    # Threshold detector
    thr_cfg = config["thresholds"]
    detector = ThresholdDetector(
        start_ratio=thr_cfg["start_ratio"],
        stop_ratio=thr_cfg["stop_ratio"],
        start_duration=thr_cfg["start_duration"],
        start_rule=thr_cfg["start_rule"],
        stop_rule=thr_cfg["stop_rule"],
    )

    # State machine
    sm = StateMachine()

    # Wiring: state transitions trigger event log
    def on_transition(new_state, old_state):
        log.events.log(f"{old_state.value} -> {new_state.value}")

    sm.set_callback(on_transition)

    return ch_map, ring, psd, baseline, detector, sm


def run_simulate(config, log):
    """Simulated closed-loop control using generated data."""
    log.runtime.info("Starting SIMULATE mode")

    ch_map, ring, psd, baseline, detector, sm = build_pipeline(config, log)
    sim_cfg = config["simulate"]

    sim = SimulatedDataGenerator(
        n_channels=sim_cfg.get("n_channels", 128),
        sample_rate=sim_cfg.get("sample_rate", 30000),
        noise_amplitude=sim_cfg.get("noise_amplitude", 10.0),
        psd_modulation=sim_cfg.get("psd_modulation", 3.0),
        trigger_channels=sim_cfg.get("trigger_channels", [10, 11, 18, 19]),
    )

    ds_rate = config["acquisition"]["downsampled_rate"]
    fs = config["acquisition"]["sample_rate"]
    downsample_every = int(fs / ds_rate)  # 30000 / 2000 = 15

    target_rate = ds_rate  # processing rate after downsampling
    block_samples = target_rate  # process 1 second of (downsampled) data at a time
    raw_block = int(block_samples * (fs / target_rate))  # raw samples per block

    # State: INIT -> BASELINE
    sm.to_baseline()
    log.events.log("Entering BASELINE phase")

    # Collect baseline
    baseline_period = config["baseline"]["collection_period"]
    n_baseline_blocks = int(baseline_period * target_rate / block_samples)
    log.runtime.info(f"Collecting baseline ({baseline_period}s, {n_baseline_blocks} blocks)...")

    for i in range(n_baseline_blocks):
        data = sim.generate_block(raw_block)
        ring.push(data)
        recent = ring.get_recent(ring.filled)
        filtered = preprocess(recent, fs, config["preprocessing"])
        bp = psd.analyze(filtered)
        baseline.collect(bp)

        elapsed = (i + 1) * block_samples / target_rate
        log.runtime.info(f"  Baseline {i + 1}/{n_baseline_blocks} ({elapsed:.0f}s)")

    baseline.compute_baseline()
    log.runtime.info(f"Baseline computed: {baseline.baseline[:5]}...")

    # BASELINE -> MONITORING
    sm.to_monitoring()
    log.events.log("Entering MONITORING phase")

    # Monitoring loop
    total_blocks = 120  # simulate ~2 minutes
    stim_on_cycles = 0

    for block_i in range(total_blocks):
        data = sim.generate_block(raw_block)
        ring.push(data)
        recent = ring.get_recent(ring.filled)

        filtered = preprocess(recent, fs, config["preprocessing"])
        band_power = psd.analyze(filtered)
        ratios = baseline.get_ratio(band_power)

        # Log PSD
        ts = time.strftime("%Y-%m-%dT%H:%M:%S")
        trigger_ch = sim_cfg.get("trigger_channels", [10, 11, 18, 19])[:3]
        for ch in trigger_ch:
            log.psd.append(ts, f"Ch{ch}", float(band_power[ch]),
                          float(baseline.baseline[ch]), float(ratios[ch]))

        # Check thresholds
        result = detector.update(ratios, active_indices=trigger_ch)

        if sm.state == State.MONITORING:
            if result["action"] == "start":
                sm.to_stim_on()
                log.events.log(f"STIM_START channels={result['trigger_channels']}")
                stim_on_cycles += 1

                # In simulate mode, modulate power back up after "stimulation"
                # to simulate the effect of stimulation
                # We'll keep trigger channels at high modulation for a few blocks
                # then reduce to simulate return-to-normal

        elif sm.state == State.STIM_ON:
            if result["action"] == "stop":
                sm.to_stopping()
                log.events.log(f"STIM_STOP channels={result['trigger_channels']}")
                sm.to_monitoring()
                log.events.log("-> MONITORING")
                detector.reset()

        status = (
            f"Block {block_i + 1:3d}/{total_blocks} | "
            f"State: {sm.state.value:11s} | "
            f"Ratios: {[f'{ratios[c]:.2f}' for c in trigger_ch[:4]]}"
        )
        log.runtime.info(status)
        print(f"[{time.strftime('%H:%M:%S')}] {status}")

        # Simulate changing conditions — periodically adjust modulation
        if block_i == 20:
            # Reduce ratios to trigger start
            sim.set_modulation([10, 11, 18, 19], 6.0)
            log.runtime.info("  >> Increased 30Hz modulation to trigger start")
        elif block_i == 50:
            # Increase ratios to trigger stop
            sim.set_modulation([10, 11, 18, 19], 0.5)
            log.runtime.info("  >> Reduced 30Hz modulation to allow stop")

        time.sleep(0.1)  # simulate processing interval

    log.psd.flush()
    log.runtime.info(f"Simulation complete. Stim ON cycles: {stim_on_cycles}")
    print(f"\nDone. State history: {[s[0].value for s in sm.history]}")
    print(f"Stim ON cycles triggered: {stim_on_cycles}")


def run_live(config, log):
    """Real closed-loop control with Intan RHX via TCP."""
    log.runtime.info("Starting LIVE mode")

    ch_map, ring, psd, baseline, detector, sm = build_pipeline(config, log)
    tcp_cfg = config["tcp"]

    # Connect to RHX
    client = RHXTCPClient(
        host=tcp_cfg["host"],
        port=tcp_cfg["command_port"],
        timeout=tcp_cfg.get("timeout", 5.0),
    )
    client.connect()
    log.runtime.info(f"Connected to RHX Command TCP on {tcp_cfg['host']}:{tcp_cfg['command_port']}")
    log.runtime.info(f"RunMode: {client.get_status()}")

    # Setup stimulation controller
    stim_ctrl = StimulationController(client, config, log.runtime)

    # Configure channels for data output
    rhx_names = ch_map.get_rhx_names()
    for name in rhx_names:
        client.enable_data_output(name, True)
    log.runtime.info(f"Enabled data output on {len(rhx_names)} channels")

    # Configure stimulation channels
    stim_ctrl.configure_channels(rhx_names)
    stim_ctrl.upload_all()
    log.runtime.info(f"Stimulation configured on {len(rhx_names)} channels")

    # Start acquisition
    client.start_run()
    time.sleep(0.5)
    log.runtime.info(f"RunMode: {client.get_status()}")

    # Connect to data stream
    n_channels = ch_map.total_active
    reader = DataStreamReader(
        host=tcp_cfg["host"],
        port=tcp_cfg["waveform_data_port"],
        n_channels=n_channels,
    )
    reader.connect()
    log.runtime.info(f"Connected to Data TCP on {tcp_cfg['host']}:{tcp_cfg['waveform_data_port']}")

    # State: INIT -> BASELINE
    sm.to_baseline()
    log.events.log("Entering BASELINE phase")

    # Baseline collection
    baseline_period = config["baseline"]["collection_period"]
    fs = config["acquisition"]["sample_rate"]
    ds_rate = config["acquisition"]["downsampled_rate"]
    frames_per_block = config["acquisition"]["frames_per_block"]
    n_baseline_blocks = int(baseline_period / (frames_per_block / ds_rate))

    log.runtime.info(f"Collecting baseline ({baseline_period}s, {n_baseline_blocks} blocks)...")

    for i in range(n_baseline_blocks):
        data_uv = reader.stream_blocks().__next__()
        ring.push(data_uv)
        recent = ring.get_recent(ring.filled)
        filtered = preprocess(recent, fs, config["preprocessing"])
        bp = psd.analyze(filtered)
        baseline.collect(bp)

        elapsed = (i + 1) * frames_per_block / ds_rate
        log.runtime.info(f"  Baseline {i + 1}/{n_baseline_blocks} ({elapsed:.0f}s)")

    baseline.compute_baseline()
    log.runtime.info(f"Baseline ready: {baseline.baseline[:5]}...")

    # BASELINE -> MONITORING
    sm.to_monitoring()
    log.events.log("Entering MONITORING phase")

    # Shutdown hook
    shutdown = threading.Event()

    def on_shutdown():
        shutdown.set()

    try:
        # Monitoring loop
        while not shutdown.is_set():
            data_uv = reader.stream_blocks().__next__()
            ring.push(data_uv)
            recent = ring.get_recent(ring.filled)

            filtered = preprocess(recent, fs, config["preprocessing"])
            band_power = psd.analyze(filtered)
            ratios = baseline.get_ratio(band_power)

            result = detector.update(ratios)

            if sm.state == State.MONITORING:
                if result["action"] == "start":
                    sm.to_stim_on()
                    log.events.log(f"STIM_START channels={result['trigger_channels']}")
                    # Start protocol
                    protocol_type = config.get("default_protocol", "A")
                    stop_event = stim_ctrl.start_protocol(protocol_type)

            elif sm.state == State.STIM_ON:
                if result["action"] == "stop":
                    sm.to_stopping()
                    log.events.log(f"STIM_STOP channels={result['trigger_channels']}")
                    stim_ctrl.stop()
                    sm.to_monitoring()
                    detector.reset()

            log.runtime.info(f"State: {sm.state.value} | Ratios: {ratios[:4]}")

    except KeyboardInterrupt:
        log.runtime.info("Interrupted by user")
    finally:
        stim_ctrl.stop()
        client.stop_run()
        reader.disconnect()
        client.disconnect()
        log.psd.flush()

    log.runtime.info("Live session ended")


def main():
    parser = argparse.ArgumentParser(description="RHX Closed-Loop Stimulation Controller")
    parser.add_argument("--simulate", action="store_true", help="Run with simulated data")
    parser.add_argument("--live", action="store_true", help="Run with real Intan RHX via TCP")
    parser.add_argument("--config", type=str, default="config/default_config.yaml",
                       help="Path to YAML config file")
    args = parser.parse_args()

    if not args.simulate and not args.live:
        print("Choose --simulate or --live")
        sys.exit(1)

    # Load config
    config = load_config(args.config)
    print(f"Config loaded from {args.config}")

    # Setup logging
    log = LoggerSetup(config["logging"])
    log.runtime.info("=" * 50)
    log.runtime.info("RHX Closed-Loop Controller starting")

    if args.simulate:
        run_simulate(config, log)
    else:
        run_live(config, log)

    log.runtime.info("Session ended")


if __name__ == "__main__":
    main()
