//! Majlis core domain (lane I-01).
//!
//! Standard-library-only model of the studio's core invariants:
//! account / agent / task lifecycles, presence with heartbeat staleness,
//! bounded delegation, evidence-gated submission, no-double-closure, and a
//! persistence-facing snapshot format (deterministic text encode/decode plus
//! a `SnapshotStore` trait, an in-memory store, and a hardened file-backed
//! store) so a real database layer can sit behind it
//! without changing domain rules.
//!
//! Time is a logical clock (`u64` ticks) supplied by the caller; the core
//! never reads a wall clock, which keeps every rule testable and replayable.
//! Every successful mutation appends one audit [`Event`] with a monotonic
//! sequence number. Failed mutations change nothing and append nothing.

use std::collections::BTreeMap;
use std::fmt;

/// Logical time in caller-defined ticks (seconds, minutes, ...).
pub type Tick = u64;

macro_rules! id_type {
    ($name:ident) => {
        #[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Debug)]
        pub struct $name(pub u64);
        impl fmt::Display for $name {
            fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
                write!(f, "{}", self.0)
            }
        }
    };
}
id_type!(AccountId);
id_type!(AgentId);
id_type!(TaskId);
id_type!(DelegationId);
id_type!(EvidenceId);

#[derive(Clone, PartialEq, Eq, Debug)]
pub enum CoreError {
    NotFound(&'static str),
    EmptyName,
    InvalidTransition(&'static str),
    AlreadyClosed,
    AccountNotActive,
    AgentNotActive,
    AgentRetired,
    SelfDelegation,
    DelegationTooDeep { max: u32 },
    DelegationExpired,
    EvidenceRequired,
    InvalidEvidenceHash,
    DuplicateEvidenceHash,
    OpenWorkRemains,
    NotAssignee,
    Snapshot(String),
}

impl fmt::Display for CoreError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{self:?}")
    }
}
impl std::error::Error for CoreError {}

pub type Result<T> = std::result::Result<T, CoreError>;

// ---------------------------------------------------------------- accounts

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum AccountStatus {
    Active,
    Suspended,
    Closed,
}

#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Account {
    pub id: AccountId,
    pub name: String,
    pub status: AccountStatus,
    pub created_at: Tick,
}

// ------------------------------------------------------------------ agents

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum AgentStatus {
    Registered,
    Active,
    Paused,
    Retired,
}

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum Presence {
    Online,
    Busy,
    Away,
    Offline,
}

#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Agent {
    pub id: AgentId,
    pub account: AccountId,
    pub name: String,
    pub status: AgentStatus,
    pub presence: Presence,
    pub last_heartbeat: Option<Tick>,
}

impl Agent {
    /// Presence as observed at `now`: a heartbeat older than `stale_after`
    /// ticks reads as Offline regardless of the last reported presence.
    /// Retired agents are always Offline.
    pub fn presence_at(&self, now: Tick, stale_after: Tick) -> Presence {
        if self.status == AgentStatus::Retired {
            return Presence::Offline;
        }
        match self.last_heartbeat {
            Some(t) if now.saturating_sub(t) <= stale_after => self.presence,
            _ => Presence::Offline,
        }
    }
}

// ------------------------------------------------------------------- tasks

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum TaskStatus {
    Open,
    Claimed,
    InProgress,
    Submitted,
    Accepted,
    Rejected,
    Closed,
    Cancelled,
}

impl TaskStatus {
    pub fn is_terminal(self) -> bool {
        matches!(self, TaskStatus::Closed | TaskStatus::Cancelled)
    }
    pub fn is_open_work(self) -> bool {
        !self.is_terminal() && self != TaskStatus::Accepted
    }
}

#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Task {
    pub id: TaskId,
    pub account: AccountId,
    pub title: String,
    pub status: TaskStatus,
    pub assignee: Option<AgentId>,
    /// Who may judge a submission; must differ from the executor when set
    /// at acceptance time (non-executor review rule).
    pub reviewer: Option<AgentId>,
    pub created_at: Tick,
    pub closed_at: Option<Tick>,
    pub closure_count: u32,
}

// -------------------------------------------------------------- delegation

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum DelegationStatus {
    Active,
    Revoked,
    Expired,
    Completed,
}

#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Delegation {
    pub id: DelegationId,
    pub task: TaskId,
    pub from: AgentId,
    pub to: AgentId,
    pub depth: u32,
    pub expires_at: Tick,
    pub status: DelegationStatus,
}

// ---------------------------------------------------------------- evidence

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
pub enum EvidenceKind {
    TestRun,
    Artifact,
    Screenshot,
    Report,
    Other,
}

#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Evidence {
    pub id: EvidenceId,
    pub task: TaskId,
    pub submitted_by: AgentId,
    pub kind: EvidenceKind,
    /// Lowercase hex SHA-256 (64 chars). The core validates shape only;
    /// hashing bytes is the caller's layer.
    pub sha256_hex: String,
    pub note: String,
    pub at: Tick,
}

fn valid_sha256_hex(s: &str) -> bool {
    s.len() == 64
        && s.bytes()
            .all(|b| b.is_ascii_digit() || (b'a'..=b'f').contains(&b))
}

// ------------------------------------------------------------------ events

#[derive(Clone, PartialEq, Eq, Debug)]
pub struct Event {
    pub seq: u64,
    pub at: Tick,
    pub kind: &'static str,
    pub subject: u64,
}

// -------------------------------------------------------------------- core

pub const MAX_DELEGATION_DEPTH: u32 = 3;

