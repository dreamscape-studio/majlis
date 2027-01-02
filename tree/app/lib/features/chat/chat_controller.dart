// Chat wiring: compose -> seal to peer -> relay enqueue -> (peer)
// poll -> open -> display. This is the adapter that connects the UI to
// the E2EE envelope (sealed_envelope.dart) and the relay contract
// (relay_transport.dart); neither layer knows about widgets.
//
// Sender authentication (A46): send seals envelope v2 and poll only
// opens v2 whose deniable sender MAC verifies AND whose sender is
// exactly the paired peer key. A v1 envelope, an impersonator, or a
// third party who knows both public keys is counted failedToOpen,
// never shown. Deniable means no third-party-verifiable signature;
// the UI may say "from the paired peer", not "signed proof".
// - Replay: opened envelope ids are recorded in a SeenIdJournal
//   (durable over the device KeyStore in the shipped wiring,
//   in-memory by default for tests/previews) and duplicates
//   dropped, incl. after restart with a durable store.
//   Cross-device replay is not prevented by this layer.
// - Send: envelopes persist in a DurableOutbox before transport
//   (awaited journal append, then flush); the default in-memory
//   outbox keeps loopback behaviour for tests/previews.
// - Peer outgoing bubble: composed text is held in memory only until
//   the relay accepts the envelope (send, dead-letter retry, or any
//   flush pass), then finalized as the outgoing bubble. Plaintext is
//   never persisted; after a restart a delivered retry has no bubble
//   and none is faked. A dead-lettered record is retained in memory
//   for the session so retry can finalize it; abandoning the dead
//   letter drops it. Last relay refusal reason per envelope is
//   surfaced via deadLetterFailure() for the retry affordance.
import 'dart:convert';
import 'dart:math';

import 'crypto_primitives.dart';
import 'outbox.dart';
import 'relay_transport.dart';
import 'replay_guard.dart';
import 'sealed_envelope.dart';

String _sha256Hex(String input) =>
    sha256(utf8.encode(input))
        .map((b) => b.toRadixString(16).padLeft(2, '0'))
        .join();

enum ChatDirection { outgoing, incoming }

/// The composed message cannot fit the relay payload cap even
/// before transport: its sealed envelope would exceed
/// [limitBytes], so the relay would refuse it permanently
/// (PAYLOAD_TOO_LARGE) on every retry. Thrown by
/// [ChatController.send] BEFORE anything is queued — the text is
/// not in the outbox, no dead letter is created, and shortening
/// the message is the only fix. [envelopeBytes] is the exact
/// serialized size when the envelope was sealed to measure it,
/// or null when the plaintext alone already proved it too large
/// and sealing was skipped (never invented).
class MessageTooLargeException implements Exception {
  const MessageTooLargeException({
    required this.limitBytes,
    this.envelopeBytes,
  });

  final int limitBytes;
  final int? envelopeBytes;

  @override
  String toString() =>
      'MessageTooLargeException: sealed envelope '
      '${envelopeBytes == null ? 'would exceed' : 'is $envelopeBytes bytes, over'} '
      'the $limitBytes byte relay payload cap; message not queued';
}

/// Why the relay last refused an envelope, for dead-letter surfacing.
/// [code] is the relay/transport code (e.g. NETWORK,
/// PAYLOAD_TOO_LARGE, UNAUTHORIZED); [retryable] is the transport's
/// own verdict — false means retrying the same envelope unchanged is
/// expected to keep failing (permanent until something changes).
/// In-memory only, like the pending-outgoing record: after a restart
/// the reason is honestly unknown until the next attempt fails.
class DeadLetterFailure {
  const DeadLetterFailure({
    required this.code,
    required this.retryable,
    required this.atMs,
    this.status,
  });

  final String code;

  /// Null when retryability is genuinely unknown (non-relay error);
  /// permanence is never claimed for the unknown bucket.
  final bool? retryable;
  final int atMs;
  final int? status;

  bool get permanent => retryable == false;
}

