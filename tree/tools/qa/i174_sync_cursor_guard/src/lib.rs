//! I-174: fail-closed guard for a Rust sync cursor.
//!
//! A sync cursor must only move forward. This guard accepts a new cursor
//! value only when it is strictly greater than the last accepted value and
//! not above a declared limit. Every other observation is rejected and the
//! guard's state is left exactly as it was (fail closed): a regression, a
//! repeat with no progress, and an over-limit value can never move, reset,
//! or wedge the cursor, and a later valid value is still accepted.
//!
//! There is deliberately no reset API: resetting would silently re-allow
//! already-seen positions. Restoring from a persisted checkpoint goes
//! through [`SyncCursorGuard::from_checkpoint`], which validates the
//! restored value against the declared limit before trusting it.

use std::fmt;

/// Why a cursor observation (or the guard's configuration) was rejected.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CursorError {
    /// The declared limit was zero, so no cursor could ever advance.
    ZeroLimit,
    /// A checkpoint value above the declared limit was offered on restore.
    CheckpointExceedsLimit { checkpoint: u64, limit: u64 },
    /// The new value is below the last accepted value.
    Regression { last: u64, next: u64 },
    /// The new value equals the last accepted value: no progress.
    RepeatWithoutProgress { last: u64 },
    /// The new value is above the declared limit.
    ExceedsLimit { next: u64, limit: u64 },
}

impl fmt::Display for CursorError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match *self {
            CursorError::ZeroLimit => write!(f, "declared cursor limit must be greater than zero"),
            CursorError::CheckpointExceedsLimit { checkpoint, limit } => write!(
                f,
                "checkpoint cursor {checkpoint} exceeds declared limit {limit}"
            ),
            CursorError::Regression { last, next } => {
                write!(f, "cursor regression: {next} is below last accepted {last}")
            }
            CursorError::RepeatWithoutProgress { last } => {
                write!(f, "cursor repeat without progress at {last}")
            }
            CursorError::ExceedsLimit { next, limit } => {
                write!(f, "cursor {next} exceeds declared limit {limit}")
            }
        }
    }
}

impl std::error::Error for CursorError {}

/// A cursor advance that the guard accepted.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Advance {
    /// Previously accepted value, or `None` for the first observation.
    pub from: Option<u64>,
    /// Newly accepted value.
    pub to: u64,
    /// `to - from`, or `to` for the first observation.
    pub delta: u64,
}

/// Monotonic sync-cursor guard with a declared upper limit.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SyncCursorGuard {
    limit: u64,
    last: Option<u64>,
}

impl SyncCursorGuard {
    /// Create a guard that accepts cursor values in `0..=limit`, strictly
    /// increasing. A zero limit is rejected: it could never advance.
    pub fn new(limit: u64) -> Result<Self, CursorError> {
        if limit == 0 {
            return Err(CursorError::ZeroLimit);
        }
        Ok(Self { limit, last: None })
    }

    /// Restore a guard from a persisted checkpoint. The checkpoint is
    /// validated against the limit before it is trusted; an over-limit
    /// checkpoint is rejected instead of being silently clamped.
    pub fn from_checkpoint(limit: u64, checkpoint: u64) -> Result<Self, CursorError> {
        let mut guard = Self::new(limit)?;
        if checkpoint > limit {
            return Err(CursorError::CheckpointExceedsLimit { checkpoint, limit });
        }
        guard.last = Some(checkpoint);
        Ok(guard)
    }

    /// The declared upper limit (inclusive).
    pub fn limit(&self) -> u64 {
        self.limit
    }

    /// The last accepted cursor value, if any observation was accepted.
    pub fn current(&self) -> Option<u64> {
        self.last
    }

    /// How far the cursor can still advance before reaching the limit.
    pub fn remaining(&self) -> u64 {
        self.limit - self.last.unwrap_or(0)
    }

    /// True once the accepted cursor sits exactly on the declared limit.
    pub fn is_at_limit(&self) -> bool {
        self.last == Some(self.limit)
    }

    /// Validate `next` against the current state without mutating it.
    fn check(&self, next: u64) -> Result<(), CursorError> {
        if next > self.limit {
            return Err(CursorError::ExceedsLimit {
                next,
                limit: self.limit,
            });
        }
        match self.last {
            Some(last) if next < last => Err(CursorError::Regression { last, next }),
            Some(last) if next == last => Err(CursorError::RepeatWithoutProgress { last }),
            _ => Ok(()),
        }
    }

    /// Observe the next cursor value.
    ///
    /// Accepted only if it strictly advances past the last accepted value
    /// (or is the first observation) and does not exceed the declared
    /// limit. On rejection the state is unchanged, so the caller can log
    /// the error and keep syncing from the last good position.
    pub fn observe(&mut self, next: u64) -> Result<Advance, CursorError> {
        self.check(next)?;
        let from = self.last;
        let delta = next - from.unwrap_or(0);
        self.last = Some(next);
        Ok(Advance {
            from,
            to: next,
            delta,
        })
    }

