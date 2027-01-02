// Relay configuration UI: endpoint + separately scoped tokens
// into the secure key store (SecureRelayConfigStore). Saving or
// clearing takes effect at next app start, when startup selects
// HttpRelayTransport over the labelled local loopback — the
// screen says so, never claims the running chat switched live.
//
// Tokens are obscured fields; a stored config prefills them
// (obscured) so rotation is edit-one-field. A corrupt stored
// record surfaces as a load failure with Clear as the explicit
// recovery (behind a confirmation: the stored endpoint and
// tokens are gone for good and must be re-entered); saving a
// fresh valid config over it is equally
// explicit. Validation errors are generic and never echo a
// token. All text via AppLocalizations (relay* keys, 14 locales).
import 'package:flutter/material.dart';

import '../../l10n/generated/app_localizations.dart';
import 'secure_relay_config_store.dart';

class RelayConfigScreen extends StatefulWidget {
  const RelayConfigScreen({super.key, required this.store});

  final SecureRelayConfigStore store;

  @override
  State<RelayConfigScreen> createState() => _RelayConfigScreenState();
}

class _RelayConfigScreenState extends State<RelayConfigScreen> {
  final _endpoint = TextEditingController();
  final _enqueue = TextEditingController();
  final _poll = TextEditingController();
  final _ack = TextEditingController();

  bool _loading = true;
  bool _busy = false;
  bool _clearDialogOpen = false;
  final _clearFocus = FocusNode();

  /// Localized status/error line, live-region announced.
  String? _status;
  bool _statusIsError = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _endpoint.dispose();
    _enqueue.dispose();
    _poll.dispose();
    _ack.dispose();
    _clearFocus.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final config = await widget.store.load();
      if (!mounted) return;
      setState(() {
        _loading = false;
        if (config != null) {
          _endpoint.text = config.endpoint.toString();
          _enqueue.text = config.tokens.enqueue ?? '';
          _poll.text = config.tokens.poll ?? '';
          _ack.text = config.tokens.ack ?? '';
        }
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _status = AppLocalizations.of(context).relayLoadFailed;
        _statusIsError = true;
      });
    }
  }

  Future<void> _save() async {
    final l10n = AppLocalizations.of(context);
    final RelayConfig config;
    try {
      config = RelayConfig.validated(
        endpoint: _endpoint.text,
        enqueueToken: _enqueue.text,
        pollToken: _poll.text,
        ackToken: _ack.text,
      );
    } on FormatException {
      setState(() {
        _status = l10n.relayInvalid;
        _statusIsError = true;
      });
      return;
    }
    setState(() => _busy = true);
    try {
      await widget.store.save(config);
      if (!mounted) return;
      setState(() {
        _busy = false;
        // Show the normalized endpoint actually stored.
        _endpoint.text = config.endpoint.toString();
        _status = l10n.relaySaved;
        _statusIsError = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _busy = false;
        _status = l10n.relayLoadFailed;
        _statusIsError = true;
      });
    }
  }

  /// Clear behind a confirmation: the stored endpoint and
  /// tokens cannot be recovered from the app, so a stray tap
  /// must not wipe them. Cancel/dismiss leaves the stored
  /// config and the fields untouched; the dialog starts on
  /// Cancel so an immediate Enter never confirms.
  Future<void> _confirmClear() async {
    if (_busy || _clearDialogOpen) return;
    final l10n = AppLocalizations.of(context);
    // Captured before the await: the dialog route can outlive
    // this screen, and a confirmed clear must still land in
    // the store rather than die with the State.
    final store = widget.store;
    // Only a keyboard-focused Clear gets dialog autofocus
    // (safe-default Cancel); touch/semantics opening does
    // not steal focus, matching the dead-letter dialog.
    final hadFocus = _clearFocus.hasFocus;
    _clearDialogOpen = true;
    bool? confirmed;
    try {
      confirmed = await showDialog<bool>(
        context: context,
        builder: (dialogContext) => AlertDialog(
          title: Text(l10n.relayClear),
          content: Text(l10n.relayClearConfirmBody),
          actions: [
            TextButton(
              autofocus: hadFocus,
              onPressed: () => Navigator.of(dialogContext).pop(false),
              child: Text(l10n.cancel),
            ),
            TextButton(
              onPressed: () => Navigator.of(dialogContext).pop(true),
              child: Text(l10n.relayClear),
            ),
          ],
        ),
      );
    } finally {
      _clearDialogOpen = false;
    }
    if (confirmed == true) await _clear(l10n, store);
  }

  Future<void> _clear(
    AppLocalizations l10n,
    SecureRelayConfigStore store,
  ) async {
    if (mounted) setState(() => _busy = true);
    try {
      await store.clear();
      if (!mounted) return;
      setState(() {
        _busy = false;
        _endpoint.clear();
        _enqueue.clear();
        _poll.clear();
        _ack.clear();
        _status = l10n.relayCleared;
        _statusIsError = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _busy = false;
        _status = l10n.relayLoadFailed;
        _statusIsError = true;
      });
    }
  }

  Widget _field(
    TextEditingController controller,
    String label, {
    bool obscure = false,
  }) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: TextField(
        controller: controller,
        obscureText: obscure,
        autocorrect: false,
        enableSuggestions: false,
        // Endpoint and tokens are LTR identifiers even in RTL UI.
        textDirection: TextDirection.ltr,
        keyboardType: obscure
            ? TextInputType.visiblePassword
            : TextInputType.url,
        decoration: InputDecoration(
          labelText: label,
          border: const OutlineInputBorder(),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l10n.relayConfigTitle)),
      body: _loading
          ? Center(
              child: CircularProgressIndicator(
                semanticsLabel: l10n.relayConfigTitle,
              ),
            )
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                _field(_endpoint, l10n.relayEndpoint),
                _field(_enqueue, l10n.relayEnqueueToken, obscure: true),
                _field(_poll, l10n.relayPollToken, obscure: true),
                _field(_ack, l10n.relayAckToken, obscure: true),
                Text(l10n.relayRestartNote),
                const SizedBox(height: 16),
                if (_status != null) ...[
                  Semantics(
                    liveRegion: true,
                    child: Text(
                      _status!,
                      style: TextStyle(
                        color: _statusIsError
                            ? const Color(0xFFFF8A80)
                            : const Color(0xFFFFE9A8),
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                ],
                FilledButton(
                  onPressed: _busy ? null : _save,
                  child: Text(l10n.relaySave),
                ),
                const SizedBox(height: 8),
                OutlinedButton(
                  focusNode: _clearFocus,
                  onPressed: _busy ? null : _confirmClear,
                  child: Text(l10n.relayClear),
                ),
              ],
            ),
    );
  }
}