/// A composed peer-mode message whose envelope is not yet accepted.
/// Held in memory only: the durable outbox journal stays sealed-only,
/// so plaintext is never persisted for the sake of a bubble. After a
/// restart a retried envelope can still be delivered, but its bubble
/// cannot be reconstructed (the envelope is sealed to the peer) and
/// none is faked.
class _PendingOutgoing {
  _PendingOutgoing({
    required this.text,
    required this.atMs,
    required this.envelopeBytes,
  });

  final String text;
  final int atMs;
  final int envelopeBytes;
  int? relaySeq;
}

class ChatMessage {
  const ChatMessage({
    required this.id,
    required this.text,
    required this.direction,
    required this.atMs,
    this.relaySeq,
    this.envelopeBytes,
  });

  /// Envelope message id (bound in AAD).
  final String id;
  final String text;
  final ChatDirection direction;
  final int atMs;

  /// Relay transport sequence, when known (Pro diagnostics).
  final int? relaySeq;

  /// Serialized envelope size in bytes (Pro diagnostics): what the
  /// relay actually stored, vs the plaintext only endpoints see.
  final int? envelopeBytes;
}

class ChatController {
  ChatController({
    required this.transport,
    required this.identity,
    required this.peerPublicKeyB64,
    required this.myQueue,
    required this.peerQueue,
    this._idGenerator,
    this._random,
    int Function()? nowMs,
    SeenIdJournal? seenJournal,
    DurableOutbox? outbox,
    this.maxEnvelopeBytes = relayMaxPayloadBytes,
  }) : _nowMs = nowMs ?? (() => DateTime.now().millisecondsSinceEpoch),
       seenJournal = seenJournal ?? _memoryJournal(),
       outbox = outbox ?? _memoryOutbox();

  static SeenIdJournal _memoryJournal() {
    final lines = <String>[];
    return SeenIdJournal((
      read: () => List.of(lines),
      append: (line) async => lines.add(line),
      rewrite: (next) async => lines
        ..clear()
        ..addAll(next),
    ), _sha256Hex);
  }

  static DurableOutbox _memoryOutbox() {
    final lines = <String>[];
    return DurableOutbox(
      (read: () => List.of(lines), append: (line) async => lines.add(line)),
      rewrite: (next) async => lines
        ..clear()
        ..addAll(next),
    );
  }

  /// A self-conversation over the loopback relay: seal to this device's
  /// own key, enqueue to its own queue, poll and open it back. This is
  /// what the app ships until a peer pairing AND a relay endpoint are
  /// both configured; the UI labels it as a local loopback, never as
  /// a peer chat.
  factory ChatController.loopbackSelf({
    RelayTransport? transport,
    DeviceIdentity? identity,
    DurableOutbox? outbox,
    SeenIdJournal? seenJournal,
  }) {
    final id = identity ?? DeviceIdentity.generate();
    return ChatController(
      transport: transport ?? LoopbackRelayTransport(),
      identity: id,
      peerPublicKeyB64: id.publicKeyB64,
      myQueue: deviceQueueName(id.fingerprint),
      peerQueue: deviceQueueName(id.fingerprint),
      outbox: outbox,
      seenJournal: seenJournal,
    );
  }

  final RelayTransport transport;
  final DeviceIdentity identity;
  final String peerPublicKeyB64;
  final String myQueue;
  final String peerQueue;
  final int Function() _nowMs;
  final String Function()? _idGenerator;
  final Random? _random;

  final List<ChatMessage> _messages = [];

  /// Peer-mode composed messages awaiting relay acceptance, by
  /// envelope id. Finalized into outgoing bubbles only when the
  /// envelope leaves pending+dead (accepted, by any flush pass).
  final Map<String, _PendingOutgoing> _pendingOutgoing = {};

  /// Last relay refusal per envelope id, for dead-letter surfacing.
  final Map<String, DeadLetterFailure> _lastFailure = {};

