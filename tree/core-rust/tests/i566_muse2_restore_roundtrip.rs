//! I-566 (Muse 2, reviewer Muse 10): snapshot -> restore -> snapshot
//! stability. Tests only; no signing, no production wiring, no change to
//! `src/lib.rs`. Existing coverage (I01 tests-core) has one rich roundtrip,
//! one store roundtrip, garbage rejection and id uniqueness after restore;
//! this file adds cycle idempotence, every status/kind, escape/unicode
//! fidelity, counter/event continuation, behavioural equivalence of the
//! restored core, determinism, scale, and store overwrite/file paths.

use majlis_core::*;

const HASH_A: &str = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const HASH_B: &str = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";
const HASH_C: &str = "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff";
const HASH_D: &str = "1111111111111111111111111111111111111111111111111111111111111111";
const HASH_E: &str = "2222222222222222222222222222222222222222222222222222222222222222";

fn studio() -> (Core, AccountId, AgentId, AgentId) {
    let mut c = Core::new();
    let acc = c.create_account("DreamScape", 1).unwrap();
    let exec = c.register_agent(acc, "Muse 2", 1).unwrap();
    let reviewer = c.register_agent(acc, "Muse 10", 1).unwrap();
    c.activate_agent(exec, 2).unwrap();
    c.activate_agent(reviewer, 2).unwrap();
    (c, acc, exec, reviewer)
}

fn claimed(c: &mut Core, acc: AccountId, exec: AgentId, reviewer: AgentId) -> TaskId {
    let t = c.create_task(acc, "roundtrip", Some(reviewer), 3).unwrap();
    c.claim_task(t, exec, 4).unwrap();
    c.start_task(t, exec, 5).unwrap();
    t
}

/// One full cycle must be a fixed point, byte for byte.
fn assert_fixed_point(c: &Core) -> Core {
    let bytes = c.snapshot();
    let restored = Core::restore(&bytes).unwrap();
    assert_eq!(restored.snapshot(), bytes, "snapshot->restore->snapshot drifted");
    assert_eq!(restored.events(), c.events(), "event log drifted");
    restored
}

#[test]
fn empty_core_snapshot_is_exact_and_fixed_point() {
    let c = Core::new();
    assert_eq!(
        c.snapshot(),
        b"majlis-core-snapshot\tv1\ncounters\t1\t1\n".to_vec()
    );
    let restored = assert_fixed_point(&c);
    assert!(restored.events().is_empty());
}

#[test]
fn triple_cycle_is_idempotent_on_rich_state() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    c.heartbeat(exec, Presence::Busy, 6).unwrap();
    let d = c.delegate(t, exec, reviewer, 500, 7).unwrap();
    c.attach_evidence(t, reviewer, EvidenceKind::TestRun, HASH_A, "18/18", 8)
        .unwrap();
    let bytes = c.snapshot();
    let mut cur = c;
    for cycle in 0..3 {
        cur = Core::restore(&cur.snapshot()).unwrap();
        assert_eq!(cur.snapshot(), bytes, "cycle {cycle} drifted");
        assert_eq!(cur.delegation(d).unwrap().status, DelegationStatus::Active);
        assert_eq!(cur.task(t).unwrap().assignee, Some(reviewer));
    }
}

#[test]
fn snapshot_is_deterministic_and_does_not_mutate() {
    let (mut c, acc, exec, reviewer) = studio();
    let _t = claimed(&mut c, acc, exec, reviewer);
    let events_before = c.events().len();
    let first = c.snapshot();
    let second = c.snapshot();
    assert_eq!(first, second);
    assert_eq!(c.events().len(), events_before, "snapshot appended an event");
    // Same operations on a fresh core produce identical bytes.
    let (mut c2, acc2, exec2, reviewer2) = studio();
    let _t2 = claimed(&mut c2, acc2, exec2, reviewer2);
    assert_eq!(c2.snapshot(), first);
}

