// Web sender placeholder: no fetch-based sender is implemented yet.
// Fail loudly — never silently fall back to the loopback transport,
// which would fake peer delivery. NOT TESTED on web.
import 'http_relay_transport.dart';

RelayHttpSender createDefaultRelayHttpSender({
  Duration timeout = const Duration(seconds: 15),
}) {
  throw UnsupportedError(
    'HTTP relay sender is not implemented on this platform yet',
  );
}
