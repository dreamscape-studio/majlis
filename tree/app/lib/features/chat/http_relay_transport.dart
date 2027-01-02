// HTTP RelayTransport against the tree/relay contract v1
// (relay/src/handler.ts): POST /v1/queues/{queue}/messages|poll|ack
// with a separately scoped Bearer token per operation
// (enqueue / poll / ack, M-010 section 8).
//
// This is the transport for the user's own relay endpoint.
// Startup selects it over the labelled local loopback when a
// valid relay config (endpoint + scoped tokens from the secure
// key store, Settings UI) is stored; peer pairing is still
// missing, so chat remains self-addressed until it lands.
// Nothing here hardcodes an endpoint or a token, and no account or
// provider is involved.
//
// The HTTP sender is injected so this file stays pure Dart (web-safe,
// unit-testable without sockets). relay_http_sender.dart provides the
// dart:io sender where available; a web sender is NOT TESTED / not
// implemented yet and fails loudly instead of silently falling back.
//
// NOT TESTED: a real deployed relay over the internet, provider
// durability, multi-device delivery. Verified locally against the
// tree/relay handler over loopback HTTP (see chat README).
import 'dart:convert';

import 'relay_transport.dart';

/// One HTTP request the transport wants sent. Headers carry the scoped
/// Bearer token: senders must never log them.
class RelayHttpRequest {
  const RelayHttpRequest({
    required this.method,
    required this.uri,
    required this.headers,
    required this.body,
  });

  final String method;
  final Uri uri;
  final Map<String, String> headers;
  final String body;
}

class RelayHttpResponse {
  const RelayHttpResponse({required this.status, required this.body});

  final int status;
  final String body;
}

/// Sends one request and returns the raw response. Implementations
/// throw on network failure; the transport wraps that as a retryable
/// NETWORK error without leaking request headers into the message.
typedef RelayHttpSender = Future<RelayHttpResponse> Function(
  RelayHttpRequest request,
);

/// Separately scoped relay tokens. Each scope can be rotated/revoked
/// on its own; a missing scope fails closed before any request is sent.
class RelayTokens {
  const RelayTokens({this.enqueue, this.poll, this.ack});

  final String? enqueue;
  final String? poll;
  final String? ack;

  String require(String scope) {
    final token = switch (scope) {
      'enqueue' => enqueue,
      'poll' => poll,
      'ack' => ack,
      _ => null,
    };
    if (token == null || token.isEmpty) {
      throw RelayTransportException(
        'UNAUTHORIZED',
        'no $scope token configured for this relay',
      );
    }
    return token;
  }
}

class HttpRelayTransport implements RelayTransport {
  HttpRelayTransport({
    required Uri baseUri,
    required this.tokens,
    required this._sender,
    int Function()? nowMs,
    this.maxPayloadBytes = relayMaxPayloadBytes,
  }) : _nowMs = nowMs ?? (() => DateTime.now().millisecondsSinceEpoch),
       baseUri = _validateBaseUri(baseUri);

  /// Relay origin (optionally with a path prefix), https only —
  /// plain http is accepted solely for loopback development endpoints
  /// so tokens and envelopes never cross a network in cleartext.
  final Uri baseUri;
  final RelayTokens tokens;
  final int maxPayloadBytes;
  final RelayHttpSender _sender;
  final int Function() _nowMs;

  static const contractVersion = '1';
  static final _queueName = RegExp(r'^[A-Za-z0-9._-]{1,128}$');
  static const _loopbackHosts = {'localhost', '127.0.0.1', '::1'};

  static Uri _validateBaseUri(Uri uri) {
    final isHttps = uri.scheme == 'https';
    final isLoopbackHttp =
        uri.scheme == 'http' && _loopbackHosts.contains(uri.host);
    if ((!isHttps && !isLoopbackHttp) ||
        uri.host.isEmpty ||
        uri.userInfo.isNotEmpty ||
        uri.hasQuery ||
        uri.hasFragment) {
      throw ArgumentError.value(
        uri,
        'baseUri',
        'relay endpoint must be https (http only for loopback), '
            'with no userinfo, query or fragment',
      );
    }
    // Normalize trailing slashes so path joining is unambiguous
    // and normalization is idempotent: stripping exactly one
    // left 'prefix//' -> 'prefix/', which a stored relay config
    // then failed its own canonical-form check against at
    // restart (review 2027-01-01).
    var path = uri.path;
    while (path.endsWith('/')) {
      path = path.substring(0, path.length - 1);
    }
    return uri.replace(path: path);
  }

  void _checkQueue(String queue) {
    if (!_queueName.hasMatch(queue)) {
      throw RelayTransportException('INVALID_QUEUE', 'invalid queue name');
    }
  }

  Uri _route(String queue, String action) => baseUri.replace(
    path: '${baseUri.path}/v1/queues/${Uri.encodeComponent(queue)}/$action',
  );