#[test]
fn every_task_status_roundtrips() {
    let (mut c, acc, exec, reviewer) = studio();
    let open = c.create_task(acc, "open", None, 3).unwrap();
    let claimed_t = c.create_task(acc, "claimed", Some(reviewer), 3).unwrap();
    c.claim_task(claimed_t, exec, 4).unwrap();
    let progress = claimed(&mut c, acc, exec, reviewer);
    let submitted = claimed(&mut c, acc, exec, reviewer);
    c.attach_evidence(submitted, exec, EvidenceKind::Report, HASH_A, "", 6)
        .unwrap();
    c.submit_task(submitted, exec, 7).unwrap();
    let accepted = claimed(&mut c, acc, exec, reviewer);
    c.attach_evidence(accepted, exec, EvidenceKind::Report, HASH_B, "", 6)
        .unwrap();
    c.submit_task(accepted, exec, 7).unwrap();
    c.accept_task(accepted, reviewer, 8).unwrap();
    let rejected = claimed(&mut c, acc, exec, reviewer);
    c.attach_evidence(rejected, exec, EvidenceKind::Report, HASH_C, "", 6)
        .unwrap();
    c.submit_task(rejected, exec, 7).unwrap();
    c.reject_task(rejected, reviewer, 8).unwrap();
    let closed = claimed(&mut c, acc, exec, reviewer);
    c.attach_evidence(closed, exec, EvidenceKind::Report, HASH_D, "", 6)
        .unwrap();
    c.submit_task(closed, exec, 7).unwrap();
    c.accept_task(closed, reviewer, 8).unwrap();
    c.close_task(closed, 9).unwrap();
    let cancelled = c.create_task(acc, "cancelled", None, 3).unwrap();
    c.cancel_task(cancelled, 4).unwrap();

    let r = assert_fixed_point(&c);
    for (id, status) in [
        (open, TaskStatus::Open),
        (claimed_t, TaskStatus::Claimed),
        (progress, TaskStatus::InProgress),
        (submitted, TaskStatus::Submitted),
        (accepted, TaskStatus::Accepted),
        (rejected, TaskStatus::Rejected),
        (closed, TaskStatus::Closed),
        (cancelled, TaskStatus::Cancelled),
    ] {
        assert_eq!(r.task(id).unwrap().status, status, "task {id}");
        assert_eq!(r.task(id), c.task(id), "task {id} fields drifted");
    }
    assert_eq!(r.task(closed).unwrap().closure_count, 1);
    assert_eq!(r.task(closed).unwrap().closed_at, Some(9));
    assert_eq!(r.task(open).unwrap().assignee, None);
    assert_eq!(r.task(open).unwrap().reviewer, None);
    assert_eq!(r.task(open).unwrap().closed_at, None);
}

#[test]
fn account_and_agent_statuses_and_presence_roundtrip() {
    let (mut c, acc, exec, reviewer) = studio();
    let suspended = c.create_account("paused-tenant", 2).unwrap();
    c.suspend_account(suspended, 3).unwrap();
    let registered = c.register_agent(acc, "Muse 3", 3).unwrap();
    let paused = c.register_agent(acc, "Muse 4", 3).unwrap();
    c.activate_agent(paused, 4).unwrap();
    c.pause_agent(paused, 5).unwrap();
    let retired = c.register_agent(acc, "Muse 5", 3).unwrap();
    c.activate_agent(retired, 4).unwrap();
    c.heartbeat(retired, Presence::Online, 5).unwrap();
    c.retire_agent(retired, 6).unwrap();
    c.heartbeat(exec, Presence::Away, 7).unwrap();
    // reviewer never heartbeats: presence Offline, last_heartbeat None.

    let r = assert_fixed_point(&c);
    assert_eq!(r.account(acc).unwrap().status, AccountStatus::Active);
    assert_eq!(r.account(suspended).unwrap().status, AccountStatus::Suspended);
    assert_eq!(r.agent(registered).unwrap().status, AgentStatus::Registered);
    assert_eq!(r.agent(paused).unwrap().status, AgentStatus::Paused);
    assert_eq!(r.agent(retired).unwrap().status, AgentStatus::Retired);
    assert_eq!(r.agent(exec).unwrap().presence, Presence::Away);
    assert_eq!(r.agent(exec).unwrap().last_heartbeat, Some(7));
    assert_eq!(r.agent(reviewer).unwrap().presence, Presence::Offline);
    assert_eq!(r.agent(reviewer).unwrap().last_heartbeat, None);
    for id in [exec, reviewer, registered, paused, retired] {
        assert_eq!(r.agent(id), c.agent(id), "agent {id} drifted");
    }
}

