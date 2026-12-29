// dart:io sender for HttpRelayTransport (Android/iOS/desktop/VM).
// Imported only through relay_http_sender.dart's conditional export,
// so web builds never see dart:io.
import 'dart:convert';
import 'dart:io';

import 'http_relay_transport.dart';

/// Creates a sender backed by one [HttpClient]. The caller owns the
/// transport's lifetime; the client is closed when [close] is called
/// on the returned object via [IoRelayHttpSender] if kept directly.
RelayHttpSender createDefaultRelayHttpSender({
  Duration timeout = const Duration(seconds: 15),
}) => IoRelayHttpSender(timeout: timeout).call;

class IoRelayHttpSender {
  IoRelayHttpSender({this.timeout = const Duration(seconds: 15)})
    : _client = HttpClient()..connectionTimeout = timeout;

  final Duration timeout;
  final HttpClient _client;

  Future<RelayHttpResponse> call(RelayHttpRequest request) async {
    final req = await _client
        .openUrl(request.method, request.uri)
        .timeout(timeout);
    request.headers.forEach(req.headers.set);
    req.write(request.body);
    final res = await req.close().timeout(timeout);
    final body = await res.transform(utf8.decoder).join().timeout(timeout);
    return RelayHttpResponse(status: res.statusCode, body: body);
  }

  void close() => _client.close(force: true);
}