  /// Envelope ids whose confirmed discard failed on a journal/store
  /// append and whose letter is still dead. Held on the controller,
  /// not the screen: the discard dialog is its own route and can be
  /// confirmed after the screen is disposed, and that failure must
  /// still surface on the next screen instead of vanishing with the
  /// dead State. In-memory only — after a restart the letter is
  /// simply still dead in the banner, which is the honest state.
  final Set<String> _abandonFailures = {};

  /// The last send() threw (not queued, journal/store failure, or
  /// relay did not accept) and no later send/retry/discard success
  /// has superseded it. Held on the controller, not the screen: a
  /// send can fail after its screen was disposed (the flush
  /// outlives the State), and that failure must still surface on
  /// the next screen instead of vanishing with the dead State —
  /// worst case the message was never queued at all, so no banner
  /// would ever mention it. In-memory only — after a restart a
  /// dead-lettered envelope still shows in the banner, and a
  /// never-queued message is honestly gone with no notice.
  bool _sendFailed = false;

  /// The standing send failure is specifically
  /// [MessageTooLargeException]: nothing was queued and retrying
  /// the same text unchanged can never succeed, so the screen
  /// must say "too large, shorten it", not the generic
  /// could-not-send. Subset of [_sendFailed]; cleared at exactly
  /// the same points.
  bool _sendTooLarge = false;

  void _clearSendFailure() {
    _sendFailed = false;
    _sendTooLarge = false;
  }

  /// Envelope ids whose manual dead-letter retry failed — relay
  /// refused again (re-dead-lettered) or a journal/store append
  /// threw mid-retry — and whose letter is still dead or stranded
  /// pending. Held on the controller, not the screen: a retry can
  /// fail after its screen was disposed (the flush outlives the
  /// State), and that failure must still surface on the next
  /// screen instead of vanishing with the dead State — worst case
  /// a journal failure after the requeue append strands the sole
  /// envelope pending, so no banner would ever mention it.
  /// In-memory only — after a restart a dead-lettered envelope
  /// still shows in the banner, and a stranded pending one is
  /// flushed by the next send, both honest states.
  final Set<String> _retryFailures = {};

  /// The last poll() threw (relay down, journal/store error) and
  /// no later poll has succeeded. Held on the controller, not the
  /// screen: a refresh can fail after its screen was disposed
  /// (the poll outlives the State), and that failure must still
  /// surface on the next screen instead of vanishing with the
  /// dead State — the list may be stale and must not look
  /// current. In-memory only — after a restart the first poll
  /// re-derives it either way.
  bool _refreshFailed = false;

  /// Relay sequence for accepted envelopes with no pending-outgoing
  /// record (loopback), consumed by send()'s return value.
  final Map<String, int> _acceptedSeq = {};
  final SeenIdJournal seenJournal;
  final DurableOutbox outbox;

  /// Largest serialized sealed envelope [send] will queue, in
  /// UTF-8 bytes: the relay payload cap. Injectable so a relay
  /// configured with a different cap (and tests) can move the
  /// guard with it; the transport still refuses independently.
  final int maxEnvelopeBytes;
  int _counter = 0;

  /// Tail of the serialized poll chain; see [poll].
  Future<void> _pollTail = Future<void>.value();

  /// Envelopes that failed to open (tampered / wrong recipient /
  /// malformed). Counted and acked so one poison message cannot block
  /// the queue; never displayed as if they were messages.
  int failedToOpen = 0;

  /// Duplicate envelope ids dropped this session (replay guard).
  int duplicatesDropped = 0;

  List<ChatMessage> get messages => List.unmodifiable(_messages);

  /// Ids of envelopes that exhausted retries and sit in the
  /// dead-letter map, for a UI retry affordance. Payloads stay sealed
  /// in the outbox; only ids surface.
  List<String> get deadLetterIds => List.unmodifiable(outbox.dead.keys);

  /// Last known refusal reason for a dead-lettered envelope, or null
  /// when unknown (e.g. dead-lettered before a restart) or the id is
  /// not currently dead. A reason captured by this controller may be
  /// stale if a later flush outside it changed the outcome; it is
  /// the last reason this controller actually observed, never
  /// invented.
  DeadLetterFailure? deadLetterFailure(String envelopeId) =>
      outbox.dead.containsKey(envelopeId) ? _lastFailure[envelopeId] : null;