  Future<Map<String, Object?>> _post(
    String queue,
    String action,
    String scope,
    Map<String, Object?> body,
  ) async {
    final request = RelayHttpRequest(
      method: 'POST',
      uri: _route(queue, action),
      headers: {
        'content-type': 'application/json',
        'authorization': 'Bearer ${tokens.require(scope)}',
      },
      body: jsonEncode(body),
    );
    RelayHttpResponse response;
    try {
      response = await _sender(request);
    } on RelayTransportException {
      rethrow;
    } catch (_) {
      // Deliberately generic: sender errors may embed the request
      // (and its Authorization header); never propagate them.
      throw RelayTransportException(
        'NETWORK',
        'relay request failed before a response was received',
        retryable: true,
      );
    }
    Map<String, Object?> json;
    try {
      final decoded = jsonDecode(response.body);
      if (decoded is! Map) throw const FormatException('not an object');
      json = decoded.cast<String, Object?>();
    } on FormatException {
      throw RelayTransportException(
        'INVALID_RESPONSE',
        'relay returned a non-JSON response (HTTP ${response.status})',
        status: response.status,
        retryable: response.status >= 500,
      );
    }
    if (response.status < 200 || response.status >= 300) {
      final error = json['error'];
      if (error is Map) {
        throw RelayTransportException(
          '${error['code'] ?? 'RELAY_ERROR'}',
          '${error['message'] ?? 'relay error'}',
          status: response.status,
          retryable: error['retryable'] == true || response.status == 429,
        );
      }
      throw RelayTransportException(
        'RELAY_ERROR',
        'relay returned HTTP ${response.status}',
        status: response.status,
        retryable: response.status >= 500 || response.status == 429,
      );
    }
    if (json['contractVersion'] != contractVersion) {
      throw RelayTransportException(
        'CONTRACT_VERSION',
        'relay contract ${json['contractVersion']} != $contractVersion',
        status: response.status,
      );
    }
    return json;
  }

  @override
  Future<RelayMessage> enqueue(
    String queue,
    String payload, {
    String? idempotencyKey,
  }) async {
    _checkQueue(queue);
    if (payload.isEmpty) {
      throw RelayTransportException('INVALID_PAYLOAD', 'payload required');
    }
    if (utf8.encode(payload).length > maxPayloadBytes) {
      throw RelayTransportException(
        'PAYLOAD_TOO_LARGE',
        'payload exceeds $maxPayloadBytes bytes',
      );
    }
    final json = await _post(queue, 'messages', 'enqueue', {
      'payload': payload,
      'idempotencyKey': ?idempotencyKey,
    });
    final id = json['id'];
    final seq = json['seq'];
    if (id is! String || id.isEmpty || seq is! int) {
      throw RelayTransportException(
        'INVALID_RESPONSE',
        'enqueue response missing id/seq',
      );
    }
    // The contract returns id/seq/deduplicated/expiresAt only; the
    // payload is the one just sent (on dedup, the stored original —
    // same idempotency key, same envelope by construction).
    return RelayMessage(
      id: id,
      queue: queue,
      payload: payload,
      seq: seq,
      enqueuedAtMs: _nowMs(),
      deliveries: 0,
    );
  }

  @override
  Future<List<RelayMessage>> poll(String queue, {int maxBatch = 50}) async {
    _checkQueue(queue);
    if (maxBatch < 1 || maxBatch > 50) {
      throw RelayTransportException(
        'INVALID_REQUEST',
        'maxBatch must be 1..50',
      );
    }
    final json = await _post(queue, 'poll', 'poll', {'maxBatch': maxBatch});
    final raw = json['messages'];
    if (raw is! List) {
      throw RelayTransportException(
        'INVALID_RESPONSE',
        'poll response missing messages list',
      );
    }
    final out = <RelayMessage>[];
    for (final entry in raw) {
      if (entry is! Map) {
        throw RelayTransportException(
          'INVALID_RESPONSE',
          'poll message is not an object',
        );
      }
      final m = entry.cast<String, Object?>();
      final id = m['id'];
      final payload = m['payload'];
      final seq = m['seq'];
      final enqueuedAt = m['enqueuedAt'];
      final deliveries = m['deliveries'];
      if (id is! String ||
          payload is! String ||
          seq is! int ||
          enqueuedAt is! int ||
          deliveries is! int) {
        throw RelayTransportException(
          'INVALID_RESPONSE',
          'poll message missing id/payload/seq/enqueuedAt/deliveries',
        );
      }
      out.add(
        RelayMessage(
          id: id,
          queue: queue,
          payload: payload,
          seq: seq,
          enqueuedAtMs: enqueuedAt,
          deliveries: deliveries,
        ),
      );
    }
    return out;
  }

  @override
  Future<void> ack(String queue, List<String> ids) async {
    _checkQueue(queue);
    if (ids.isEmpty) return;
    await _post(queue, 'ack', 'ack', {'ids': ids});
  }
}
