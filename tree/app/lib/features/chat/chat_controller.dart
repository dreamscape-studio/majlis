// Chat wiring: compose -> seal to peer -> relay enqueue -> (peer)
// poll -> open -> display. This is the adapter that connects the UI to
// the E2EE envelope (sealed_envelope.dart) and the relay contract
// (relay_transport.dart); neither layer knows about widgets.
//
// Honest limits, inherited from the envelope v1 design:
// - No sender authentication: an opened message proves it was sealed
//   to this device, NOT who sealed it. Sender forgery is possible
//   until Nero's signing decision lands; the UI must not claim a
//   verified sender.
// - Replay: this controller remembers envelope ids it has opened in
//   this session and drops duplicates, but a replay after restart (or
//   to another device) is not prevented by this layer.
import 'dart:math';

import 'relay_transport.dart';
import 'sealed_envelope.dart';

enum ChatDirection { outgoing, incoming }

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
  }) : _nowMs = nowMs ?? (() => DateTime.now().millisecondsSinceEpoch);

  /// A self-conversation over the loopback relay: seal to this device's
  /// own key, enqueue to its own queue, poll and open it back. This is
  /// what the app ships until peer pairing + a real relay endpoint are
  /// wired; the UI labels it as a local loopback, never as a peer chat.
  factory ChatController.loopbackSelf({
    RelayTransport? transport,
    DeviceIdentity? identity,
  }) {
    final id = identity ?? DeviceIdentity.generate();
    return ChatController(
      transport: transport ?? LoopbackRelayTransport(),
      identity: id,
      peerPublicKeyB64: id.publicKeyB64,
      myQueue: 'device-${id.fingerprint.substring(0, 16)}',
      peerQueue: 'device-${id.fingerprint.substring(0, 16)}',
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
  final Set<String> _seenEnvelopeIds = {};
  int _counter = 0;

  /// Envelopes that failed to open (tampered / wrong recipient /
  /// malformed). Counted and acked so one poison message cannot block
  /// the queue; never displayed as if they were messages.
  int failedToOpen = 0;

  /// Duplicate envelope ids dropped this session (replay guard).
  int duplicatesDropped = 0;

  List<ChatMessage> get messages => List.unmodifiable(_messages);

  String _nextId() =>
      _idGenerator?.call() ??
      '${identity.fingerprint.substring(0, 8)}-${_nowMs()}-${_counter++}';

  /// Seal [text] to the peer and enqueue it on the peer's queue.
  /// The outgoing bubble is added only after the relay accepts it.
  Future<ChatMessage> send(String text) async {
    final trimmed = text.trim();
    if (trimmed.isEmpty) {
      throw ArgumentError('message text required');
    }
    final envelope = sealMessage(
      recipientPublicKeyB64: peerPublicKeyB64,
      messageId: _nextId(),
      plaintext: trimmed,
      random: _random,
    );
    final payload = envelope.serialize();
    final stored = await transport.enqueue(
      peerQueue,
      payload,
      idempotencyKey: envelope.id,
    );
    final message = ChatMessage(
      id: envelope.id,
      text: trimmed,
      direction: ChatDirection.outgoing,
      atMs: _nowMs(),
      relaySeq: stored.seq,
      envelopeBytes: payload.length,
    );
    if (myQueue != peerQueue) {
      _messages.add(message);
      _seenEnvelopeIds.add(envelope.id);
    }
    // Self-loopback (myQueue == peerQueue): no outgoing bubble is
    // faked. The message appears only when poll() fetches the sealed
    // envelope back from the relay and opens it — the full
    // seal -> relay -> open path, visible end to end.
    return message;
  }

  /// Poll my queue, open what arrived, ack everything handled.
  /// Returns the newly opened incoming messages.
  Future<List<ChatMessage>> poll() async {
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
      if (_seenEnvelopeIds.contains(envelope.id)) {
        duplicatesDropped++;
        continue;
      }
      try {
        final text = openMessage(identity, envelope);
        _seenEnvelopeIds.add(envelope.id);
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