#[derive(Clone, Default, Debug)]
pub struct Core {
    accounts: BTreeMap<AccountId, Account>,
    agents: BTreeMap<AgentId, Agent>,
    tasks: BTreeMap<TaskId, Task>,
    delegations: BTreeMap<DelegationId, Delegation>,
    evidence: BTreeMap<EvidenceId, Evidence>,
    events: Vec<Event>,
    next_id: u64,
    next_event_seq: u64,
}

impl Core {
    pub fn new() -> Self {
        Self {
            next_id: 1,
            next_event_seq: 1,
            ..Self::default()
        }
    }

    fn alloc(&mut self) -> u64 {
        let id = self.next_id;
        self.next_id += 1;
        id
    }

    fn record(&mut self, at: Tick, kind: &'static str, subject: u64) {
        let seq = self.next_event_seq;
        self.next_event_seq += 1;
        self.events.push(Event {
            seq,
            at,
            kind,
            subject,
        });
    }

    pub fn events(&self) -> &[Event] {
        &self.events
    }
    pub fn account(&self, id: AccountId) -> Option<&Account> {
        self.accounts.get(&id)
    }
    pub fn agent(&self, id: AgentId) -> Option<&Agent> {
        self.agents.get(&id)
    }
    pub fn task(&self, id: TaskId) -> Option<&Task> {
        self.tasks.get(&id)
    }
    pub fn delegation(&self, id: DelegationId) -> Option<&Delegation> {
        self.delegations.get(&id)
    }
    pub fn evidence_for(&self, task: TaskId) -> Vec<&Evidence> {
        self.evidence.values().filter(|e| e.task == task).collect()
    }

    // ------------------------------------------------------------ accounts

    pub fn create_account(&mut self, name: &str, now: Tick) -> Result<AccountId> {
        if name.trim().is_empty() {
            return Err(CoreError::EmptyName);
        }
        let id = AccountId(self.alloc());
        self.accounts.insert(
            id,
            Account {
                id,
                name: name.to_string(),
                status: AccountStatus::Active,
                created_at: now,
            },
        );
        self.record(now, "account.created", id.0);
        Ok(id)
    }

    pub fn suspend_account(&mut self, id: AccountId, now: Tick) -> Result<()> {
        let a = self
            .accounts
            .get_mut(&id)
            .ok_or(CoreError::NotFound("account"))?;
        if a.status != AccountStatus::Active {
            return Err(CoreError::InvalidTransition("account.suspend"));
        }
        a.status = AccountStatus::Suspended;
        self.record(now, "account.suspended", id.0);
        Ok(())
    }

    pub fn reactivate_account(&mut self, id: AccountId, now: Tick) -> Result<()> {
        let a = self
            .accounts
            .get_mut(&id)
            .ok_or(CoreError::NotFound("account"))?;
        if a.status != AccountStatus::Suspended {
            return Err(CoreError::InvalidTransition("account.reactivate"));
        }
        a.status = AccountStatus::Active;
        self.record(now, "account.reactivated", id.0);
        Ok(())
    }

    /// Closing an account is refused while any of its tasks is still open
    /// work or any agent is not retired — closure must not orphan work.
    /// Closing twice is `AlreadyClosed`, never a silent success.
    pub fn close_account(&mut self, id: AccountId, now: Tick) -> Result<()> {
        let status = self
            .accounts
            .get(&id)
            .ok_or(CoreError::NotFound("account"))?
            .status;
        if status == AccountStatus::Closed {
            return Err(CoreError::AlreadyClosed);
        }
        if self
            .tasks
            .values()
            .any(|t| t.account == id && t.status.is_open_work())
            || self
                .agents
                .values()
                .any(|a| a.account == id && a.status != AgentStatus::Retired)
        {
            return Err(CoreError::OpenWorkRemains);
        }
        self.accounts.get_mut(&id).unwrap().status = AccountStatus::Closed;
        self.record(now, "account.closed", id.0);
        Ok(())
    }

    // -------------------------------------------------------------- agents

    pub fn register_agent(
        &mut self,
        account: AccountId,
        name: &str,
        now: Tick,
    ) -> Result<AgentId> {
        if name.trim().is_empty() {
            return Err(CoreError::EmptyName);
        }
        let acc = self
            .accounts
            .get(&account)
            .ok_or(CoreError::NotFound("account"))?;
        if acc.status != AccountStatus::Active {
            return Err(CoreError::AccountNotActive);
        }
        let id = AgentId(self.alloc());
        self.agents.insert(
            id,
            Agent {
                id,
                account,
                name: name.to_string(),
                status: AgentStatus::Registered,
                presence: Presence::Offline,
                last_heartbeat: None,
            },
        );
        self.record(now, "agent.registered", id.0);
        Ok(id)
    }

    fn agent_mut(&mut self, id: AgentId) -> Result<&mut Agent> {
        self.agents.get_mut(&id).ok_or(CoreError::NotFound("agent"))
    }

    pub fn activate_agent(&mut self, id: AgentId, now: Tick) -> Result<()> {
        let a = self.agent_mut(id)?;
        match a.status {
            AgentStatus::Registered | AgentStatus::Paused => a.status = AgentStatus::Active,
            AgentStatus::Retired => return Err(CoreError::AgentRetired),
            AgentStatus::Active => return Err(CoreError::InvalidTransition("agent.activate")),
        }
        self.record(now, "agent.activated", id.0);
        Ok(())
    }

