"""Simulated data generator for testing without real Intan hardware.

Generates 128 channels of noise with optional 20-40 Hz modulation
on specified channels to trigger start/stop thresholds.

Based on taskflow.md section 12.
"""

import numpy as np


class SimulatedDataGenerator:
    """Generates synthetic multi-channel data for testing closed-loop logic.

    Supports:
      - Baseline noise (Gaussian)
      - 20-40 Hz power modulation on specified channels (to simulate neural activity)
      - Configurable modulation amplitude
    """

    def __init__(self, n_channels=128, sample_rate=30000, noise_amplitude=10.0,
                 psd_modulation=3.0, trigger_channels=None, seed=42):
        self.n_channels = n_channels
        self.sample_rate = sample_rate
        self.noise_amplitude = noise_amplitude
        self.psd_modulation = psd_modulation
        self.trigger_channels = trigger_channels or []
        self._rng = np.random.RandomState(seed)
        self._t = 0  # sample counter

    def generate_block(self, n_samples):
        """Generate n_samples of simulated data.

        Returns:
            ndarray of shape (n_samples, n_channels) in uV.
        """
        # Baseline noise
        data = self._rng.randn(n_samples, self.n_channels) * self.noise_amplitude

        # Add 30 Hz modulation on trigger channels
        t = self._t + np.arange(n_samples)
        sinusoid = np.sin(2 * np.pi * 30.0 * t / self.sample_rate)

        for ch in self.trigger_channels:
            if ch < self.n_channels:
                data[:, ch] += sinusoid * self.noise_amplitude * self.psd_modulation

        self._t += n_samples
        return data

    def generate_block_with_artifact(self, n_samples, artifact_channels=None, artifact_amplitude=50.0):
        """Generate data with an additional stimulation artifact on specified channels."""
        data = self.generate_block(n_samples)
        artifact = self._rng.randn(n_samples, len(artifact_channels or [])) * artifact_amplitude
        for i, ch in enumerate(artifact_channels or []):
            if ch < self.n_channels:
                data[:, ch] += artifact[:, i]
        return data

    def set_modulation(self, channels, modulation_factor=3.0):
        """Dynamically change which channels are modulated and by how much."""
        self.trigger_channels = channels or []
        self.psd_modulation = modulation_factor

    def reset(self):
        self._t = 0
