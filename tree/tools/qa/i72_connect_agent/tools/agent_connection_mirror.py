"""Python mirror of agent_connection_machine.dart (I-72).

Same states, guards, generation/stale-result rule, backoff table and
restore semantics, so the contract is executable where Dart/Flutter
are unavailable. No secrets are stored.
"""
from enum import Enum


class AgentConnectionState(Enum):
    disconnected = "disconnected"
    connecting = "connecting"
    verifying = "verifying"
    connected = "connected"
    disconnecting = "disconnecting"
    reconnecting = "reconnecting"
    failed = "failed"


class ConnectionFailure(Enum):
    none = "none"
    network = "network"
    verificationRejected = "verificationRejected"
    verificationExpired = "verificationExpired"
    timeout = "timeout"
    cancelled = "cancelled"
    interrupted = "interrupted"
    unknown = "unknown"


MAX_RECONNECT_ATTEMPTS = 5
_BACKOFF = [1, 2, 4, 8, 16, 30, 60]
_TRANSIENT = {
    AgentConnectionState.connecting,
    AgentConnectionState.verifying,
    AgentConnectionState.disconnecting,
    AgentConnectionState.reconnecting,
}


def backoff_seconds(failed_attempts: int) -> int:
    if failed_attempts <= 0:
        return 0
    return _BACKOFF[min(failed_attempts - 1, len(_BACKOFF) - 1)]


class AgentConnectionMachine:
    def __init__(self):
        self.state = AgentConnectionState.disconnected
        self.failure = ConnectionFailure.none
        self.generation = 0
        self.failed_attempts = 0

    @property
    def is_busy(self):
        return self.state in _TRANSIENT

    @property
    def is_connected(self):
        return self.state is AgentConnectionState.connected

    @property
    def can_connect(self):
        return self.state in (
            AgentConnectionState.disconnected,
            AgentConnectionState.failed,
        )

    @property
    def can_disconnect(self):
        return self.state not in (
            AgentConnectionState.disconnected,
            AgentConnectionState.disconnecting,
        )

    @property
    def can_reconnect(self):
        return self.state is AgentConnectionState.connected or (
            self.state is AgentConnectionState.failed
            and self.failed_attempts < MAX_RECONNECT_ATTEMPTS
        )

    @property
    def next_backoff_seconds(self):
        return backoff_seconds(self.failed_attempts)

    def connect(self) -> int:
        if not self.can_connect:
            raise RuntimeError(f"cannot connect from {self.state.value}")
        self.generation += 1
        self.failure = ConnectionFailure.none
        self.state = AgentConnectionState.connecting
        return self.generation

    def reconnect(self) -> int:
        if not self.can_reconnect:
            raise RuntimeError(f"cannot reconnect from {self.state.value}")
        self.generation += 1
        self.failure = ConnectionFailure.none
        self.state = AgentConnectionState.reconnecting
        return self.generation

    def mark_verifying(self, generation: int) -> bool:
        if generation != self.generation:
            return False
        if self.state not in (
            AgentConnectionState.connecting,
            AgentConnectionState.reconnecting,
        ):
            raise RuntimeError(f"cannot verify from {self.state.value}")
        self.state = AgentConnectionState.verifying
        return True

    def mark_connected(self, generation: int) -> bool:
        if generation != self.generation:
            return False
        if self.state is not AgentConnectionState.verifying:
            raise RuntimeError(f"cannot connect-complete from {self.state.value}")
        self.state = AgentConnectionState.connected
        self.failure = ConnectionFailure.none
        self.failed_attempts = 0
        return True

    def fail(self, generation: int, failure: ConnectionFailure) -> bool:
        if generation != self.generation:
            return False
        if self.state not in (
            AgentConnectionState.connecting,
            AgentConnectionState.verifying,
            AgentConnectionState.reconnecting,
        ):
            raise RuntimeError(f"cannot fail from {self.state.value}")
        self.state = AgentConnectionState.failed
        self.failure = (
            ConnectionFailure.unknown
            if failure is ConnectionFailure.none
            else failure
        )
        self.failed_attempts += 1
        return True

    def disconnect(self) -> int:
        if not self.can_disconnect:
            raise RuntimeError(f"cannot disconnect from {self.state.value}")
        self.generation += 1
        self.state = AgentConnectionState.disconnecting
        return self.generation

    def mark_disconnected(self, generation: int) -> bool:
        if generation != self.generation:
            return False
        if self.state is not AgentConnectionState.disconnecting:
            raise RuntimeError(f"cannot disconnect-complete from {self.state.value}")
        self.state = AgentConnectionState.disconnected
        self.failure = ConnectionFailure.none
        self.failed_attempts = 0
        return True

    def snapshot(self) -> dict:
        return {
            "state": self.state.value,
            "failure": self.failure.value,
            "failedAttempts": self.failed_attempts,
        }

    @staticmethod
    def restore(snapshot: dict) -> "AgentConnectionMachine":
        machine = AgentConnectionMachine()
        attempts = snapshot.get("failedAttempts")
        machine.failed_attempts = attempts if isinstance(attempts, int) and attempts > 0 else 0
        try:
            restored = AgentConnectionState(snapshot.get("state"))
        except ValueError:
            machine.state = AgentConnectionState.disconnected
            machine.failure = ConnectionFailure.unknown
            return machine
        if restored in _TRANSIENT:
            machine.state = AgentConnectionState.disconnected
            machine.failure = ConnectionFailure.interrupted
            return machine
        machine.state = restored
        try:
            machine.failure = ConnectionFailure(snapshot.get("failure"))
        except ValueError:
            machine.failure = ConnectionFailure.none
        return machine