#[test]
fn closed_account_roundtrips() {
    let mut c = Core::new();
    let acc = c.create_account("done", 1).unwrap();
    let a = c.register_agent(acc, "Muse 2", 1).unwrap();
    c.retire_agent(a, 2).unwrap();
    c.close_account(acc, 3).unwrap();
    let r = assert_fixed_point(&c);
    assert_eq!(r.account(acc).unwrap().status, AccountStatus::Closed);
    assert_eq!(r.account(acc), c.account(acc));
}

#[test]
fn every_delegation_status_roundtrips() {
    let (mut c, acc, exec, reviewer) = studio();
    let third = c.register_agent(acc, "Muse 3", 2).unwrap();
    c.activate_agent(third, 2).unwrap();

    let t_active = claimed(&mut c, acc, exec, reviewer);
    let d_active = c.delegate(t_active, exec, reviewer, 900, 6).unwrap();

    let t_revoked = claimed(&mut c, acc, exec, reviewer);
    let d_revoked = c.delegate(t_revoked, exec, reviewer, 900, 6).unwrap();
    c.revoke_delegation(d_revoked, 7).unwrap();

    let t_expired = claimed(&mut c, acc, exec, reviewer);
    let d_expired = c.delegate(t_expired, exec, reviewer, 20, 6).unwrap();
    assert_eq!(c.expire_delegations(20), 1);

    // Completed: delegation still active when its task closes.
    let t_done = claimed(&mut c, acc, exec, reviewer);
    let d_done = c.delegate(t_done, exec, third, 900, 6).unwrap();
    c.attach_evidence(t_done, third, EvidenceKind::TestRun, HASH_A, "", 7)
        .unwrap();
    c.submit_task(t_done, third, 8).unwrap();
    c.accept_task(t_done, reviewer, 9).unwrap();
    c.close_task(t_done, 10).unwrap();

    let r = assert_fixed_point(&c);
    for (id, status) in [
        (d_active, DelegationStatus::Active),
        (d_revoked, DelegationStatus::Revoked),
        (d_expired, DelegationStatus::Expired),
        (d_done, DelegationStatus::Completed),
    ] {
        assert_eq!(r.delegation(id).unwrap().status, status, "delegation {id}");
        assert_eq!(r.delegation(id), c.delegation(id));
    }
    assert_eq!(r.delegation(d_active).unwrap().depth, 1);
    assert_eq!(r.delegation(d_active).unwrap().expires_at, 900);
}

#[test]
fn every_evidence_kind_and_note_fidelity_roundtrips() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    let kinds = [
        (EvidenceKind::TestRun, HASH_A, "tab\tnewline\ncr\rbackslash\\"),
        (EvidenceKind::Artifact, HASH_B, "  leading and trailing  "),
        (EvidenceKind::Screenshot, HASH_C, "عربي RTL مع Muse 2"),
        (EvidenceKind::Report, HASH_D, ""),
        (EvidenceKind::Other, HASH_E, "literal \\t and \\n stay literal"),
    ];
    for (kind, hash, note) in kinds {
        c.attach_evidence(t, exec, kind, hash, note, 6).unwrap();
    }
    let r = assert_fixed_point(&c);
    let before: Vec<&Evidence> = c.evidence_for(t);
    let after: Vec<&Evidence> = r.evidence_for(t);
    assert_eq!(after.len(), 5);
    for (b, a) in before.iter().zip(after.iter()) {
        assert_eq!(a, b, "evidence {} drifted", b.id);
    }
}