  /// True while a confirmed discard has failed (journal/store
  /// append) and its letter is still dead, so a screen can surface
  /// "could not discard" even if the failure happened after an
  /// earlier screen was disposed. Cleared when the letter is
  /// discarded, requeued for retry, or accepted — never by merely
  /// being displayed, so remounting a screen cannot lose it.
  bool get hasAbandonFailure => abandonFailureIds.isNotEmpty;

  /// Ids of still-dead letters whose confirmed discard failed, in
  /// dead-letter order. The aggregate behind [hasAbandonFailure]:
  /// with several letters, discarding or retrying one successfully
  /// must not clear the notice while another letter's discard
  /// failure is still outstanding. Ids whose letter left the dead
  /// map (discarded, requeued, accepted) drop out here even if a
  /// stale record remains in the set.
  List<String> get abandonFailureIds =>
      List.unmodifiable(outbox.dead.keys.where(_abandonFailures.contains));

  /// True while the last send failure stands, so a screen can
  /// surface "could not send" even if the failure happened after
  /// an earlier screen was disposed. Cleared by a successful
  /// send, an accepted dead-letter retry, or a successful discard
  /// (the same points a mounted screen clears its notice) — never
  /// by merely being displayed, so remounting cannot lose it.
  bool get hasSendFailure => _sendFailed;

  /// True while the standing send failure is the too-large
  /// refusal (see [_sendTooLarge]).
  bool get hasSendTooLargeFailure => _sendFailed && _sendTooLarge;

  /// True while a manual retry failure stands, so a screen can
  /// surface "still could not send" even if the failure happened
  /// after an earlier screen was disposed. Cleared per letter by
  /// an accepted retry, acceptance by any flush pass, or a
  /// successful discard — never by merely being displayed, so
  /// remounting cannot lose it, and resolving one letter cannot
  /// clear another letter's standing failure.
  bool get hasRetryFailure => retryFailureIds.isNotEmpty;

  /// Ids whose manual retry failed and whose letter is still dead
  /// (dead-letter order) or stranded pending (pending order, the
  /// journal-failure-after-requeue case). The aggregate behind
  /// [hasRetryFailure]. Ids whose letter left both maps (accepted
  /// or discarded) drop out here even if a stale record remains.
  List<String> get retryFailureIds => List.unmodifiable([
    ...outbox.dead.keys.where(_retryFailures.contains),
    ...outbox.pending.keys.where(_retryFailures.contains),
  ]);

  /// True while the last poll failure stands, so a screen can
  /// surface "could not refresh" even if the failure happened
  /// after an earlier screen was disposed. Cleared only by a
  /// demonstrably successful poll — never by merely being
  /// displayed, so remounting cannot lose it.
  bool get hasRefreshFailure => _refreshFailed;

  /// Listeners told whenever a held failure notice is recorded or
  /// cleared (send / retry / discard / poll outcome). Held notices
  /// alone are not enough for a screen that remounted while a
  /// recovery started on an earlier screen was still in flight:
  /// its seed and first poll both predate the recovery outcome,
  /// so without this signal the outcome — success clearing a
  /// notice, or failure raising one — would leave the mounted
  /// screen stale until its next refresh. Pure Dart (no Flutter
  /// import) so the controller stays widget-free; a listener that
  /// throws is isolated and cannot break the outcome it observes.
  final List<void Function()> _noticeListeners = [];

  void addNoticeListener(void Function() listener) =>
      _noticeListeners.add(listener);

  void removeNoticeListener(void Function() listener) =>
      _noticeListeners.remove(listener);

  /// Live notice listeners, so tests can pin that a disposed or
  /// swapped-away screen actually unsubscribed (a leaked listener
  /// is otherwise invisible: the mounted guard neutralizes it).
  int get noticeListenerCount => _noticeListeners.length;

