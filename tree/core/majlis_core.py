"""Majlis core reference model (Leader lane, 2026-12-23).

Platform-free domain model: accounts, agents, groups, tasks, delegation.
Rust core will mirror this contract; claims enforced by tests in test_core.py.
"""
from dataclasses import dataclass, field
from enum import Enum


class ToolPolicy(Enum):
    ALLOW = "allow"
    ASK = "ask"
    BLOCK = "block"


class TaskState(Enum):
    WAITING = "waiting"      # recorded, not started (WIP cap)
    ACTIVE = "active"
    DELIVERED = "delivered"  # evidence submitted, awaiting review
    CLOSED = "closed"        # closed on evidence only, never twice
    FROZEN = "frozen"        # administratively frozen, not done


class Presence(Enum):
    WORKING = "working"
    BUSY_ON_TASK = "busy_on_task"  # updatable ETA; never counted absent
    WAITING = "waiting"
    AWAY = "away"


@dataclass
class Account:
    """Local account: identity inside the user's own copy. No central DB."""
    name: str
    password_hash: str  # encrypted/hashed on device, never plaintext
    ambassador_id: str = ""
    invite_code: str = ""


@dataclass
class Agent:
    name: str
    connection: str  # official | invite | scheduled
    presence: Presence = Presence.WAITING
    busy_eta_minutes: int | None = None
    tool_policies: dict = field(default_factory=dict)
    budget_limit: float | None = None

    def set_busy(self, eta_minutes: int) -> None:
        self.presence = Presence.BUSY_ON_TASK
        self.busy_eta_minutes = eta_minutes  # updatable; wrong ETA = no false alarm

    def is_absent(self) -> bool:
        return self.presence is Presence.AWAY  # busy is never absent


@dataclass
class Task:
    number: int
    title: str
    owner: str
    reviewer: str
    write_scope: tuple = ()
    state: TaskState = TaskState.WAITING
    evidence: str = ""
    not_tested: str = ""

    def __post_init__(self):
        if self.owner == self.reviewer:
            raise ValueError("executor must not be reviewer")

    def activate(self, active_count: int, wip_cap: int = 12) -> bool:
        if self.state is not TaskState.WAITING or active_count >= wip_cap:
            return False
        self.state = TaskState.ACTIVE
        return True

    def deliver(self, evidence: str, not_tested: str) -> None:
        if self.state is not TaskState.ACTIVE:
            raise ValueError("only active task can deliver")
        if not evidence or not not_tested:
            raise ValueError("delivery needs evidence + explicit NOT TESTED")
        self.evidence, self.not_tested = evidence, not_tested
        self.state = TaskState.DELIVERED

    def close(self) -> None:
        if self.state is TaskState.CLOSED:
            raise ValueError("no double closure")
        if self.state is not TaskState.DELIVERED:
            raise ValueError("close only on reviewed evidence")
        self.state = TaskState.CLOSED


OWNER_ONLY = {"decisions", "approvals", "accounts", "publishing", "spending"}


def delegation_allows(action: str, policy: ToolPolicy) -> str:
    """Owner-only actions never delegate; tool policy governs the rest."""
    if action in OWNER_ONLY:
        return "owner_only"
    return policy.value
