// Platform sender for HttpRelayTransport: dart:io where available,
// loud UnsupportedError elsewhere (web sender NOT TESTED / pending).
export 'relay_http_sender_stub.dart'
    if (dart.library.io) 'relay_http_sender_io.dart';
