// HttpRelayTransport against the tree/relay contract v1 shapes
// (relay/src/handler.ts). Fake sender for contract/error mapping,
// plus one real loopback HTTP roundtrip through the dart:io sender.
// A deployed relay over the internet remains NOT TESTED.
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:majlis_app/features/chat/http_relay_transport.dart';
import 'package:majlis_app/features/chat/relay_http_sender_io.dart';
import 'package:majlis_app/features/chat/relay_transport.dart';

// Test-only tokens, invented for this suite; no real secret involved.
const _tokens = RelayTokens(
  enqueue: 'test-enqueue-token',
  poll: 'test-poll-token',
  ack: 'test-ack-token',
);

class _Fake {
  _Fake(this.responder);
  final RelayHttpResponse Function(RelayHttpRequest) responder;
  final List<RelayHttpRequest> requests = [];

  Future<RelayHttpResponse> call(RelayHttpRequest request) async {
    requests.add(request);
    return responder(request);
  }
}

RelayHttpResponse _json(int status, Map<String, Object?> body) =>
    RelayHttpResponse(status: status, body: jsonEncode(body));

HttpRelayTransport _transport(
  _Fake fake, {
  Uri? baseUri,
  RelayTokens tokens = _tokens,
}) => HttpRelayTransport(
  baseUri: baseUri ?? Uri.parse('https://relay.example'),
  tokens: tokens,
  sender: fake.call,
  nowMs: () => 4242,
);

