"""Stimulation controller — bridges TCP client, protocols, and closed-loop logic.

Based on taskflow.md section 15.
"""

import logging
import threading
from .stimulation_protocols import (
    StimulationProtocol, ProtocolA, ProtocolB, ProtocolRunner,
    build_rhx_stim_commands, load_stimulation_protocol,
)


class StimulationController:
    """Configures channels, uploads parameters, and runs stimulation protocols."""

    def __init__(self, tcp_client, config, logger=None):
        self._tcp = tcp_client
        self._config = config
        self._log = logger or logging.getLogger(__name__)
        self._waveform = load_stimulation_protocol(config)
        self._channels_configured = set()
        self._runner = None

    def configure_channels(self, rhx_names):
        """Send stimulation configuration commands for a list of RHX channel names.

        Channels are configured but parameters not yet uploaded.
        """
        cmds = build_rhx_stim_commands(rhx_names, self._waveform)
        for cmd in cmds:
            resp = self._tcp.send_command(cmd)
            if resp and "Unrecognized" in resp:
                self._log.warning(f"RHX rejected: {cmd} -> {resp}")

        for name in rhx_names:
            self._channels_configured.add(name)

    def upload_all(self):
        """Upload stimulation parameters to all configured channels."""
        for name in self._channels_configured:
            self._tcp.upload_parameters(name)

    def trigger(self):
        """Send a single global F1 trigger pulse."""
        self._tcp.trigger_stimulation()

    def start_protocol(self, protocol_type, protocol_config=None):
        """Start Protocol A or B. protocol_config overrides defaults."""
        stopped = threading.Event()

        def trigger_fn():
            self._tcp.trigger_stimulation()

        self._runner = ProtocolRunner(trigger_fn, lambda: stopped.is_set())

        if protocol_type.upper() == "A":
            pa = protocol_config or self._load_A()
            self._log.info(f"Starting Protocol A: {pa.cycle_count} cycles x {pa.cycle_duration_s}s")
            self._runner.run_async("A", pa)
        elif protocol_type.upper() == "B":
            pb = protocol_config or self._load_B()
            self._log.info(f"Starting Protocol B: {pb.duration_s}s @ {pb.frequency_hz}Hz")
            self._runner.run_async("B", pb)

        return stopped  # caller can set this event to abort

    def stop(self):
        """Abort the running protocol."""
        if self._runner:
            self._runner.stop()
            self._runner = None

    def is_running(self):
        return self._runner is not None and self._runner.is_running()

    def _load_A(self):
        from .stimulation_protocols import load_protocol_A
        return load_protocol_A(self._config)

    def _load_B(self):
        from .stimulation_protocols import load_protocol_B
        return load_protocol_B(self._config)

    @property
    def waveform(self):
        return self._waveform
