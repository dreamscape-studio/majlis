use majlis_core::*;

const HASH_A: &str = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
const HASH_B: &str = "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef";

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
    let t = c.create_task(acc, "I-01 core", Some(reviewer), 3).unwrap();
    c.claim_task(t, exec, 4).unwrap();
    c.start_task(t, exec, 5).unwrap();
    t
}

#[test]
fn full_lifecycle_closes_exactly_once() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    c.attach_evidence(t, exec, EvidenceKind::TestRun, HASH_A, "cargo test", 6)
        .unwrap();
    c.submit_task(t, exec, 7).unwrap();
    c.accept_task(t, reviewer, 8).unwrap();
    c.close_task(t, 9).unwrap();
    assert_eq!(c.task(t).unwrap().status, TaskStatus::Closed);
    assert_eq!(c.task(t).unwrap().closure_count, 1);
    // No-double-closure: second close and cancel-after-close both refuse.
    assert_eq!(c.close_task(t, 10), Err(CoreError::AlreadyClosed));
    assert_eq!(c.cancel_task(t, 10), Err(CoreError::AlreadyClosed));
    assert_eq!(c.task(t).unwrap().closure_count, 1);
}

#[test]
fn submission_is_evidence_gated() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    assert_eq!(c.submit_task(t, exec, 6), Err(CoreError::EvidenceRequired));
    assert_eq!(c.task(t).unwrap().status, TaskStatus::InProgress);
}

#[test]
fn evidence_hash_shape_and_duplicates_checked() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    assert_eq!(
        c.attach_evidence(t, exec, EvidenceKind::Artifact, "xyz", "", 6),
        Err(CoreError::InvalidEvidenceHash)
    );
    // Uppercase hex is not the canonical form.
    assert_eq!(
        c.attach_evidence(t, exec, EvidenceKind::Artifact, &HASH_A.to_uppercase(), "", 6),
        Err(CoreError::InvalidEvidenceHash)
    );
    c.attach_evidence(t, exec, EvidenceKind::Artifact, HASH_A, "", 6)
        .unwrap();
    assert_eq!(
        c.attach_evidence(t, exec, EvidenceKind::Artifact, HASH_A, "again", 7),
        Err(CoreError::DuplicateEvidenceHash)
    );
    c.attach_evidence(t, exec, EvidenceKind::Report, HASH_B, "", 7)
        .unwrap();
    assert_eq!(c.evidence_for(t).len(), 2);
}

#[test]
fn executor_cannot_review_own_work() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    c.attach_evidence(t, exec, EvidenceKind::TestRun, HASH_A, "", 6)
        .unwrap();
    c.submit_task(t, exec, 7).unwrap();
    assert!(c.accept_task(t, exec, 8).is_err());
    assert_eq!(c.task(t).unwrap().status, TaskStatus::Submitted);
    // A third agent who is not the named reviewer also cannot judge.
    let other = c.register_agent(acc, "Muse 3", 8).unwrap();
    c.activate_agent(other, 8).unwrap();
    assert_eq!(c.accept_task(t, other, 9), Err(CoreError::NotAssignee));
    c.reject_task(t, reviewer, 9).unwrap();
    // Rejected work can restart and resubmit.
    c.start_task(t, exec, 10).unwrap();
    c.submit_task(t, exec, 11).unwrap();
    c.accept_task(t, reviewer, 12).unwrap();
}

#[test]
fn presence_goes_stale_without_heartbeat() {
    let (mut c, _acc, exec, _r) = studio();
    assert_eq!(c.agent(exec).unwrap().presence_at(100, 15), Presence::Offline);
    c.heartbeat(exec, Presence::Busy, 100).unwrap();
    assert_eq!(c.agent(exec).unwrap().presence_at(110, 15), Presence::Busy);
    assert_eq!(c.agent(exec).unwrap().presence_at(116, 15), Presence::Offline);
}

#[test]
fn delegation_moves_assignee_and_revoke_returns_it() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    let d = c.delegate(t, exec, reviewer, 50, 6).unwrap();
    assert_eq!(c.task(t).unwrap().assignee, Some(reviewer));
    assert_eq!(c.delegation(d).unwrap().depth, 1);
    c.revoke_delegation(d, 7).unwrap();
    assert_eq!(c.task(t).unwrap().assignee, Some(exec));
    assert_eq!(c.delegation(d).unwrap().status, DelegationStatus::Revoked);
}

