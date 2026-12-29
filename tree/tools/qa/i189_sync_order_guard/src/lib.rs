//! Fail-closed guard for Lamport-ordered sync events (I-189).
//!
//! Events are ordered by `(lamport, actor)` — Lamport clock first, then the
//! actor identity lexicographically as a deterministic tie-break, so every
//! replica that sees the same events derives the same total order.
//!
//! The guard accepts an event only when it strictly advances that total
//! order. It rejects, leaving its state exactly unchanged (fail closed, not
//! wedged — a later valid event is still accepted):
//! - an actor that was not registered at construction (unknown identity),
//! - an exact repeat of an already-seen `(actor, lamport)` (duplicate),
//! - an event whose order key is behind the last accepted key, including a
//!   same-Lamport event whose actor sorts before the last accepted actor,
//!   and a per-actor Lamport regression.
//!
//! There is deliberately no reset / forget API, so already-seen events can
//! never be silently re-allowed.

use std::cmp::Ordering;
use std::collections::{BTreeMap, BTreeSet};
use std::fmt;

/// Total-order key for one sync event: Lamport clock, then actor identity.
#[derive(Debug, Clone, PartialEq, Eq, Hash)]
pub struct OrderKey {
    pub lamport: u64,
    pub actor: String,
}

impl OrderKey {
    pub fn new(lamport: u64, actor: impl Into<String>) -> Self {
        Self { lamport, actor: actor.into() }
    }
}

impl Ord for OrderKey {
    fn cmp(&self, other: &Self) -> Ordering {
        self.lamport.cmp(&other.lamport).then_with(|| self.actor.cmp(&other.actor))
    }
}
impl PartialOrd for OrderKey {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

/// Why an event (or the guard configuration) was rejected.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum OrderError {
    /// No actors were registered, or an actor identity was empty.
    InvalidIdentity,
    /// The same actor identity was registered twice.
    DuplicateIdentity(String),
    /// Event from an actor that was not registered.
    UnknownIdentity(String),
    /// Exact `(actor, lamport)` already seen.
    Duplicate(OrderKey),
    /// Order key behind the last accepted key (or per-actor regression).
    Backwards { event: OrderKey, last: OrderKey },
    /// Lamport clock cannot advance past `u64::MAX`.
    ClockExhausted,
}

impl fmt::Display for OrderError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Self::InvalidIdentity => write!(f, "invalid (empty) actor identity"),
            Self::DuplicateIdentity(a) => write!(f, "duplicate actor identity: {a}"),
            Self::UnknownIdentity(a) => write!(f, "unknown actor identity: {a}"),
            Self::Duplicate(k) => write!(f, "duplicate event: {}@{}", k.actor, k.lamport),
            Self::Backwards { event, last } => write!(
                f,
                "event {}@{} is behind last accepted {}@{}",
                event.actor, event.lamport, last.actor, last.lamport
            ),
            Self::ClockExhausted => write!(f, "lamport clock exhausted"),
        }
    }
}
impl std::error::Error for OrderError {}

/// Guard over a stream of Lamport-ordered sync events from known actors.
#[derive(Debug, Clone)]
pub struct SyncOrderGuard {
    actors: BTreeSet<String>,
    seen: BTreeSet<OrderKey>,
    last_by_actor: BTreeMap<String, u64>,
    last: Option<OrderKey>,
}

impl SyncOrderGuard {
    /// Register the complete set of known actor identities. Empty set,
    /// empty identities and duplicates are rejected (fail closed: an
    /// unregistered actor can never be admitted later).
    pub fn new<I, S>(actors: I) -> Result<Self, OrderError>
    where
        I: IntoIterator<Item = S>,
        S: Into<String>,
    {
        let mut set = BTreeSet::new();
        for actor in actors {
            let actor = actor.into();
            if actor.trim().is_empty() {
                return Err(OrderError::InvalidIdentity);
            }
            if !set.insert(actor.clone()) {
                return Err(OrderError::DuplicateIdentity(actor));
            }
        }
        if set.is_empty() {
            return Err(OrderError::InvalidIdentity);
        }
        Ok(Self { actors: set, seen: BTreeSet::new(), last_by_actor: BTreeMap::new(), last: None })
    }

    pub fn actors(&self) -> &BTreeSet<String> {
        &self.actors
    }
    pub fn last(&self) -> Option<&OrderKey> {
        self.last.as_ref()
    }
    pub fn seen_count(&self) -> usize {
        self.seen.len()
    }
    pub fn last_lamport_for(&self, actor: &str) -> Option<u64> {
        self.last_by_actor.get(actor).copied()
    }