void main() {
  group('HttpRelayTransport contract v1', () {
    test(
      'enqueue posts payload + idempotency key with enqueue token',
      () async {
        final fake = _Fake(
          (_) => _json(201, {
            'contractVersion': '1',
            'id': 'msg-1',
            'seq': 7,
            'deduplicated': false,
            'expiresAt': 9999,
          }),
        );
        final stored = await _transport(fake)
            .enqueue('peer-queue', '{"v":1}', idempotencyKey: 'env-1');
        expect(stored.id, 'msg-1');
        expect(stored.seq, 7);
        expect(stored.payload, '{"v":1}');
        expect(stored.enqueuedAtMs, 4242);
        final req = fake.requests.single;
        expect(req.method, 'POST');
        expect(
          req.uri.toString(),
          'https://relay.example/v1/queues/peer-queue/messages',
        );
        expect(req.headers['authorization'], 'Bearer test-enqueue-token');
        expect(jsonDecode(req.body), {
          'payload': '{"v":1}',
          'idempotencyKey': 'env-1',
        });
      },
    );

    test('deduplicated enqueue (HTTP 200) is accepted', () async {
      final fake = _Fake(
        (_) => _json(200, {
          'contractVersion': '1',
          'id': 'msg-1',
          'seq': 7,
          'deduplicated': true,
          'expiresAt': 9999,
        }),
      );
      final stored = await _transport(fake).enqueue('q', 'p');
      expect(stored.id, 'msg-1');
      expect(jsonDecode(fake.requests.single.body), {'payload': 'p'});
    });

    test('poll parses messages and uses the poll token', () async {
      final fake = _Fake(
        (_) => _json(200, {
          'contractVersion': '1',
          'messages': [
            {
              'id': 'msg-1',
              'seq': 3,
              'payload': 'sealed',
              'idempotencyKey': 'env-1',
              'enqueuedAt': 1111,
              'expiresAt': 2222,
              'deliveries': 2,
            },
          ],
          'expiredDropped': 0,
        }),
      );
      final batch = await _transport(fake).poll('my-queue', maxBatch: 10);
      expect(batch.single.payload, 'sealed');
      expect(batch.single.enqueuedAtMs, 1111);
      expect(batch.single.deliveries, 2);
      expect(
        fake.requests.single.headers['authorization'],
        'Bearer test-poll-token',
      );
      expect(jsonDecode(fake.requests.single.body), {'maxBatch': 10});
    });

    test('ack posts ids with ack token; empty ack sends nothing', () async {
      final fake = _Fake(
        (_) => _json(200, {
          'contractVersion': '1',
          'acked': ['msg-1'],
          'missing': <String>[],
        }),
      );
      final transport = _transport(fake);
      await transport.ack('my-queue', []);
      expect(fake.requests, isEmpty);
      await transport.ack('my-queue', ['msg-1']);
      expect(fake.requests.single.uri.path, '/v1/queues/my-queue/ack');
      expect(
        fake.requests.single.headers['authorization'],
        'Bearer test-ack-token',
      );
    });

    test('relay error maps code/status/retryable (429 QUEUE_FULL)', () async {
      final fake = _Fake(
        (_) => _json(429, {
          'contractVersion': '1',
          'error': {
            'code': 'QUEUE_FULL',
            'message': 'queue is full',
            'retryable': true,
          },
        }),
      );
      await expectLater(
        _transport(fake).enqueue('q', 'p'),
        throwsA(
          isA<RelayTransportException>()
              .having((e) => e.code, 'code', 'QUEUE_FULL')
              .having((e) => e.status, 'status', 429)
              .having((e) => e.retryable, 'retryable', isTrue),
        ),
      );
    });

    test('401 UNAUTHORIZED is not retryable', () async {
      final fake = _Fake(
        (_) => _json(401, {
          'contractVersion': '1',
          'error': {
            'code': 'UNAUTHORIZED',
            'message': 'missing or invalid token for this scope',
            'retryable': false,
          },
        }),
      );
      await expectLater(
        _transport(fake).poll('q'),
        throwsA(
          isA<RelayTransportException>()
              .having((e) => e.code, 'code', 'UNAUTHORIZED')
              .having((e) => e.retryable, 'retryable', isFalse),
        ),
      );
    });

    test('missing scope token fails closed before any request', () async {
      final fake = _Fake((_) => _json(200, {'contractVersion': '1'}));
      final transport = _transport(
        fake,
        tokens: const RelayTokens(enqueue: 'test-enqueue-token'),
      );
      await expectLater(
        transport.poll('q'),
        throwsA(
          isA<RelayTransportException>().having(
            (e) => e.code,
            'code',
            'UNAUTHORIZED',
          ),
        ),
      );
      expect(fake.requests, isEmpty);
    });

    test('network failure wraps as retryable NETWORK, no token leak', () async {
      final transport = HttpRelayTransport(
        baseUri: Uri.parse('https://relay.example'),
        tokens: _tokens,
        sender: (req) async =>
            throw StateError('boom ${req.headers['authorization']}'),
      );
      await expectLater(
        transport.enqueue('q', 'p'),
        throwsA(
          isA<RelayTransportException>()
              .having((e) => e.code, 'code', 'NETWORK')
              .having((e) => e.retryable, 'retryable', isTrue)
              .having(
                (e) => e.toString().contains('test-enqueue-token'),
                'leaks token',
                isFalse,
              ),
        ),
      );
    });

    test('malformed success body and contract mismatch are rejected', () async {
      final badJson = _Fake(
        (_) => const RelayHttpResponse(status: 200, body: 'not json'),
      );
      await expectLater(
        _transport(badJson).poll('q'),
        throwsA(
          isA<RelayTransportException>().having(
            (e) => e.code,
            'code',
            'INVALID_RESPONSE',
          ),
        ),
      );
      final wrongVersion = _Fake(
        (_) => _json(200, {'contractVersion': '2', 'messages': []}),
      );
      await expectLater(
        _transport(wrongVersion).poll('q'),
        throwsA(
          isA<RelayTransportException>().having(
            (e) => e.code,
            'code',
            'CONTRACT_VERSION',
          ),
        ),
      );
      final missingFields = _Fake(
        (_) => _json(200, {
          'contractVersion': '1',
          'messages': [
            {'id': 'msg-1'},
          ],
        }),
      );
      await expectLater(
        _transport(missingFields).poll('q'),
        throwsA(
          isA<RelayTransportException>().having(
            (e) => e.code,
            'code',
            'INVALID_RESPONSE',
          ),
        ),
      );
    });

    test('invalid queue / empty / oversize payload send nothing', () async {
      final fake = _Fake((_) => _json(201, {'contractVersion': '1'}));
      final transport = _transport(fake);
      await expectLater(
        transport.enqueue('bad queue!', 'p'),
        throwsA(
          isA<RelayTransportException>().having(
            (e) => e.code,
            'code',
            'INVALID_QUEUE',
          ),
        ),
      );
      await expectLater(
        transport.enqueue('q', ''),
        throwsA(
          isA<RelayTransportException>().having(
            (e) => e.code,
            'code',
            'INVALID_PAYLOAD',
          ),
        ),
      );
      await expectLater(
        transport.enqueue('q', 'x' * (256 * 1024 + 1)),
        throwsA(
          isA<RelayTransportException>().having(
            (e) => e.code,
            'code',
            'PAYLOAD_TOO_LARGE',
          ),
        ),
      );
      await expectLater(
        transport.poll('q', maxBatch: 51),
        throwsA(
          isA<RelayTransportException>().having(
            (e) => e.code,
            'code',
            'INVALID_REQUEST',
          ),
        ),
      );
      expect(fake.requests, isEmpty);
    });

    test('endpoint must be https except loopback; prefix path kept', () {
      final fake = _Fake((_) => _json(200, {'contractVersion': '1'}));
      expect(
        () => _transport(fake, baseUri: Uri.parse('http://relay.example')),
        throwsArgumentError,
      );
      expect(
        () => _transport(
          fake,
          baseUri: Uri.parse('https://user:pass@relay.example'),
        ),
        throwsArgumentError,
      );
      // Loopback http is allowed for local development only.
      _transport(fake, baseUri: Uri.parse('http://127.0.0.1:8787'));
      final prefixed = _transport(
        fake,
        baseUri: Uri.parse('https://relay.example/majlis/'),
      );
      expect(prefixed.baseUri.path, '/majlis');
    });
  });

  group('IoRelayHttpSender (real loopback HTTP)', () {
    test('enqueue/poll/ack roundtrip against a local HTTP server', () async {
      final seen = <String>[];
      final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
      addTearDown(() => server.close(force: true));
      server.listen((req) async {
        final body = await utf8.decoder.bind(req).join();
        seen.add(
          '${req.method} ${req.uri.path} '
          '${req.headers.value('authorization')} $body',
        );
        req.response.headers.contentType = ContentType.json;
        if (req.uri.path.endsWith('/messages')) {
          req.response.statusCode = 201;
          req.response.write(
            jsonEncode({
              'contractVersion': '1',
              'id': 'msg-9',
              'seq': 1,
              'deduplicated': false,
              'expiresAt': 9999,
            }),
          );
        } else if (req.uri.path.endsWith('/poll')) {
          req.response.write(
            jsonEncode({
              'contractVersion': '1',
              'messages': [
                {
                  'id': 'msg-9',
                  'seq': 1,
                  'payload': 'sealed',
                  'enqueuedAt': 1111,
                  'deliveries': 1,
                },
              ],
              'expiredDropped': 0,
            }),
          );
        } else {
          req.response.write(
            jsonEncode({
              'contractVersion': '1',
              'acked': ['msg-9'],
              'missing': <String>[],
            }),
          );
        }
        await req.response.close();
      });
      final sender = IoRelayHttpSender();
      addTearDown(sender.close);
      final transport = HttpRelayTransport(
        baseUri: Uri.parse('http://127.0.0.1:${server.port}'),
        tokens: _tokens,
        sender: sender.call,
      );
      final stored = await transport.enqueue(
        'peer',
        'sealed',
        idempotencyKey: 'env-9',
      );
      expect(stored.id, 'msg-9');
      final batch = await transport.poll('peer');
      expect(batch.single.payload, 'sealed');
      await transport.ack('peer', ['msg-9']);
      expect(seen.length, 3);
      expect(seen[0], contains('Bearer test-enqueue-token'));
      expect(seen[1], contains('Bearer test-poll-token'));
      expect(seen[2], contains('Bearer test-ack-token'));
    });
  });
}