  void _notifyNoticeListeners() {
    for (final listener in List.of(_noticeListeners)) {
      try {
        listener();
      } catch (_) {
        // An observer bug must not turn a recorded outcome into a
        // thrown one, nor starve the remaining listeners.
      }
    }
  }

  bool get _peerMode => myQueue != peerQueue;

  /// Relay codes are relay-controlled text later rendered in Pro
  /// diagnostics: keep only code-shaped characters, bounded length.
  static String _sanitizeCode(String code) {
    final clean = code.replaceAll(RegExp(r'[^A-Za-z0-9_.-]'), '');
    if (clean.isEmpty) return 'UNKNOWN';
    return clean.length > 48 ? clean.substring(0, 48) : clean;
  }

  /// One transport attempt with failure capture: records the relay's
  /// refusal reason per envelope and the relay sequence on success.
  /// Returns false on any transport failure (the outbox counts the
  /// attempt); journal/store failures still throw from the outbox.
  Future<bool> _attemptSend(String queue, String body, String key) async {
    try {
      final stored = await transport.enqueue(queue, body, idempotencyKey: key);
      final record = _pendingOutgoing[key];
      if (record != null) {
        record.relaySeq = stored.seq;
      } else if (!_peerMode) {
        // Only loopback send() consumes this; peer flush-all delivery
        // of record-less envelopes must not accumulate stale seqs.
        _acceptedSeq[key] = stored.seq;
      }
      _lastFailure.remove(key);
      return true;
    } on RelayTransportException catch (e) {
      _lastFailure[key] = DeadLetterFailure(
        code: _sanitizeCode(e.code),
        retryable: e.retryable,
        status: e.status,
        atMs: _nowMs(),
      );
      return false;
    } catch (_) {
      _lastFailure[key] = DeadLetterFailure(
        code: 'UNKNOWN',
        retryable: null,
        atMs: _nowMs(),
      );
      return false;
    }
  }

  /// Finalize pending-outgoing records whose envelope was accepted
  /// (gone from pending and dead) into outgoing bubbles. Covers
  /// delivery by this controller's send/retry flush, a flush-all side
  /// effect of another send, a concurrent pass, or a background
  /// flush reconciled at the next poll. Records still pending/dead
  /// stay; a record whose bubble already exists is dropped, never
  /// duplicated. Bubbles append in acceptance order; atMs keeps the
  /// compose time, so a retried bubble can sit below newer messages
  /// with an older timestamp (list is acceptance-ordered, not
  /// sorted). Returns the bubbles finalized by this call.
  /// Passes are serialized: recording the seen id is an awaited
  /// journal append, and two overlapping passes (concurrent
  /// sends, send + poll) would otherwise both claim the same
  /// record across that await. A throwing pass propagates to
  /// its own caller only; queued passes still run.
  Future<void> _reconcileTail = Future<void>.value();

  Future<Map<String, ChatMessage>> _reconcileOutgoing() {
    final run = _reconcileTail.then((_) => _reconcileOutgoingOnce());
    _reconcileTail = run.then((_) {}, onError: (_) {});
    return run;
  }

  Future<Map<String, ChatMessage>> _reconcileOutgoingOnce() async {
    final finalized = <String, ChatMessage>{};
    for (final id in _pendingOutgoing.keys.toList()) {
      if (outbox.pending.containsKey(id) || outbox.dead.containsKey(id)) {
        continue;
      }
      final record = _pendingOutgoing[id];
      if (record == null) continue;
      if (_messages.any((m) => m.id == id)) {
        _pendingOutgoing.remove(id);
        _lastFailure.remove(id);
        _abandonFailures.remove(id);
        _retryFailures.remove(id);
        continue;
      }
      // Record the seen id before finalizing: if the journal
      // append throws, the record stays and no bubble appears,
      // so a later pass can finish the job — finalizing first
      // would report failure over a visible bubble, leave the
      // id unrecorded for a duplicate, and strand the recording
      // with no record left to retry from.
      await seenJournal.checkAndRecord(id, _nowMs());
      _pendingOutgoing.remove(id);
      _lastFailure.remove(id);
      _abandonFailures.remove(id);
      _retryFailures.remove(id);
      final message = ChatMessage(
        id: id,
        text: record.text,
        direction: ChatDirection.outgoing,
        atMs: record.atMs,
        relaySeq: record.relaySeq,
        envelopeBytes: record.envelopeBytes,
      );
      _messages.add(message);
      finalized[id] = message;
    }
    return finalized;
  }