    /// Deterministic comparison of two event keys (Lamport, then actor).
    pub fn compare(a: &OrderKey, b: &OrderKey) -> Ordering {
        a.cmp(b)
    }

    fn check(&self, key: &OrderKey) -> Result<(), OrderError> {
        if !self.actors.contains(&key.actor) {
            return Err(OrderError::UnknownIdentity(key.actor.clone()));
        }
        if self.seen.contains(key) {
            return Err(OrderError::Duplicate(key.clone()));
        }
        if let Some(last) = &self.last {
            // Strictly advancing total order: anything not after the last
            // accepted key is backwards. This also covers per-actor
            // regression and same-Lamport actors that sort earlier.
            if key <= last {
                return Err(OrderError::Backwards { event: key.clone(), last: last.clone() });
            }
        }
        if let Some(&prev) = self.last_by_actor.get(&key.actor) {
            if key.lamport <= prev {
                // Unreachable given the total-order check above unless state
                // was restored inconsistently; kept as a fail-closed belt.
                let last = self.last.clone().unwrap_or_else(|| OrderKey::new(prev, key.actor.clone()));
                return Err(OrderError::Backwards { event: key.clone(), last });
            }
        }
        Ok(())
    }

    fn apply(&mut self, key: OrderKey) {
        self.last_by_actor.insert(key.actor.clone(), key.lamport);
        self.seen.insert(key.clone());
        self.last = Some(key);
    }

    /// Observe one event. On rejection the state is exactly unchanged.
    pub fn observe(&mut self, actor: &str, lamport: u64) -> Result<OrderKey, OrderError> {
        let key = OrderKey::new(lamport, actor);
        self.check(&key)?;
        self.apply(key.clone());
        Ok(key)
    }

    /// Observe a batch atomically: either every event is accepted in the
    /// given order, or none is and the state is exactly unchanged.
    pub fn observe_all(&mut self, events: &[(&str, u64)]) -> Result<Vec<OrderKey>, OrderError> {
        let mut trial = self.clone();
        let mut keys = Vec::with_capacity(events.len());
        for &(actor, lamport) in events {
            keys.push(trial.observe(actor, lamport)?);
        }
        *self = trial;
        Ok(keys)
    }

    /// Lamport tick for a new local event by a known actor: one past the
    /// highest clock seen so far (0 if none), so the new event orders after
    /// everything already accepted. Does not itself record the event.
    pub fn next_local(&self, actor: &str) -> Result<OrderKey, OrderError> {
        if !self.actors.contains(actor) {
            return Err(OrderError::UnknownIdentity(actor.to_string()));
        }
        let base = self.last.as_ref().map(|k| k.lamport).unwrap_or(0);
        let lamport = if self.last.is_none() {
            1
        } else {
            base.checked_add(1).ok_or(OrderError::ClockExhausted)?
        };
        Ok(OrderKey::new(lamport, actor))
    }