#[test]
fn delegation_depth_is_capped_and_self_delegation_refused() {
    let (mut c, acc, exec, reviewer) = studio();
    let third = c.register_agent(acc, "Muse 3", 2).unwrap();
    c.activate_agent(third, 2).unwrap();
    let fourth = c.register_agent(acc, "Muse 4", 2).unwrap();
    c.activate_agent(fourth, 2).unwrap();
    let fifth = c.register_agent(acc, "Muse 5", 2).unwrap();
    c.activate_agent(fifth, 2).unwrap();
    let t = claimed(&mut c, acc, exec, reviewer);
    assert_eq!(
        c.delegate(t, exec, exec, 50, 6),
        Err(CoreError::SelfDelegation)
    );
    c.delegate(t, exec, reviewer, 50, 6).unwrap();
    c.delegate(t, reviewer, third, 50, 7).unwrap();
    c.delegate(t, third, fourth, 50, 8).unwrap();
    assert_eq!(
        c.delegate(t, fourth, fifth, 50, 9),
        Err(CoreError::DelegationTooDeep {
            max: MAX_DELEGATION_DEPTH
        })
    );
}

#[test]
fn expired_delegation_returns_task() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    assert_eq!(
        c.delegate(t, exec, reviewer, 6, 6),
        Err(CoreError::DelegationExpired)
    );
    let d = c.delegate(t, exec, reviewer, 20, 6).unwrap();
    assert_eq!(c.expire_delegations(19), 0);
    assert_eq!(c.expire_delegations(20), 1);
    assert_eq!(c.delegation(d).unwrap().status, DelegationStatus::Expired);
    assert_eq!(c.task(t).unwrap().assignee, Some(exec));
}

#[test]
fn account_closure_refuses_open_work_and_double_close() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    assert_eq!(c.close_account(acc, 6), Err(CoreError::OpenWorkRemains));
    c.cancel_task(t, 7).unwrap();
    // Agents must retire before the account can close.
    assert_eq!(c.close_account(acc, 8), Err(CoreError::OpenWorkRemains));
    c.retire_agent(exec, 9).unwrap();
    c.retire_agent(reviewer, 9).unwrap();
    c.close_account(acc, 10).unwrap();
    assert_eq!(c.close_account(acc, 11), Err(CoreError::AlreadyClosed));
}

#[test]
fn suspended_account_blocks_new_agents_and_tasks() {
    let (mut c, acc, _exec, _r) = studio();
    c.suspend_account(acc, 5).unwrap();
    assert_eq!(
        c.register_agent(acc, "Late", 6),
        Err(CoreError::AccountNotActive)
    );
    assert_eq!(
        c.create_task(acc, "Late task", None, 6),
        Err(CoreError::AccountNotActive)
    );
    c.reactivate_account(acc, 7).unwrap();
    assert!(c.create_task(acc, "Back", None, 8).is_ok());
}

#[test]
fn retired_agent_is_terminal_and_offline() {
    let (mut c, _acc, exec, _r) = studio();
    c.heartbeat(exec, Presence::Online, 5).unwrap();
    c.retire_agent(exec, 6).unwrap();
    assert_eq!(c.agent(exec).unwrap().presence_at(6, 100), Presence::Offline);
    assert_eq!(c.heartbeat(exec, Presence::Online, 7), Err(CoreError::AgentRetired));
    assert_eq!(c.activate_agent(exec, 7), Err(CoreError::AgentRetired));
    assert_eq!(c.retire_agent(exec, 7), Err(CoreError::AlreadyClosed));
}

#[test]
fn retire_refused_with_open_work() {
    let (mut c, acc, exec, reviewer) = studio();
    let _t = claimed(&mut c, acc, exec, reviewer);
    assert_eq!(c.retire_agent(exec, 6), Err(CoreError::OpenWorkRemains));
}