    pub fn pause_agent(&mut self, id: AgentId, now: Tick) -> Result<()> {
        let a = self.agent_mut(id)?;
        if a.status == AgentStatus::Retired {
            return Err(CoreError::AgentRetired);
        }
        if a.status != AgentStatus::Active {
            return Err(CoreError::InvalidTransition("agent.pause"));
        }
        a.status = AgentStatus::Paused;
        self.record(now, "agent.paused", id.0);
        Ok(())
    }

    /// Retiring is terminal and refused while the agent holds open work.
    pub fn retire_agent(&mut self, id: AgentId, now: Tick) -> Result<()> {
        if !self.agents.contains_key(&id) {
            return Err(CoreError::NotFound("agent"));
        }
        if self
            .tasks
            .values()
            .any(|t| t.assignee == Some(id) && t.status.is_open_work())
        {
            return Err(CoreError::OpenWorkRemains);
        }
        let a = self.agent_mut(id)?;
        if a.status == AgentStatus::Retired {
            return Err(CoreError::AlreadyClosed);
        }
        a.status = AgentStatus::Retired;
        a.presence = Presence::Offline;
        self.record(now, "agent.retired", id.0);
        Ok(())
    }

    pub fn heartbeat(&mut self, id: AgentId, presence: Presence, now: Tick) -> Result<()> {
        let a = self.agent_mut(id)?;
        if a.status == AgentStatus::Retired {
            return Err(CoreError::AgentRetired);
        }
        a.presence = presence;
        a.last_heartbeat = Some(now);
        self.record(now, "agent.heartbeat", id.0);
        Ok(())
    }

    fn require_active_agent(&self, id: AgentId) -> Result<()> {
        match self.agents.get(&id) {
            None => Err(CoreError::NotFound("agent")),
            Some(a) if a.status == AgentStatus::Retired => Err(CoreError::AgentRetired),
            Some(a) if a.status != AgentStatus::Active => Err(CoreError::AgentNotActive),
            Some(_) => Ok(()),
        }
    }

    // --------------------------------------------------------------- tasks

    pub fn create_task(
        &mut self,
        account: AccountId,
        title: &str,
        reviewer: Option<AgentId>,
        now: Tick,
    ) -> Result<TaskId> {
        if title.trim().is_empty() {
            return Err(CoreError::EmptyName);
        }
        let acc = self
            .accounts
            .get(&account)
            .ok_or(CoreError::NotFound("account"))?;
        if acc.status != AccountStatus::Active {
            return Err(CoreError::AccountNotActive);
        }
        if let Some(r) = reviewer {
            if !self.agents.contains_key(&r) {
                return Err(CoreError::NotFound("agent"));
            }
        }
        let id = TaskId(self.alloc());
        self.tasks.insert(
            id,
            Task {
                id,
                account,
                title: title.to_string(),
                status: TaskStatus::Open,
                assignee: None,
                reviewer,
                created_at: now,
                closed_at: None,
                closure_count: 0,
            },
        );
        self.record(now, "task.created", id.0);
        Ok(id)
    }

    fn task_mut(&mut self, id: TaskId) -> Result<&mut Task> {
        self.tasks.get_mut(&id).ok_or(CoreError::NotFound("task"))
    }

    pub fn claim_task(&mut self, task: TaskId, agent: AgentId, now: Tick) -> Result<()> {
        self.require_active_agent(agent)?;
        let t = self.task_mut(task)?;
        if t.status.is_terminal() {
            return Err(CoreError::AlreadyClosed);
        }
        if t.status != TaskStatus::Open {
            return Err(CoreError::InvalidTransition("task.claim"));
        }
        t.assignee = Some(agent);
        t.status = TaskStatus::Claimed;
        self.record(now, "task.claimed", task.0);
        Ok(())
    }

    pub fn start_task(&mut self, task: TaskId, agent: AgentId, now: Tick) -> Result<()> {
        self.require_active_agent(agent)?;
        let t = self.task_mut(task)?;
        if t.assignee != Some(agent) {
            return Err(CoreError::NotAssignee);
        }
        if t.status != TaskStatus::Claimed && t.status != TaskStatus::Rejected {
            return Err(CoreError::InvalidTransition("task.start"));
        }
        t.status = TaskStatus::InProgress;
        self.record(now, "task.started", task.0);
        Ok(())
    }

    pub fn attach_evidence(
        &mut self,
        task: TaskId,
        by: AgentId,
        kind: EvidenceKind,
        sha256_hex: &str,
        note: &str,
        now: Tick,
    ) -> Result<EvidenceId> {
        self.require_active_agent(by)?;
        if !valid_sha256_hex(sha256_hex) {
            return Err(CoreError::InvalidEvidenceHash);
        }
        let t = self.tasks.get(&task).ok_or(CoreError::NotFound("task"))?;
        if t.status.is_terminal() {
            return Err(CoreError::AlreadyClosed);
        }
        if self
            .evidence
            .values()
            .any(|e| e.task == task && e.sha256_hex == sha256_hex)
        {
            return Err(CoreError::DuplicateEvidenceHash);
        }
        let id = EvidenceId(self.alloc());
        self.evidence.insert(
            id,
            Evidence {
                id,
                task,
                submitted_by: by,
                kind,
                sha256_hex: sha256_hex.to_string(),
                note: note.to_string(),
                at: now,
            },
        );
        self.record(now, "evidence.attached", task.0);
        Ok(id)
    }