  /// Requeue a dead-lettered envelope and flush until the relay
  /// accepts it or it dead-letters again (bounded by the outbox
  /// policy), so a relay-refused manual retry never strands it
  /// pending with no retry affordance. Returns true on acceptance;
  /// false when the id is not dead-lettered (unknown/pending/done,
  /// nothing journaled) or it dead-lettered again. Journal/store
  /// failures throw (entry never lost); a failure after the requeue
  /// append leaves the entry pending — not dead, no retry
  /// affordance until a later flush (send flushes all pending)
  /// acks or dead-letters it — so callers must surface the throw
  /// outside any dead-letter-gated UI. Flush passes also attempt other
  /// pending entries, same as send(). On acceptance in peer mode the
  /// outgoing bubble is finalized from the in-memory record captured
  /// at compose time; if that record is gone (restart) no bubble is
  /// faked — the sealed envelope cannot be reopened by the sender.
  /// A failed retry updates [deadLetterFailure] with the relay's
  /// latest refusal reason. A retry that fails — re-dead-lettered
  /// or journal/store throw — is recorded in [hasRetryFailure]
  /// before returning/rethrowing, so it surfaces even if the
  /// retrying screen is already gone; a no-op retry of an id that
  /// is not dead-lettered attempted nothing and records nothing.
  Future<bool> retryDeadLetter(String envelopeId) async {
    bool requeued;
    try {
      requeued = await outbox.requeue(envelopeId);
    } catch (_) {
      _retryFailures.add(envelopeId);
      _notifyNoticeListeners();
      rethrow;
    }
    if (!requeued) return false;
    // Requeued: an earlier failed discard of this letter no longer
    // describes its state, even if it dead-letters again.
    _abandonFailures.remove(envelopeId);
    try {
      while (outbox.pending.containsKey(envelopeId)) {
        await outbox.flush(_attemptSend);
      }
    } catch (_) {
      _retryFailures.add(envelopeId);
      _notifyNoticeListeners();
      rethrow;
    }
    try {
      await _reconcileOutgoing();
    } catch (_) {
      // Seen-journal/store failure while finalizing: still a
      // failed retry outcome — record and notify like every
      // other, or a remounted screen stays stale.
      _retryFailures.add(envelopeId);
      _notifyNoticeListeners();
      rethrow;
    }
    _acceptedSeq.remove(envelopeId);
    // Gone from both pending and dead means acked — by this retry's
    // flush or a concurrent pass that delivered it first. Still dead
    // means it dead-lettered again.
    final accepted =
        !outbox.pending.containsKey(envelopeId) &&
        !outbox.dead.containsKey(envelopeId);
    if (accepted) {
      _clearSendFailure();
      _retryFailures.remove(envelopeId);
    } else {
      _retryFailures.add(envelopeId);
    }
    _notifyNoticeListeners();
    return accepted;
  }

  /// Permanently discard a dead-lettered envelope at the user's
  /// request (the escape hatch for a permanent refusal, where
  /// retrying the same envelope unchanged will keep failing).
  /// Returns false when the id is not dead-lettered (nothing
  /// journaled). On success the in-memory pending-outgoing record
  /// and failure reason are dropped BEFORE any reconcile could
  /// mistake the envelope's absence for acceptance — an abandoned
  /// message never becomes a bubble and is never claimed sent.
  /// Journal/store failures throw (entry stays dead, not lost) and
  /// are recorded in [hasAbandonFailure] before rethrowing, so the
  /// failure surfaces even if the confirming screen is already gone.
  Future<bool> abandonDeadLetter(String envelopeId) async {
    bool abandoned;
    try {
      abandoned = await outbox.abandon(envelopeId);
    } catch (_) {
      _abandonFailures.add(envelopeId);
      _notifyNoticeListeners();
      rethrow;
    }
    if (!abandoned) {
      // Not dead (unknown/pending/done): any recorded discard
      // failure for this id no longer describes a dead letter.
      _abandonFailures.remove(envelopeId);
      _notifyNoticeListeners();
      return false;
    }
    _abandonFailures.remove(envelopeId);
    _retryFailures.remove(envelopeId);
    _pendingOutgoing.remove(envelopeId);
    _lastFailure.remove(envelopeId);
    _acceptedSeq.remove(envelopeId);
    _clearSendFailure();
    _notifyNoticeListeners();
    return true;
  }