    /// Observe a batch of cursor values atomically: either every value is
    /// accepted in order, or none is and the state is unchanged. This
    /// keeps a partially-valid batch from moving the cursor part-way.
    pub fn observe_all(&mut self, batch: &[u64]) -> Result<Option<Advance>, CursorError> {
        // Validate against a scratch copy first; commit only on success.
        let mut scratch = *self;
        let mut last_advance = None;
        for &next in batch {
            last_advance = Some(scratch.observe(next)?);
        }
        *self = scratch;
        Ok(last_advance)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn accepts_first_observation_within_limit() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        let advance = guard.observe(10).unwrap();
        assert_eq!(
            advance,
            Advance {
                from: None,
                to: 10,
                delta: 10
            }
        );
        assert_eq!(guard.current(), Some(10));
    }

    #[test]
    fn accepts_strict_advance() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        guard.observe(10).unwrap();
        let advance = guard.observe(25).unwrap();
        assert_eq!(
            advance,
            Advance {
                from: Some(10),
                to: 25,
                delta: 15
            }
        );
        assert_eq!(guard.current(), Some(25));
        assert_eq!(guard.remaining(), 75);
    }

    #[test]
    fn rejects_regression_and_keeps_state() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        guard.observe(40).unwrap();
        assert_eq!(
            guard.observe(39),
            Err(CursorError::Regression { last: 40, next: 39 })
        );
        assert_eq!(guard.current(), Some(40));
        // Fail closed, not wedged: a later valid advance still works.
        assert!(guard.observe(41).is_ok());
    }

    #[test]
    fn rejects_repeat_without_progress_and_keeps_state() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        guard.observe(40).unwrap();
        assert_eq!(
            guard.observe(40),
            Err(CursorError::RepeatWithoutProgress { last: 40 })
        );
        assert_eq!(guard.current(), Some(40));
        assert!(guard.observe(41).is_ok());
    }

    #[test]
    fn rejects_value_above_declared_limit_and_keeps_state() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        guard.observe(40).unwrap();
        assert_eq!(
            guard.observe(101),
            Err(CursorError::ExceedsLimit {
                next: 101,
                limit: 100
            })
        );
        assert_eq!(guard.current(), Some(40));
    }

    #[test]
    fn accepts_exactly_the_limit_then_rejects_further_moves() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        assert!(guard.observe(100).is_ok());
        assert!(guard.is_at_limit());
        assert_eq!(guard.remaining(), 0);
        assert_eq!(
            guard.observe(100),
            Err(CursorError::RepeatWithoutProgress { last: 100 })
        );
        assert_eq!(
            guard.observe(101),
            Err(CursorError::ExceedsLimit {
                next: 101,
                limit: 100
            })
        );
        assert_eq!(guard.current(), Some(100));
    }

    #[test]
    fn rejects_zero_limit_configuration() {
        assert_eq!(SyncCursorGuard::new(0), Err(CursorError::ZeroLimit));
    }

    #[test]
    fn restores_valid_checkpoint_and_continues_from_it() {
        let mut guard = SyncCursorGuard::from_checkpoint(100, 40).unwrap();
        assert_eq!(guard.current(), Some(40));
        assert_eq!(
            guard.observe(40),
            Err(CursorError::RepeatWithoutProgress { last: 40 })
        );
        assert!(guard.observe(41).is_ok());
    }

    #[test]
    fn rejects_checkpoint_above_limit_instead_of_clamping() {
        assert_eq!(
            SyncCursorGuard::from_checkpoint(100, 101),
            Err(CursorError::CheckpointExceedsLimit {
                checkpoint: 101,
                limit: 100
            })
        );
    }

    #[test]
    fn observe_all_accepts_a_valid_batch() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        let advance = guard.observe_all(&[10, 20, 30]).unwrap().unwrap();
        assert_eq!(advance.to, 30);
        assert_eq!(guard.current(), Some(30));
    }

    #[test]
    fn observe_all_is_atomic_when_a_later_value_is_invalid() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        guard.observe(10).unwrap();
        // 20 and 30 are fine, 30 repeats: nothing from the batch applies.
        assert_eq!(
            guard.observe_all(&[20, 30, 30]),
            Err(CursorError::RepeatWithoutProgress { last: 30 })
        );
        assert_eq!(guard.current(), Some(10));
    }

    #[test]
    fn observe_all_empty_batch_is_a_no_op() {
        let mut guard = SyncCursorGuard::new(100).unwrap();
        assert_eq!(guard.observe_all(&[]).unwrap(), None);
        assert_eq!(guard.current(), None);
    }

    #[test]
    fn error_messages_name_the_values_involved() {
        assert!(CursorError::Regression { last: 40, next: 39 }
            .to_string()
            .contains("39"));
        assert!(CursorError::ExceedsLimit {
            next: 101,
            limit: 100
        }
        .to_string()
        .contains("100"));
    }
}