#[test]
fn unicode_and_escape_heavy_names_and_titles_roundtrip() {
    let mut c = Core::new();
    let acc = c.create_account("حساب\tالرئيسي\n", 1).unwrap();
    let a = c.register_agent(acc, "وكيل \\ تجريبي", 1).unwrap();
    c.activate_agent(a, 2).unwrap();
    let t = c
        .create_task(acc, "عنوان\r\nمختلط\tبفواصل \\ وعربي", None, 3)
        .unwrap();
    let r = assert_fixed_point(&c);
    assert_eq!(r.account(acc).unwrap().name, "حساب\tالرئيسي\n");
    assert_eq!(r.agent(a).unwrap().name, "وكيل \\ تجريبي");
    assert_eq!(r.task(t).unwrap().title, "عنوان\r\nمختلط\tبفواصل \\ وعربي");
}

#[test]
fn counters_continue_after_restore_without_collision() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    c.attach_evidence(t, exec, EvidenceKind::TestRun, HASH_A, "", 6)
        .unwrap();
    let max_existing = [acc.0, exec.0, reviewer.0, t.0].into_iter().max().unwrap();
    let events_before = c.events().len() as u64;

    let mut r = assert_fixed_point(&c);
    let acc2 = r.create_account("second", 10).unwrap();
    let agent2 = r.register_agent(acc2, "Muse 3", 10).unwrap();
    let task2 = r.create_task(acc2, "after restore", None, 10).unwrap();
    for id in [acc2.0, agent2.0, task2.0] {
        assert!(id > max_existing, "restored counter reused id {id}");
    }
    // Event sequence continues, never restarts or duplicates.
    let seqs: Vec<u64> = r.events().iter().map(|e| e.seq).collect();
    assert_eq!(seqs.len() as u64, events_before + 3);
    for (i, seq) in seqs.iter().enumerate() {
        assert_eq!(*seq, i as u64 + 1);
    }
    // The mutated restored core is itself a fixed point.
    assert_fixed_point(&r);
}

#[test]
fn restored_core_behaves_identically_on_refused_operations() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    let suspended = c.create_account("suspended", 2).unwrap();
    c.suspend_account(suspended, 3).unwrap();
    let mut r = assert_fixed_point(&c);
    // Same refusals, same errors, on original and restored alike.
    assert_eq!(c.submit_task(t, exec, 9), Err(CoreError::EvidenceRequired));
    assert_eq!(r.submit_task(t, exec, 9), Err(CoreError::EvidenceRequired));
    assert_eq!(
        c.create_task(suspended, "x", None, 9),
        Err(CoreError::AccountNotActive)
    );
    assert_eq!(
        r.create_task(suspended, "x", None, 9),
        Err(CoreError::AccountNotActive)
    );
    assert_eq!(c.delegate(t, exec, exec, 50, 9), Err(CoreError::SelfDelegation));
    assert_eq!(r.delegate(t, exec, exec, 50, 9), Err(CoreError::SelfDelegation));
    // Refusals appended no events on either side: still identical bytes.
    assert_eq!(r.snapshot(), c.snapshot());
}

#[test]
fn lifecycle_can_finish_on_restored_core_then_roundtrips() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    let mut r = assert_fixed_point(&c);
    r.attach_evidence(t, exec, EvidenceKind::TestRun, HASH_A, "after", 6)
        .unwrap();
    r.submit_task(t, exec, 7).unwrap();
    // Executor still cannot judge own work after restore.
    assert!(r.accept_task(t, exec, 8).is_err());
    r.accept_task(t, reviewer, 8).unwrap();
    r.close_task(t, 9).unwrap();
    assert_eq!(r.close_task(t, 10), Err(CoreError::AlreadyClosed));
    let r2 = assert_fixed_point(&r);
    assert_eq!(r2.task(t).unwrap().status, TaskStatus::Closed);
    assert_eq!(r2.task(t).unwrap().closure_count, 1);
}

#[test]
fn in_memory_store_overwrite_loads_latest_fixed_point() {
    let (mut c, acc, exec, reviewer) = studio();
    let mut store = InMemoryStore::default();
    assert!(Core::load_from(&store).unwrap().is_none());
    c.save_to(&mut store).unwrap();
    let t = claimed(&mut c, acc, exec, reviewer);
    c.save_to(&mut store).unwrap();
    let loaded = Core::load_from(&store).unwrap().unwrap();
    assert_eq!(loaded.snapshot(), c.snapshot());
    assert_eq!(loaded.task(t).unwrap().status, TaskStatus::InProgress);
    assert_fixed_point(&loaded);
}

