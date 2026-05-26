"""State machine for closed-loop stimulation control.

States: INIT -> BASELINE -> MONITORING -> STIM_ON -> STOPPING -> ERROR

Transitions:
  INIT       --(start)--> BASELINE
  BASELINE   --(baseline ready)--> MONITORING
  MONITORING --(threshold:start)--> STIM_ON
  STIM_ON    --(threshold:stop)--> STOPPING
  STOPPING   --(complete)--> MONITORING
  any        --(error)--> ERROR
  ERROR      --(reset)--> INIT

Based on taskflow.md section 7.
"""

from enum import Enum
import time


class State(Enum):
    INIT = "INIT"
    BASELINE = "BASELINE"
    MONITORING = "MONITORING"
    STIM_ON = "STIM_ON"
    STOPPING = "STOPPING"
    ERROR = "ERROR"


_TRANSITIONS = {
    State.INIT:       [State.BASELINE, State.ERROR],
    State.BASELINE:   [State.MONITORING, State.ERROR],
    State.MONITORING: [State.STIM_ON, State.ERROR],
    State.STIM_ON:    [State.STOPPING, State.ERROR],
    State.STOPPING:   [State.MONITORING, State.ERROR],
    State.ERROR:      [State.INIT],
}


class StateMachine:
    """Manages closed-loop control state with transition validation."""

    def __init__(self):
        self._state = State.INIT
        self._state_start_time = time.time()
        self._history = [(State.INIT, self._state_start_time)]
        self._on_transition = None  # optional callback

    @property
    def state(self):
        return self._state

    @property
    def elapsed(self):
        """Seconds in current state."""
        return time.time() - self._state_start_time

    def set_callback(self, callback):
        """Set a callback function(state, old_state) called on each transition."""
        self._on_transition = callback

    def can_transition(self, to_state):
        return to_state in _TRANSITIONS.get(self._state, [])

    def transition(self, to_state):
        """Transition to a new state. Raises ValueError if invalid."""
        if not self.can_transition(to_state):
            raise ValueError(f"Invalid transition: {self._state.value} -> {to_state.value}")

        old_state = self._state
        self._state = to_state
        self._state_start_time = time.time()
        self._history.append((to_state, self._state_start_time))

        if self._on_transition:
            self._on_transition(to_state, old_state)

    def to_baseline(self):
        """INIT -> BASELINE"""
        self.transition(State.BASELINE)

    def to_monitoring(self):
        """BASELINE -> MONITORING"""
        self.transition(State.MONITORING)

    def to_stim_on(self):
        """MONITORING -> STIM_ON"""
        self.transition(State.STIM_ON)

    def to_stopping(self):
        """STIM_ON -> STOPPING"""
        self.transition(State.STOPPING)

    def to_error(self):
        """Any -> ERROR"""
        if self._state != State.ERROR:
            self._state = State.ERROR
            self._state_start_time = time.time()

    def reset(self):
        """ERROR -> INIT"""
        if self._state != State.ERROR:
            raise ValueError("reset() only valid from ERROR state")
        self.transition(State.INIT)

    @property
    def history(self):
        return list(self._history)