    /// Tick and record a new local event in one step.
    pub fn tick(&mut self, actor: &str) -> Result<OrderKey, OrderError> {
        let key = self.next_local(actor)?;
        self.observe(&key.actor.clone(), key.lamport)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn guard() -> SyncOrderGuard {
        SyncOrderGuard::new(["alice", "bob", "carol"]).unwrap()
    }

    #[test]
    fn first_event_accepted() {
        let mut g = guard();
        assert_eq!(g.observe("alice", 1).unwrap(), OrderKey::new(1, "alice"));
        assert_eq!(g.seen_count(), 1);
    }

    #[test]
    fn lamport_advance_accepted_across_actors() {
        let mut g = guard();
        g.observe("bob", 5).unwrap();
        g.observe("alice", 6).unwrap();
        assert_eq!(g.last(), Some(&OrderKey::new(6, "alice")));
    }

    #[test]
    fn same_lamport_tie_break_is_actor_order() {
        let mut g = guard();
        g.observe("alice", 3).unwrap();
        g.observe("bob", 3).unwrap();
        g.observe("carol", 3).unwrap();
        assert_eq!(g.last(), Some(&OrderKey::new(3, "carol")));
    }

    #[test]
    fn compare_is_deterministic() {
        assert_eq!(SyncOrderGuard::compare(&OrderKey::new(2, "bob"), &OrderKey::new(2, "alice")), Ordering::Greater);
        assert_eq!(SyncOrderGuard::compare(&OrderKey::new(1, "carol"), &OrderKey::new(2, "alice")), Ordering::Less);
        assert_eq!(SyncOrderGuard::compare(&OrderKey::new(2, "alice"), &OrderKey::new(2, "alice")), Ordering::Equal);
    }

    #[test]
    fn unknown_identity_rejected_state_unchanged() {
        let mut g = guard();
        g.observe("alice", 1).unwrap();
        assert_eq!(g.observe("mallory", 99), Err(OrderError::UnknownIdentity("mallory".into())));
        assert_eq!(g.last(), Some(&OrderKey::new(1, "alice")));
        assert_eq!(g.seen_count(), 1);
        // Not wedged: a later valid event is still accepted.
        g.observe("bob", 2).unwrap();
    }

    #[test]
    fn duplicate_rejected_state_unchanged() {
        let mut g = guard();
        g.observe("alice", 1).unwrap();
        g.observe("bob", 2).unwrap();
        assert_eq!(g.observe("alice", 1), Err(OrderError::Duplicate(OrderKey::new(1, "alice"))));
        assert_eq!(g.seen_count(), 2);
        assert_eq!(g.last(), Some(&OrderKey::new(2, "bob")));
    }

    #[test]
    fn backwards_lamport_rejected() {
        let mut g = guard();
        g.observe("alice", 10).unwrap();
        match g.observe("bob", 9) {
            Err(OrderError::Backwards { .. }) => {}
            other => panic!("expected Backwards, got {other:?}"),
        }
        assert_eq!(g.last_lamport_for("bob"), None);
    }

    #[test]
    fn same_lamport_earlier_actor_is_backwards() {
        let mut g = guard();
        g.observe("carol", 4).unwrap();
        match g.observe("alice", 4) {
            Err(OrderError::Backwards { .. }) => {}
            other => panic!("expected Backwards, got {other:?}"),
        }
        assert_eq!(g.seen_count(), 1);
    }

    #[test]
    fn per_actor_regression_rejected() {
        let mut g = guard();
        g.observe("alice", 7).unwrap();
        assert!(matches!(g.observe("alice", 7), Err(OrderError::Duplicate(_))));
        assert!(matches!(g.observe("alice", 6), Err(OrderError::Backwards { .. })));
        assert_eq!(g.last_lamport_for("alice"), Some(7));
    }

    #[test]
    fn empty_actor_set_rejected() {
        assert_eq!(SyncOrderGuard::new(Vec::<String>::new()).unwrap_err(), OrderError::InvalidIdentity);
    }

    #[test]
    fn blank_identity_rejected() {
        assert_eq!(SyncOrderGuard::new(["alice", "  "]).unwrap_err(), OrderError::InvalidIdentity);
    }

    #[test]
    fn duplicate_identity_registration_rejected() {
        assert_eq!(
            SyncOrderGuard::new(["alice", "alice"]).unwrap_err(),
            OrderError::DuplicateIdentity("alice".into())
        );
    }

    #[test]
    fn batch_is_atomic_on_failure() {
        let mut g = guard();
        g.observe("alice", 1).unwrap();
        let r = g.observe_all(&[("bob", 2), ("mallory", 3), ("carol", 4)]);
        assert!(matches!(r, Err(OrderError::UnknownIdentity(_))));
        assert_eq!(g.seen_count(), 1);
        assert_eq!(g.last(), Some(&OrderKey::new(1, "alice")));
    }

    #[test]
    fn batch_accepted_in_order() {
        let mut g = guard();
        let keys = g.observe_all(&[("alice", 1), ("bob", 1), ("alice", 2)]).unwrap();
        assert_eq!(keys.len(), 3);
        assert_eq!(g.last(), Some(&OrderKey::new(2, "alice")));
    }

    #[test]
    fn batch_with_internal_duplicate_rejected_atomically() {
        let mut g = guard();
        assert!(matches!(
            g.observe_all(&[("alice", 1), ("alice", 1)]),
            Err(OrderError::Duplicate(_))
        ));
        assert_eq!(g.seen_count(), 0);
        assert_eq!(g.last(), None);
    }

    #[test]
    fn tick_advances_past_highest_seen() {
        let mut g = guard();
        assert_eq!(g.tick("alice").unwrap(), OrderKey::new(1, "alice"));
        g.observe("bob", 41).unwrap();
        assert_eq!(g.next_local("carol").unwrap(), OrderKey::new(42, "carol"));
        assert_eq!(g.tick("carol").unwrap(), OrderKey::new(42, "carol"));
    }

    #[test]
    fn tick_unknown_actor_rejected() {
        let mut g = guard();
        assert_eq!(g.tick("mallory"), Err(OrderError::UnknownIdentity("mallory".into())));
        assert_eq!(g.seen_count(), 0);
    }

    #[test]
    fn clock_exhaustion_fails_closed() {
        let mut g = guard();
        g.observe("alice", u64::MAX).unwrap();
        assert_eq!(g.next_local("bob"), Err(OrderError::ClockExhausted));
        assert_eq!(g.seen_count(), 1);
    }
}