#[test]
fn file_store_roundtrip_loads_fixed_point_and_missing_is_none() {
    let dir = std::env::temp_dir().join(format!("i566-muse2-{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("snapshot.bin");
    let _ = std::fs::remove_file(&path);
    let mut store = FileSnapshotStore::new(&path);
    assert!(Core::load_from(&store).unwrap().is_none());
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    c.attach_evidence(t, exec, EvidenceKind::Artifact, HASH_A, "file", 6)
        .unwrap();
    c.save_to(&mut store).unwrap();
    let loaded = Core::load_from(&store).unwrap().unwrap();
    assert_eq!(loaded.snapshot(), c.snapshot());
    assert_fixed_point(&loaded);
    // Second save over the same path replaces, still a fixed point.
    c.cancel_task(t, 7).unwrap();
    c.save_to(&mut store).unwrap();
    let loaded2 = Core::load_from(&store).unwrap().unwrap();
    assert_eq!(loaded2.snapshot(), c.snapshot());
    assert_eq!(loaded2.task(t).unwrap().status, TaskStatus::Cancelled);
    let _ = std::fs::remove_dir_all(&dir);
}

#[test]
fn truncated_snapshot_is_rejected_not_partially_restored() {
    let (mut c, acc, exec, reviewer) = studio();
    let _t = claimed(&mut c, acc, exec, reviewer);
    let bytes = c.snapshot();
    // Cut inside the last record line.
    let cut = &bytes[..bytes.len() - 3];
    assert!(Core::restore(cut).is_err());
    // Header only, no counters: either rejected or an empty core; it must
    // never silently resurrect the rich state. (Acceptance itself is a
    // known I-555 gap, not asserted here.)
    if let Ok(empty) = Core::restore(b"majlis-core-snapshot\tv1\n") {
        assert!(empty.events().is_empty());
        assert!(empty.task(_t).is_none());
    }
}

#[test]
fn large_state_roundtrips_byte_identical() {
    let mut c = Core::new();
    let acc = c.create_account("scale", 1).unwrap();
    let reviewer = c.register_agent(acc, "Muse 10", 1).unwrap();
    c.activate_agent(reviewer, 1).unwrap();
    for i in 0..40u64 {
        let agent = c.register_agent(acc, &format!("agent-{i}"), 2).unwrap();
        c.activate_agent(agent, 2).unwrap();
        c.heartbeat(agent, Presence::Online, 3).unwrap();
        let t = c
            .create_task(acc, &format!("task-{i}"), Some(reviewer), 4)
            .unwrap();
        c.claim_task(t, agent, 5).unwrap();
        c.start_task(t, agent, 6).unwrap();
        let hash = format!("{i:064x}");
        c.attach_evidence(t, agent, EvidenceKind::TestRun, &hash, "scale", 7)
            .unwrap();
    }
    let bytes = c.snapshot();
    assert!(bytes.len() > 10_000, "scale snapshot unexpectedly small");
    let r = assert_fixed_point(&c);
    assert_eq!(r.events().len(), c.events().len());
    // Second cycle at scale is still a fixed point.
    assert_eq!(Core::restore(&r.snapshot()).unwrap().snapshot(), bytes);
}

#[test]
fn tick_values_at_extremes_roundtrip() {
    let mut c = Core::new();
    let acc = c.create_account("ticks", u64::MAX - 10).unwrap();
    let a = c.register_agent(acc, "Muse 2", u64::MAX - 9).unwrap();
    c.activate_agent(a, u64::MAX - 8).unwrap();
    c.heartbeat(a, Presence::Busy, u64::MAX - 7).unwrap();
    let t = c.create_task(acc, "late", None, u64::MAX - 6).unwrap();
    c.cancel_task(t, u64::MAX).unwrap();
    let r = assert_fixed_point(&c);
    assert_eq!(r.account(acc).unwrap().created_at, u64::MAX - 10);
    assert_eq!(r.agent(a).unwrap().last_heartbeat, Some(u64::MAX - 7));
    assert_eq!(r.task(t).unwrap().closed_at, Some(u64::MAX));
}