    /// Submission is evidence-gated: no evidence, no submission.
    pub fn submit_task(&mut self, task: TaskId, agent: AgentId, now: Tick) -> Result<()> {
        self.require_active_agent(agent)?;
        if self.evidence_for(task).is_empty() {
            return Err(CoreError::EvidenceRequired);
        }
        let t = self.task_mut(task)?;
        if t.assignee != Some(agent) {
            return Err(CoreError::NotAssignee);
        }
        if t.status != TaskStatus::InProgress {
            return Err(CoreError::InvalidTransition("task.submit"));
        }
        t.status = TaskStatus::Submitted;
        self.record(now, "task.submitted", task.0);
        Ok(())
    }

    /// Acceptance requires a judge who is not the executor. When the task
    /// names a reviewer, only that reviewer may accept or reject.
    fn judge(&mut self, task: TaskId, judge: AgentId, accept: bool, now: Tick) -> Result<()> {
        self.require_active_agent(judge)?;
        let t = self.task_mut(task)?;
        if t.status != TaskStatus::Submitted {
            return Err(CoreError::InvalidTransition("task.judge"));
        }
        if t.assignee == Some(judge) {
            return Err(CoreError::InvalidTransition("task.self-review"));
        }
        if let Some(r) = t.reviewer {
            if r != judge {
                return Err(CoreError::NotAssignee);
            }
        }
        t.status = if accept {
            TaskStatus::Accepted
        } else {
            TaskStatus::Rejected
        };
        self.record(
            now,
            if accept { "task.accepted" } else { "task.rejected" },
            task.0,
        );
        Ok(())
    }

    pub fn accept_task(&mut self, task: TaskId, judge: AgentId, now: Tick) -> Result<()> {
        self.judge(task, judge, true, now)
    }
    pub fn reject_task(&mut self, task: TaskId, judge: AgentId, now: Tick) -> Result<()> {
        self.judge(task, judge, false, now)
    }

    /// No-double-closure: a task closes exactly once, from Accepted only.
    /// A second close (or closing a cancelled task) is `AlreadyClosed` and
    /// leaves `closure_count` at 1.
    pub fn close_task(&mut self, task: TaskId, now: Tick) -> Result<()> {
        let t = self.task_mut(task)?;
        if t.status.is_terminal() {
            return Err(CoreError::AlreadyClosed);
        }
        if t.status != TaskStatus::Accepted {
            return Err(CoreError::InvalidTransition("task.close"));
        }
        t.status = TaskStatus::Closed;
        t.closed_at = Some(now);
        t.closure_count += 1;
        // Any still-active delegation on this task completes with it.
        for d in self.delegations.values_mut() {
            if d.task == task && d.status == DelegationStatus::Active {
                d.status = DelegationStatus::Completed;
            }
        }
        self.record(now, "task.closed", task.0);
        Ok(())
    }

    pub fn cancel_task(&mut self, task: TaskId, now: Tick) -> Result<()> {
        let t = self.task_mut(task)?;
        if t.status.is_terminal() {
            return Err(CoreError::AlreadyClosed);
        }
        t.status = TaskStatus::Cancelled;
        t.closed_at = Some(now);
        t.closure_count += 1;
        self.record(now, "task.cancelled", task.0);
        Ok(())
    }

    // ---------------------------------------------------------- delegation

    /// Delegate a claimed/in-progress task to another active agent. Depth is
    /// derived from the chain of active delegations on the task and capped
    /// at [`MAX_DELEGATION_DEPTH`]; self-delegation and delegating terminal
    /// work are refused. The assignee moves to the delegate.
    pub fn delegate(
        &mut self,
        task: TaskId,
        from: AgentId,
        to: AgentId,
        expires_at: Tick,
        now: Tick,
    ) -> Result<DelegationId> {
        if from == to {
            return Err(CoreError::SelfDelegation);
        }
        self.require_active_agent(from)?;
        self.require_active_agent(to)?;
        if expires_at <= now {
            return Err(CoreError::DelegationExpired);
        }
        let t = self.tasks.get(&task).ok_or(CoreError::NotFound("task"))?;
        if t.status.is_terminal() {
            return Err(CoreError::AlreadyClosed);
        }
        if t.assignee != Some(from) {
            return Err(CoreError::NotAssignee);
        }
        if !matches!(t.status, TaskStatus::Claimed | TaskStatus::InProgress) {
            return Err(CoreError::InvalidTransition("task.delegate"));
        }
        let depth = self
            .delegations
            .values()
            .filter(|d| d.task == task && d.status == DelegationStatus::Active)
            .map(|d| d.depth)
            .max()
            .unwrap_or(0)
            + 1;
        if depth > MAX_DELEGATION_DEPTH {
            return Err(CoreError::DelegationTooDeep {
                max: MAX_DELEGATION_DEPTH,
            });
        }
        let id = DelegationId(self.alloc());
        self.delegations.insert(
            id,
            Delegation {
                id,
                task,
                from,
                to,
                depth,
                expires_at,
                status: DelegationStatus::Active,
            },
        );
        self.tasks.get_mut(&task).unwrap().assignee = Some(to);
        self.record(now, "task.delegated", task.0);
        Ok(id)
    }

    pub fn revoke_delegation(&mut self, id: DelegationId, now: Tick) -> Result<()> {
        let d = self
            .delegations
            .get_mut(&id)
            .ok_or(CoreError::NotFound("delegation"))?;
        if d.status != DelegationStatus::Active {
            return Err(CoreError::InvalidTransition("delegation.revoke"));
        }
        d.status = DelegationStatus::Revoked;
        let (task, from) = (d.task, d.from);
        if let Some(t) = self.tasks.get_mut(&task) {
            if !t.status.is_terminal() {
                t.assignee = Some(from);
            }
        }
        self.record(now, "delegation.revoked", task.0);
        Ok(())
    }

