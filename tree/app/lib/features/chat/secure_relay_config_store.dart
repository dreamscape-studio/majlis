// Relay configuration (endpoint + separately scoped tokens) over
// the device KeyStore — the missing piece README named for real
// peer chat: the user enters their own relay endpoint and the
// enqueue/poll/ack tokens in Settings, they persist only in the
// OS credential store, and startup selects HttpRelayTransport
// over the labelled local loopback when a valid config exists.
//
// Fail-closed rules, pinned by
// test/features/chat/relay_config_test.dart:
//  * Validation is the transport's own: the endpoint must pass
//    HttpRelayTransport's https-only (http loopback-only), no
//    userinfo/query/fragment rules, normalized exactly as the
//    transport normalizes it — config and transport cannot drift.
//  * All three scoped tokens are required, printable ASCII with
//    no whitespace (a Bearer token with a space or control
//    character is a paste error, never sent), bounded length.
//    Error messages never echo a token value.
//  * A stored record that does not parse strictly (bad JSON,
//    wrong version, missing/extra fields, invalid endpoint or
//    token) throws on load and is never silently replaced or
//    treated as "no relay": startup then stays on the labelled
//    loopback and Settings surfaces the failure with Clear as
//    the explicit recovery. Saving a fresh valid config over a
//    corrupt record is the user's explicit act in Settings.
//  * Save writes then reads back byte-exact before returning,
//    so a store that acknowledges a write it did not keep is
//    caught here. Clear deletes then verifies absence.
//  * Operations on one instance serialize. Cross-process races
//    and real-device secure storage are NOT TESTED, same limit
//    as the identity/journal stores. Zero new dependencies.
import 'dart:convert';

import '../security/secure_key_store.dart';
import 'http_relay_transport.dart';

/// A validated relay configuration: normalized [endpoint] plus
/// the three scoped [tokens], all present.
class RelayConfig {
  RelayConfig._(this.endpoint, this.tokens);

  /// Validates raw user input. Throws [FormatException] with a
  /// generic message (never echoing a token) on any problem.
  factory RelayConfig.validated({
    required String endpoint,
    required String enqueueToken,
    required String pollToken,
    required String ackToken,
  }) {
    final endpointText = endpoint.trim();
    if (endpointText.isEmpty || endpointText.length > 2048) {
      throw const FormatException('relay endpoint is missing or too long');
    }
    final uri = Uri.tryParse(endpointText);
    if (uri == null) {
      throw const FormatException('relay endpoint is not a valid URL');
    }
    final tokens = RelayTokens(
      enqueue: _validateToken(enqueueToken, 'enqueue'),
      poll: _validateToken(pollToken, 'poll'),
      ack: _validateToken(ackToken, 'ack'),
    );
    final Uri normalized;
    try {
      // The transport is the single validator/normalizer; the
      // sender is never called by construction.
      normalized = HttpRelayTransport(
        baseUri: uri,
        tokens: tokens,
        sender: (_) async =>
            throw StateError('validation sender must never be called'),
      ).baseUri;
    } on ArgumentError {
      throw const FormatException(
        'relay endpoint must be https (http only for loopback), '
        'with no userinfo, query or fragment',
      );
    }
    return RelayConfig._(normalized, tokens);
  }

  static final _tokenShape = RegExp(r'^[\x21-\x7E]{1,4096}$');

  static String _validateToken(String token, String scope) {
    final trimmed = token.trim();
    if (!_tokenShape.hasMatch(trimmed)) {
      throw FormatException(
        'relay $scope token is missing or contains whitespace/control '
        'characters',
      );
    }
    return trimmed;
  }

  final Uri endpoint;
  final RelayTokens tokens;
}

class SecureRelayConfigStore {
  SecureRelayConfigStore(this._keyStore);

  /// Dotted key; key-store keys match `^[a-z][a-z0-9._-]{0,127}$`.
  static const String storageKey = 'relay.config.v1';

  static const int _recordVersion = 1;

  final KeyStore _keyStore;

  /// Tail of the serialized operation chain; a failed attempt
  /// propagates to its own caller only.
  Future<void> _tail = Future<void>.value();

  Future<T> _serialized<T>(Future<T> Function() op) {
    final run = _tail.then((_) => op());
    _tail = run.then((_) {}, onError: (_) {});
    return run;
  }

  /// The stored config, or null when none was ever saved.
  /// Throws on a corrupt record or store failure — never
  /// silently reports "no relay configured".
  Future<RelayConfig?> load() => _serialized(() async {
    final stored = await _keyStore.read(storageKey);
    if (stored == null) return null;
    return _parse(stored);
  });

  Future<void> save(RelayConfig config) => _serialized(() async {
    final record = _serialize(config);
    await _keyStore.write(storageKey, record);
    final readBack = await _keyStore.read(storageKey);
    if (readBack != record) {
      throw StateError(
        'relay config write was not kept by the key store; '
        'refusing to claim the relay is configured',
      );
    }
  });

  Future<void> clear() => _serialized(() async {
    await _keyStore.delete(storageKey);
    if (await _keyStore.read(storageKey) != null) {
      throw StateError(
        'relay config delete was not kept by the key store; '
        'the stored tokens may still be present',
      );
    }
  });

  String _serialize(RelayConfig config) => jsonEncode({
    'v': _recordVersion,
    'endpoint': config.endpoint.toString(),
    'enqueue': config.tokens.enqueue,
    'poll': config.tokens.poll,
    'ack': config.tokens.ack,
  });

  RelayConfig _parse(String stored) {
    Object? decoded;
    try {
      decoded = jsonDecode(stored);
    } on FormatException {
      throw const FormatException(
        'stored relay config is not JSON; refusing to treat it as absent',
      );
    }
    if (decoded is! Map<String, dynamic> ||
        decoded.length != 5 ||
        decoded['v'] != _recordVersion ||
        decoded['endpoint'] is! String ||
        decoded['enqueue'] is! String ||
        decoded['poll'] is! String ||
        decoded['ack'] is! String) {
      throw const FormatException(
        'stored relay config record is malformed; '
        'refusing to treat it as absent',
      );
    }
    // Re-validate through the same path as user input, and
    // require the stored endpoint to already be normalized:
    // a non-normalized record was not written by this store.
    final config = RelayConfig.validated(
      endpoint: decoded['endpoint'] as String,
      enqueueToken: decoded['enqueue'] as String,
      pollToken: decoded['poll'] as String,
      ackToken: decoded['ack'] as String,
    );
    if (config.endpoint.toString() != decoded['endpoint'] ||
        config.tokens.enqueue != decoded['enqueue'] ||
        config.tokens.poll != decoded['poll'] ||
        config.tokens.ack != decoded['ack']) {
      throw const FormatException(
        'stored relay config record is not in canonical form; '
        'refusing to treat it as absent',
      );
    }
    return config;
  }
}