  String _nextId() =>
      _idGenerator?.call() ??
      '${identity.fingerprint.substring(0, 8)}-${_nowMs()}-${_counter++}';

  /// Seal [text] to the peer and enqueue it on the peer's queue.
  /// The outgoing bubble is added only after the relay accepts it.
  /// A failure (not queued, journal/store throw, relay did not
  /// accept) is recorded in [hasSendFailure] before rethrowing, so
  /// it surfaces even if the sending screen is already gone; an
  /// empty-text ArgumentError is a caller bug, not a send failure,
  /// and is not recorded. A message whose sealed envelope would
  /// exceed [maxEnvelopeBytes] throws [MessageTooLargeException]
  /// before anything is queued (recorded distinctly in
  /// [hasSendTooLargeFailure]): queueing it would only manufacture
  /// a dead letter the relay refuses permanently on every retry.
  Future<ChatMessage> send(String text) async {
    final trimmed = text.trim();
    if (trimmed.isEmpty) {
      throw ArgumentError('message text required');
    }
    try {
      final message = await _sendOnce(trimmed);
      _clearSendFailure();
      _notifyNoticeListeners();
      return message;
    } on MessageTooLargeException {
      _sendFailed = true;
      _sendTooLarge = true;
      _notifyNoticeListeners();
      rethrow;
    } catch (_) {
      _sendFailed = true;
      _sendTooLarge = false;
      _notifyNoticeListeners();
      rethrow;
    }
  }

  Future<ChatMessage> _sendOnce(String trimmed) async {
    // Cheap proof before sealing: the serialized envelope is
    // strictly larger than the plaintext's UTF-8 bytes (JSON
    // wrapper + GCM tag, then base64url expansion, then the
    // envelope JSON around it), and UTF-8 bytes are never fewer
    // than UTF-16 code units. So text at/over the cap in either
    // measure can never fit — refuse without sealing a huge
    // paste just to measure it. The exact check after sealing
    // below catches the boundary band under the cap.
    if (trimmed.length >= maxEnvelopeBytes ||
        utf8.encode(trimmed).length >= maxEnvelopeBytes) {
      throw MessageTooLargeException(limitBytes: maxEnvelopeBytes);
    }
    final envelope = sealAuthenticatedMessage(
      sender: identity,
      recipientPublicKeyB64: peerPublicKeyB64,
      messageId: _nextId(),
      plaintext: trimmed,
      random: _random,
    );
    final payload = envelope.serialize();
    final payloadBytes = utf8.encode(payload).length;
    if (payloadBytes > maxEnvelopeBytes) {
      // Exact boundary check, still before queueing: nothing is
      // journaled, no dead letter is manufactured.
      throw MessageTooLargeException(
        limitBytes: maxEnvelopeBytes,
        envelopeBytes: payloadBytes,
      );
    }
    if (!await outbox.enqueue(peerQueue, payload, envelope.id)) {
      // Id collision with a pending/dead/done envelope: the new text
      // was NOT queued. Never overwrite the earlier record or claim
      // this message sent.
      throw StateError('duplicate envelope id; message not queued');
    }
    if (_peerMode) {
      // Capture the outgoing record before any attempt, so a later
      // dead-letter retry (or flush-all delivery) can finalize the
      // bubble from the real composed text. In-memory only.
      _pendingOutgoing[envelope.id] = _PendingOutgoing(
        text: trimmed,
        atMs: _nowMs(),
        envelopeBytes: payload.length,
      );
    }
    await outbox.flush(_attemptSend);
    final finalized = await _reconcileOutgoing();
    if (outbox.pending.containsKey(envelope.id) ||
        outbox.dead.containsKey(envelope.id)) {
      // Record and failure reason stay for the retry affordance.
      throw StateError('relay did not accept envelope; kept in outbox');
    }
    // Accepted — by this flush or a concurrent pass that delivered
    // it first (relaySeq then simply unknown). Peer mode returns the
    // exact bubble that was added to [messages].
    final bubble =
        finalized[envelope.id] ??
        _messages.where((m) => m.id == envelope.id).firstOrNull;
    if (bubble != null) return bubble;
    // Self-loopback (myQueue == peerQueue): no outgoing bubble is
    // faked. The message appears only when poll() fetches the sealed
    // envelope back from the relay and opens it — the full
    // seal -> relay -> open path, visible end to end.
    return ChatMessage(
      id: envelope.id,
      text: trimmed,
      direction: ChatDirection.outgoing,
      atMs: _nowMs(),
      relaySeq: _acceptedSeq.remove(envelope.id),
      envelopeBytes: payload.length,
    );
  }