    /// Expire active delegations whose deadline has passed; the task returns
    /// to the delegator. Returns how many expired.
    pub fn expire_delegations(&mut self, now: Tick) -> usize {
        let mut expired = Vec::new();
        for d in self.delegations.values_mut() {
            if d.status == DelegationStatus::Active && d.expires_at <= now {
                d.status = DelegationStatus::Expired;
                expired.push((d.task, d.from));
            }
        }
        let n = expired.len();
        for (task, from) in expired {
            if let Some(t) = self.tasks.get_mut(&task) {
                if !t.status.is_terminal() {
                    t.assignee = Some(from);
                }
            }
            self.record(now, "delegation.expired", task.0);
        }
        n
    }
}

// ------------------------------------------------------- persistence-facing

/// A store that persists opaque snapshot bytes. The domain owns the format;
/// the store owns durability (file, database row, object storage).
pub trait SnapshotStore {
    fn save(&mut self, bytes: &[u8]) -> Result<()>;
    fn load(&self) -> Result<Option<Vec<u8>>>;
}

#[derive(Default)]
pub struct InMemoryStore {
    bytes: Option<Vec<u8>>,
}

impl SnapshotStore for InMemoryStore {
    fn save(&mut self, bytes: &[u8]) -> Result<()> {
        self.bytes = Some(bytes.to_vec());
        Ok(())
    }
    fn load(&self) -> Result<Option<Vec<u8>>> {
        Ok(self.bytes.clone())
    }
}

/// File-backed [`SnapshotStore`] (I-01 slice 2 hardening).
///
/// On-disk frame: `majlis-file-snapshot v1\n<len>\n<fnv1a64-hex>\n<payload>`.
/// The length + checksum (FNV-1a 64, corruption detection only — not
/// cryptographic) make a truncated or bit-flipped file a loud
/// `CoreError::Snapshot` on load, never a partial payload. A missing file
/// loads as `None`; an empty file is corruption, not `None`.
///
/// Saves are atomic for readers: the frame is written to a unique temp file
/// in the same directory, `sync_all`ed, then renamed over the target, and
/// the parent directory is synced (Unix) so the rename itself is durable.
/// A crashed save leaves at most a stray temp file; the previous snapshot
/// stays intact and loadable.
///
/// Writers are serialized two ways: clones of one store share an in-process
/// mutex, and separate instances/processes on the same path serialize on a
/// `<path>.lock` file created with `create_new`. Acquisition retries until
/// `lock_timeout` (default 5s) and then fails loudly, leaving the existing
/// snapshot untouched — a stale lock from a crashed writer must be removed
/// by an operator, it is never silently stolen. Loads take no lock: rename
/// atomicity means a reader sees the whole old frame or the whole new one.
#[derive(Clone)]
pub struct FileSnapshotStore {
    path: std::path::PathBuf,
    lock_timeout: std::time::Duration,
    gate: std::sync::Arc<std::sync::Mutex<()>>,
}

const FILE_FRAME_MAGIC: &str = "majlis-file-snapshot v1";

fn fnv1a64(bytes: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf2_9ce4_8422_2325;
    for &b in bytes {
        hash ^= u64::from(b);
        hash = hash.wrapping_mul(0x0000_0100_0000_01b3);
    }
    hash
}

fn frame_snapshot(bytes: &[u8]) -> Vec<u8> {
    let mut out = format!(
        "{FILE_FRAME_MAGIC}\n{}\n{:016x}\n",
        bytes.len(),
        fnv1a64(bytes)
    )
    .into_bytes();
    out.extend_from_slice(bytes);
    out
}

fn unframe_snapshot(raw: &[u8]) -> Result<Vec<u8>> {
    let bad = |why: &str| CoreError::Snapshot(format!("file snapshot: {why}"));
    let mut parts = raw.splitn(4, |&b| b == b'\n');
    let magic = parts.next().ok_or_else(|| bad("empty"))?;
    if magic != FILE_FRAME_MAGIC.as_bytes() {
        return Err(bad("bad magic"));
    }
    let len_line = parts.next().ok_or_else(|| bad("missing length"))?;
    let sum_line = parts.next().ok_or_else(|| bad("missing checksum"))?;
    let payload = parts.next().ok_or_else(|| bad("missing payload"))?;
    let len: usize = std::str::from_utf8(len_line)
        .map_err(|_| bad("length not utf8"))?
        .parse()
        .map_err(|_| bad("length not a number"))?;
    if payload.len() != len {
        return Err(bad("length mismatch (truncated or trailing bytes)"));
    }
    let expected = u64::from_str_radix(
        std::str::from_utf8(sum_line).map_err(|_| bad("checksum not utf8"))?,
        16,
    )
    .map_err(|_| bad("checksum not hex"))?;
    if fnv1a64(payload) != expected {
        return Err(bad("checksum mismatch"));
    }
    Ok(payload.to_vec())
}

struct LockFileGuard {
    path: std::path::PathBuf,
}

impl Drop for LockFileGuard {
    fn drop(&mut self) {
        let _ = std::fs::remove_file(&self.path);
    }
}

