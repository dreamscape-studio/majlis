// Dead-letter policy seam for DurableOutbox: when a failed send stops
// retrying and moves to the dead-letter map, plus retry backoff.
// Pure policy, no I/O. Default preserves historical behaviour
// (5 attempts, 1s base doubling to a 60s cap).
// Backoff is caller-scheduled: DurableOutbox.flush never delays;
// callers read policy.backoffMs(attempt) to time the next flush.
class DeadLetterPolicy {
  const DeadLetterPolicy({
    this.maxAttempts = 5,
    this.backoffBaseMs = 1000,
    this.backoffCapMs = 60000,
  }) : assert(maxAttempts >= 1, 'maxAttempts must be at least 1'),
       assert(backoffBaseMs >= 0, 'backoffBaseMs must not be negative'),
       assert(backoffCapMs >= backoffBaseMs, 'cap must cover base');

  final int maxAttempts;
  final int backoffBaseMs;
  final int backoffCapMs;

  /// True when [attempts] failed sends exhaust the retry budget.
  bool shouldDeadLetter(int attempts) => attempts >= maxAttempts;

  /// Delay before retry number [attempt] (1-based), capped.
  int backoffMs(int attempt) {
    final shift = (attempt - 1).clamp(0, 30);
    final value = backoffBaseMs << shift;
    return value > backoffCapMs ? backoffCapMs : value;
  }
}