#[test]
fn only_assignee_starts_and_submits() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = c.create_task(acc, "x", Some(reviewer), 3).unwrap();
    c.claim_task(t, exec, 4).unwrap();
    assert_eq!(c.start_task(t, reviewer, 5), Err(CoreError::NotAssignee));
    c.start_task(t, exec, 5).unwrap();
    c.attach_evidence(t, exec, EvidenceKind::TestRun, HASH_A, "", 6)
        .unwrap();
    assert_eq!(c.submit_task(t, reviewer, 7), Err(CoreError::NotAssignee));
}

#[test]
fn failed_mutations_append_no_events() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    let before = c.events().len();
    let _ = c.submit_task(t, exec, 6);
    let _ = c.close_task(t, 6);
    let _ = c.delegate(t, exec, exec, 50, 6);
    assert_eq!(c.events().len(), before);
    // Event sequence is monotonic from 1.
    for (i, e) in c.events().iter().enumerate() {
        assert_eq!(e.seq, i as u64 + 1);
    }
}

#[test]
fn snapshot_roundtrip_is_byte_identical_and_state_equal() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    c.heartbeat(exec, Presence::Online, 6).unwrap();
    let d = c.delegate(t, exec, reviewer, 50, 7).unwrap();
    c.attach_evidence(t, reviewer, EvidenceKind::TestRun, HASH_B, "tab\tand\nnewline \\", 8)
        .unwrap();
    let bytes = c.snapshot();
    let restored = Core::restore(&bytes).unwrap();
    assert_eq!(restored.snapshot(), bytes);
    assert_eq!(restored.task(t).unwrap().assignee, Some(reviewer));
    assert_eq!(restored.delegation(d).unwrap().status, DelegationStatus::Active);
    assert_eq!(restored.evidence_for(t)[0].note, "tab\tand\nnewline \\");
    assert_eq!(restored.events().len(), c.events().len());
}

#[test]
fn snapshot_store_roundtrip_and_empty_store() {
    let (mut c, acc, exec, reviewer) = studio();
    let _t = claimed(&mut c, acc, exec, reviewer);
    let mut store = InMemoryStore::default();
    assert!(Core::load_from(&store).unwrap().is_none());
    c.save_to(&mut store).unwrap();
    let loaded = Core::load_from(&store).unwrap().unwrap();
    assert_eq!(loaded.snapshot(), c.snapshot());
}

#[test]
fn restore_rejects_garbage() {
    assert!(Core::restore(b"hello").is_err());
    assert!(Core::restore(b"majlis-core-snapshot\tv2\n").is_err());
    assert!(Core::restore(b"majlis-core-snapshot\tv1\nbogus\t1\n").is_err());
    assert!(Core::restore(&[0xff, 0xfe]).is_err());
}

#[test]
fn ids_stay_unique_after_restore() {
    let (mut c, acc, _exec, _r) = studio();
    let bytes = c.snapshot();
    let mut restored = Core::restore(&bytes).unwrap();
    let a = restored.create_task(acc, "after restore", None, 9).unwrap();
    let b = c.create_task(acc, "original", None, 9).unwrap();
    assert_eq!(a, b); // same counter state -> same next id, no collision with existing
    assert!(restored.task(a).is_some());
}

#[test]
fn empty_names_refused() {
    let mut c = Core::new();
    assert_eq!(c.create_account("  ", 1), Err(CoreError::EmptyName));
    let (mut c, acc, _e, _r) = studio();
    assert_eq!(c.register_agent(acc, "", 3), Err(CoreError::EmptyName));
    assert_eq!(c.create_task(acc, " ", None, 3), Err(CoreError::EmptyName));
}

#[test]
fn close_requires_acceptance_first() {
    let (mut c, acc, exec, reviewer) = studio();
    let t = claimed(&mut c, acc, exec, reviewer);
    assert!(c.close_task(t, 6).is_err());
    c.attach_evidence(t, exec, EvidenceKind::TestRun, HASH_A, "", 6)
        .unwrap();
    c.submit_task(t, exec, 7).unwrap();
    assert!(c.close_task(t, 8).is_err()); // submitted is not accepted
    c.accept_task(t, reviewer, 9).unwrap();
    c.close_task(t, 10).unwrap();
}