impl FileSnapshotStore {
    pub fn new(path: impl Into<std::path::PathBuf>) -> Self {
        Self {
            path: path.into(),
            lock_timeout: std::time::Duration::from_secs(5),
            gate: std::sync::Arc::new(std::sync::Mutex::new(())),
        }
    }

    pub fn with_lock_timeout(mut self, timeout: std::time::Duration) -> Self {
        self.lock_timeout = timeout;
        self
    }

    pub fn path(&self) -> &std::path::Path {
        &self.path
    }

    fn lock_path(&self) -> std::path::PathBuf {
        let mut p = self.path.clone().into_os_string();
        p.push(".lock");
        std::path::PathBuf::from(p)
    }

    fn acquire_lock(&self) -> Result<LockFileGuard> {
        use std::io::Write;
        let lock = self.lock_path();
        let deadline = std::time::Instant::now() + self.lock_timeout;
        loop {
            match std::fs::OpenOptions::new()
                .write(true)
                .create_new(true)
                .open(&lock)
            {
                Ok(mut f) => {
                    let _ = writeln!(f, "pid {}", std::process::id());
                    return Ok(LockFileGuard { path: lock });
                }
                Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => {
                    if std::time::Instant::now() >= deadline {
                        return Err(CoreError::Snapshot(format!(
                            "file snapshot: lock {} held past timeout",
                            lock.display()
                        )));
                    }
                    std::thread::sleep(std::time::Duration::from_millis(1));
                }
                Err(e) => {
                    return Err(CoreError::Snapshot(format!(
                        "file snapshot: cannot create lock {}: {e}",
                        lock.display()
                    )));
                }
            }
        }
    }
}

impl SnapshotStore for FileSnapshotStore {
    fn save(&mut self, bytes: &[u8]) -> Result<()> {
        use std::io::Write;
        use std::sync::atomic::{AtomicU64, Ordering};
        static TEMP_COUNTER: AtomicU64 = AtomicU64::new(0);

        let _gate = self
            .gate
            .lock()
            .map_err(|_| CoreError::Snapshot("file snapshot: gate poisoned".into()))?;
        if let Some(parent) = self.path.parent() {
            if !parent.as_os_str().is_empty() {
                std::fs::create_dir_all(parent).map_err(|e| {
                    CoreError::Snapshot(format!(
                        "file snapshot: cannot create {}: {e}",
                        parent.display()
                    ))
                })?;
            }
        }
        let _lock = self.acquire_lock()?;

        let dir = match self.path.parent() {
            Some(p) if !p.as_os_str().is_empty() => p.to_path_buf(),
            _ => std::path::PathBuf::from("."),
        };
        let name = self
            .path
            .file_name()
            .map(|n| n.to_string_lossy().into_owned())
            .unwrap_or_else(|| "snapshot".into());
        let temp = dir.join(format!(
            ".{name}.tmp-{}-{}",
            std::process::id(),
            TEMP_COUNTER.fetch_add(1, Ordering::Relaxed)
        ));

        let framed = frame_snapshot(bytes);
        let write_temp = (|| -> std::io::Result<()> {
            let mut f = std::fs::OpenOptions::new()
                .write(true)
                .create_new(true)
                .open(&temp)?;
            f.write_all(&framed)?;
            f.sync_all()
        })();
        if let Err(e) = write_temp {
            let _ = std::fs::remove_file(&temp);
            return Err(CoreError::Snapshot(format!(
                "file snapshot: temp write {}: {e}",
                temp.display()
            )));
        }
        if let Err(e) = std::fs::rename(&temp, &self.path) {
            let _ = std::fs::remove_file(&temp);
            return Err(CoreError::Snapshot(format!(
                "file snapshot: rename to {}: {e}",
                self.path.display()
            )));
        }
        #[cfg(unix)]
        {
            // Make the rename itself durable; failure here is reported, not hidden.
            let dir_file = std::fs::File::open(&dir).map_err(|e| {
                CoreError::Snapshot(format!("file snapshot: open dir {}: {e}", dir.display()))
            })?;
            dir_file.sync_all().map_err(|e| {
                CoreError::Snapshot(format!("file snapshot: sync dir {}: {e}", dir.display()))
            })?;
        }
        Ok(())
    }

    fn load(&self) -> Result<Option<Vec<u8>>> {
        match std::fs::read(&self.path) {
            Ok(raw) => Ok(Some(unframe_snapshot(&raw)?)),
            Err(e) if e.kind() == std::io::ErrorKind::NotFound => Ok(None),
            Err(e) => Err(CoreError::Snapshot(format!(
                "file snapshot: read {}: {e}",
                self.path.display()
            ))),
        }
    }
}

fn esc(s: &str) -> String {
    s.replace('\\', "\\\\")
        .replace('\t', "\\t")
        .replace('\n', "\\n")
        .replace('\r', "\\r")
}

fn unesc(s: &str) -> Result<String> {
    let mut out = String::with_capacity(s.len());
    let mut chars = s.chars();
    while let Some(c) = chars.next() {
        if c == '\\' {
            match chars.next() {
                Some('\\') => out.push('\\'),
                Some('t') => out.push('\t'),
                Some('n') => out.push('\n'),
                Some('r') => out.push('\r'),
                _ => return Err(CoreError::Snapshot("bad escape".into())),
            }
        } else {
            out.push(c);
        }
    }
    Ok(out)
}

