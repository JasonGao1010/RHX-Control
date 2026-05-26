"""RHX Command TCP client.

Connects to Intan RHX Data Acquisition Software Command TCP socket.
Sends configuration and trigger commands. All parameter names verified
from Intan RHX 3.5 source code (stimparameters.cpp, commandparser.cpp).

Based on taskflow.md section 8, 14.
"""

import socket
import time
import threading
from contextlib import contextmanager


class RHXTCPClient:
    """Manages a Command TCP connection to Intan RHX software."""

    def __init__(self, host="127.0.0.1", port=5000, timeout=5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self._sock = None
        self._lock = threading.Lock()

    def connect(self):
        """Open TCP connection to RHX Command socket."""
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.settimeout(self.timeout)
        self._sock.connect((self.host, self.port))

    def disconnect(self):
        if self._sock:
            try:
                self._sock.close()
            except Exception:
                pass
            self._sock = None

    @property
    def is_connected(self):
        return self._sock is not None

    def send_command(self, cmd):
        """Send a raw command string and return the response."""
        with self._lock:
            self._sock.sendall(cmd.encode("utf-8") + b"\r\n")
            time.sleep(0.05)
            try:
                self._sock.settimeout(0.5)
                resp = self._sock.recv(4096)
                return resp.decode("utf-8", errors="replace").strip()
            except socket.timeout:
                return ""

    def get_status(self):
        """Get current run mode."""
        return self.send_command("get runmode")

    def start_run(self):
        """Start data acquisition (Run mode)."""
        self.send_command("set runmode run")

    def stop_run(self):
        """Stop data acquisition."""
        self.send_command("set runmode stop")

    def trigger_stimulation(self):
        """Send a single global F1 trigger pulse.

        All target channels must have been pre-configured with Source=KeyPressF1
        and uploadstimparameters executed.
        """
        self.send_command("execute manualstimtriggerpulse F1")

    def configure_channel(self, rhx_name, **params):
        """Set stimulation parameters for a channel.

        Valid parameter names (from RHX 3.5 source):
            StimEnabled, Source, Shape, Polarity,
            FirstPhaseAmplitudeMicroAmps, SecondPhaseAmplitudeMicroAmps,
            FirstPhaseDurationMicroseconds, SecondPhaseDurationMicroseconds,
            InterphaseDelayMicroseconds,
            PulseOrTrain, NumberOfStimPulses,
            PostTriggerDelayMicroseconds, PulseTrainPeriodMicroseconds,
            RefractoryPeriodMicroseconds,
            PreStimAmpSettleMicroseconds, PostStimAmpSettleMicroseconds,
            PostStimChargeRecovOnMicroseconds, PostStimChargeRecovOffMicroseconds,
            EnableAmpSettle, MaintainAmpSettle, EnableChargeRecovery,
            TriggerEdgeOrLevel, TriggerHighOrLow,
            TCPDataOutputEnabled, TCPDataOutputEnabledLow,
            TCPDataOutputEnabledHigh, TCPDataOutputEnabledSpike,
            TCPDataOutputEnabledDC, TCPDataOutputEnabledStim,
        """
        for name, value in params.items():
            self.send_command(f"set {rhx_name}.{name} {value}")

    def upload_parameters(self, rhx_name):
        """Upload stimulation parameters to a channel (required after config)."""
        self.send_command(f"execute uploadstimparameters {rhx_name}")

    def enable_data_output(self, rhx_name, enabled=True):
        """Enable/disable TCP waveform data output for a channel."""
        val = "true" if enabled else "false"
        self.send_command(f"set {rhx_name}.TCPDataOutputEnabled {val}")

    def get_channel_param(self, rhx_name, param):
        """Read a channel parameter."""
        return self.send_command(f"get {rhx_name}.{param}")

    @contextmanager
    def session(self):
        """Context manager for automatic connect/disconnect."""
        self.connect()
        try:
            yield self
        finally:
            self.disconnect()