  /// Poll my queue, open what arrived, ack everything handled.
  /// Returns the newly opened incoming messages.
  ///
  /// Overlapping calls (initState refresh + manual refresh, a send's
  /// trailing poll, a future background poller) are serialized FIFO,
  /// one pass at a time — the same discipline as the outbox flush.
  /// Without it two passes can fetch the same batch before either
  /// acks: the second then double-counts duplicates/failedToOpen and
  /// acks ids it never handled, and completion order (hence which
  /// result a caller treats as freshest) is transport timing, not
  /// call order. A throwing pass reaches only its own caller; queued
  /// passes still run. Callers must await the returned future: the
  /// chain's onError consumes a dropped future's error, so dropping
  /// it silently swallows the failure (same contract as the outbox
  /// flush). A failure is recorded in [hasRefreshFailure] before
  /// rethrowing, so it surfaces even if the refreshing screen is
  /// already gone; a success clears it.
  Future<List<ChatMessage>> poll() {
    final run = _pollTail.then((_) => _pollOnce());
    _pollTail = run.then((_) {}, onError: (_) {});
    return run;
  }

  Future<List<ChatMessage>> _pollOnce() async {
    try {
      final opened = await _pollOnceInner();
      _refreshFailed = false;
      _notifyNoticeListeners();
      return opened;
    } catch (_) {
      _refreshFailed = true;
      _notifyNoticeListeners();
      rethrow;
    }
  }

  Future<List<ChatMessage>> _pollOnceInner() async {
    // A background flush may have delivered a pending outgoing
    // envelope since the last send/retry; finalize its bubble first.
    await _reconcileOutgoing();
    final batch = await transport.poll(myQueue);
    final opened = <ChatMessage>[];
    final ackIds = <String>[];
    for (final stored in batch) {
      ackIds.add(stored.id);
      SealedEnvelope envelope;
      try {
        envelope = SealedEnvelope.parse(stored.payload);
      } on EnvelopeException {
        failedToOpen++;
        continue;
      }
      try {
        final text = openAuthenticatedMessage(
          identity,
          envelope,
          expectedSenderPublicKeyB64: peerPublicKeyB64,
        ).text;
        if (!await seenJournal.checkAndRecord(envelope.id, _nowMs())) {
          duplicatesDropped++;
          continue;
        }
        final message = ChatMessage(
          id: envelope.id,
          text: text,
          direction: ChatDirection.incoming,
          atMs: _nowMs(),
          relaySeq: stored.seq,
          envelopeBytes: stored.payload.length,
        );
        _messages.add(message);
        opened.add(message);
      } on EnvelopeException {
        failedToOpen++;
      }
    }
    if (ackIds.isNotEmpty) await transport.ack(myQueue, ackIds);
    return opened;
  }
}