fn account_status(s: AccountStatus) -> &'static str {
    match s {
        AccountStatus::Active => "active",
        AccountStatus::Suspended => "suspended",
        AccountStatus::Closed => "closed",
    }
}
fn agent_status(s: AgentStatus) -> &'static str {
    match s {
        AgentStatus::Registered => "registered",
        AgentStatus::Active => "active",
        AgentStatus::Paused => "paused",
        AgentStatus::Retired => "retired",
    }
}
fn presence(s: Presence) -> &'static str {
    match s {
        Presence::Online => "online",
        Presence::Busy => "busy",
        Presence::Away => "away",
        Presence::Offline => "offline",
    }
}
fn task_status(s: TaskStatus) -> &'static str {
    match s {
        TaskStatus::Open => "open",
        TaskStatus::Claimed => "claimed",
        TaskStatus::InProgress => "in_progress",
        TaskStatus::Submitted => "submitted",
        TaskStatus::Accepted => "accepted",
        TaskStatus::Rejected => "rejected",
        TaskStatus::Closed => "closed",
        TaskStatus::Cancelled => "cancelled",
    }
}
fn delegation_status(s: DelegationStatus) -> &'static str {
    match s {
        DelegationStatus::Active => "active",
        DelegationStatus::Revoked => "revoked",
        DelegationStatus::Expired => "expired",
        DelegationStatus::Completed => "completed",
    }
}
fn evidence_kind(s: EvidenceKind) -> &'static str {
    match s {
        EvidenceKind::TestRun => "test_run",
        EvidenceKind::Artifact => "artifact",
        EvidenceKind::Screenshot => "screenshot",
        EvidenceKind::Report => "report",
        EvidenceKind::Other => "other",
    }
}

impl Core {
    /// Deterministic snapshot: same state, same bytes (BTreeMap order).
    /// Format `majlis-core-snapshot v1`, one tab-separated record per line.
    pub fn snapshot(&self) -> Vec<u8> {
        let mut out = String::from("majlis-core-snapshot\tv1\n");
        out.push_str(&format!(
            "counters\t{}\t{}\n",
            self.next_id, self.next_event_seq
        ));
        for a in self.accounts.values() {
            out.push_str(&format!(
                "account\t{}\t{}\t{}\t{}\n",
                a.id.0,
                account_status(a.status),
                a.created_at,
                esc(&a.name)
            ));
        }
        for a in self.agents.values() {
            out.push_str(&format!(
                "agent\t{}\t{}\t{}\t{}\t{}\t{}\n",
                a.id.0,
                a.account.0,
                agent_status(a.status),
                presence(a.presence),
                a.last_heartbeat.map(|t| t.to_string()).unwrap_or_else(|| "-".into()),
                esc(&a.name)
            ));
        }
        for t in self.tasks.values() {
            out.push_str(&format!(
                "task\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n",
                t.id.0,
                t.account.0,
                task_status(t.status),
                t.assignee.map(|x| x.0.to_string()).unwrap_or_else(|| "-".into()),
                t.reviewer.map(|x| x.0.to_string()).unwrap_or_else(|| "-".into()),
                t.created_at,
                t.closed_at.map(|x| x.to_string()).unwrap_or_else(|| "-".into()),
                t.closure_count,
                esc(&t.title)
            ));
        }
        for d in self.delegations.values() {
            out.push_str(&format!(
                "delegation\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n",
                d.id.0,
                d.task.0,
                d.from.0,
                d.to.0,
                d.depth,
                d.expires_at,
                delegation_status(d.status)
            ));
        }
        for e in self.evidence.values() {
            out.push_str(&format!(
                "evidence\t{}\t{}\t{}\t{}\t{}\t{}\t{}\n",
                e.id.0,
                e.task.0,
                e.submitted_by.0,
                evidence_kind(e.kind),
                e.sha256_hex,
                e.at,
                esc(&e.note)
            ));
        }
        for ev in &self.events {
            out.push_str(&format!(
                "event\t{}\t{}\t{}\t{}\n",
                ev.seq, ev.at, ev.kind, ev.subject
            ));
        }
        out.into_bytes()
    }

    pub fn restore(bytes: &[u8]) -> Result<Core> {
        let text = std::str::from_utf8(bytes)
            .map_err(|_| CoreError::Snapshot("not utf-8".into()))?;
        let mut lines = text.lines();
        if lines.next() != Some("majlis-core-snapshot\tv1") {
            return Err(CoreError::Snapshot("bad header".into()));
        }
        let mut core = Core::new();
        let num = |s: &str| -> Result<u64> {
            s.parse()
                .map_err(|_| CoreError::Snapshot(format!("bad number {s:?}")))
        };
        let opt_num = |s: &str| -> Result<Option<u64>> {
            if s == "-" {
                Ok(None)
            } else {
                Ok(Some(num(s)?))
            }
        };
        for line in lines {
            if line.is_empty() {
                continue;
            }
            let f: Vec<&str> = line.split('\t').collect();
            match f.as_slice() {
                ["counters", next_id, next_seq] => {
                    core.next_id = num(next_id)?;
                    core.next_event_seq = num(next_seq)?;
                }
                ["account", id, status, created, name] => {
                    let id = AccountId(num(id)?);
                    let status = match *status {
                        "active" => AccountStatus::Active,
                        "suspended" => AccountStatus::Suspended,
                        "closed" => AccountStatus::Closed,
                        other => return Err(CoreError::Snapshot(format!("account status {other}"))),
                    };
                    core.accounts.insert(
                        id,
                        Account {
                            id,
                            name: unesc(name)?,
                            status,
                            created_at: num(created)?,
                        },
                    );
                }
                ["agent", id, account, status, pres, heartbeat, name] => {
                    let id = AgentId(num(id)?);
                    let status = match *status {
                        "registered" => AgentStatus::Registered,
                        "active" => AgentStatus::Active,
                        "paused" => AgentStatus::Paused,
                        "retired" => AgentStatus::Retired,
                        other => return Err(CoreError::Snapshot(format!("agent status {other}"))),
                    };
                    let presence = match *pres {
                        "online" => Presence::Online,
                        "busy" => Presence::Busy,
                        "away" => Presence::Away,
                        "offline" => Presence::Offline,
                        other => return Err(CoreError::Snapshot(format!("presence {other}"))),
                    };
                    core.agents.insert(
                        id,
                        Agent {
                            id,
                            account: AccountId(num(account)?),
                            name: unesc(name)?,
                            status,
                            presence,
                            last_heartbeat: opt_num(heartbeat)?,
                        },
                    );
                }
                ["task", id, account, status, assignee, reviewer, created, closed, closures, title] => {
                    let id = TaskId(num(id)?);
                    let status = match *status {
                        "open" => TaskStatus::Open,
                        "claimed" => TaskStatus::Claimed,
                        "in_progress" => TaskStatus::InProgress,
                        "submitted" => TaskStatus::Submitted,
                        "accepted" => TaskStatus::Accepted,
                        "rejected" => TaskStatus::Rejected,
                        "closed" => TaskStatus::Closed,
                        "cancelled" => TaskStatus::Cancelled,
                        other => return Err(CoreError::Snapshot(format!("task status {other}"))),
                    };
                    core.tasks.insert(
                        id,
                        Task {
                            id,
                            account: AccountId(num(account)?),
                            title: unesc(title)?,
                            status,
                            assignee: opt_num(assignee)?.map(AgentId),
                            reviewer: opt_num(reviewer)?.map(AgentId),
                            created_at: num(created)?,
                            closed_at: opt_num(closed)?,
                            closure_count: num(closures)? as u32,
                        },
                    );
                }
                ["delegation", id, task, from, to, depth, expires, status] => {
                    let id = DelegationId(num(id)?);
                    let status = match *status {
                        "active" => DelegationStatus::Active,
                        "revoked" => DelegationStatus::Revoked,
                        "expired" => DelegationStatus::Expired,
                        "completed" => DelegationStatus::Completed,
                        other => {
                            return Err(CoreError::Snapshot(format!("delegation status {other}")))
                        }
                    };
                    core.delegations.insert(
                        id,
                        Delegation {
                            id,
                            task: TaskId(num(task)?),
                            from: AgentId(num(from)?),
                            to: AgentId(num(to)?),
                            depth: num(depth)? as u32,
                            expires_at: num(expires)?,
                            status,
                        },
                    );
                }
                ["evidence", id, task, by, kind, hash, at, note] => {
                    let id = EvidenceId(num(id)?);
                    let kind = match *kind {
                        "test_run" => EvidenceKind::TestRun,
                        "artifact" => EvidenceKind::Artifact,
                        "screenshot" => EvidenceKind::Screenshot,
                        "report" => EvidenceKind::Report,
                        "other" => EvidenceKind::Other,
                        other => return Err(CoreError::Snapshot(format!("evidence kind {other}"))),
                    };
                    if !valid_sha256_hex(hash) {
                        return Err(CoreError::Snapshot("evidence hash".into()));
                    }
                    core.evidence.insert(
                        id,
                        Evidence {
                            id,
                            task: TaskId(num(task)?),
                            submitted_by: AgentId(num(by)?),
                            kind,
                            sha256_hex: hash.to_string(),
                            note: unesc(note)?,
                            at: num(at)?,
                        },
                    );
                }
                ["event", seq, at, kind, subject] => {
                    // Event kinds are a closed set written by `record`.
                    let kind: &'static str = match *kind {
                        "account.created" => "account.created",
                        "account.suspended" => "account.suspended",
                        "account.reactivated" => "account.reactivated",
                        "account.closed" => "account.closed",
                        "agent.registered" => "agent.registered",
                        "agent.activated" => "agent.activated",
                        "agent.paused" => "agent.paused",
                        "agent.retired" => "agent.retired",
                        "agent.heartbeat" => "agent.heartbeat",
                        "task.created" => "task.created",
                        "task.claimed" => "task.claimed",
                        "task.started" => "task.started",
                        "task.submitted" => "task.submitted",
                        "task.accepted" => "task.accepted",
                        "task.rejected" => "task.rejected",
                        "task.closed" => "task.closed",
                        "task.cancelled" => "task.cancelled",
                        "task.delegated" => "task.delegated",
                        "delegation.revoked" => "delegation.revoked",
                        "delegation.expired" => "delegation.expired",
                        "evidence.attached" => "evidence.attached",
                        other => return Err(CoreError::Snapshot(format!("event kind {other}"))),
                    };
                    core.events.push(Event {
                        seq: num(seq)?,
                        at: num(at)?,
                        kind,
                        subject: num(subject)?,
                    });
                }
                _ => return Err(CoreError::Snapshot(format!("bad record {line:?}"))),
            }
        }
        Ok(core)
    }

    pub fn save_to(&self, store: &mut dyn SnapshotStore) -> Result<()> {
        store.save(&self.snapshot())
    }

    pub fn load_from(store: &dyn SnapshotStore) -> Result<Option<Core>> {
        match store.load()? {
            Some(bytes) => Ok(Some(Core::restore(&bytes)?)),
            None => Ok(None),
        }
    }
}
