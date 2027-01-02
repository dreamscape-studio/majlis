// Peer pairing UI: shows this device's pairing code (public
// key + fingerprint, safe to share) and accepts the peer's
// code into the secure key store (SecurePeerPairingStore).
// Saving or clearing takes effect at next app start, and only
// together with a configured relay does chat become peer chat —
// the screen says so, never claims the running chat switched.
//
// Pairing is not identity verification: whoever supplied the
// pasted code is who messages seal to. The restart note tells
// the user to compare fingerprints with the peer through a
// channel they trust. A corrupt stored pairing surfaces as a
// load failure with Clear as the explicit recovery (behind a
// confirmation: re-pairing needs the peer's code again);
// saving a fresh valid code over it is equally explicit. All text via
// AppLocalizations (peer* keys, 14 locales); codes and
// fingerprints are LTR identifiers even in RTL UI.
import 'package:flutter/material.dart';

import '../../l10n/generated/app_localizations.dart';
import 'secure_peer_pairing_store.dart';

class PeerPairingScreen extends StatefulWidget {
  const PeerPairingScreen({
    super.key,
    required this.store,
    required this.ownPublicKeyB64,
    required this.ownFingerprint,
  });

  final SecurePeerPairingStore store;

  /// This device's public key, for the shareable code and the
  /// refuse-own-code check.
  final String ownPublicKeyB64;
  final String ownFingerprint;

  @override
  State<PeerPairingScreen> createState() => _PeerPairingScreenState();
}

class _PeerPairingScreenState extends State<PeerPairingScreen> {
  final _code = TextEditingController();

  bool _loading = true;
  bool _busy = false;
  bool _clearDialogOpen = false;
  final _clearFocus = FocusNode();

  /// Fingerprint of the currently stored pairing, if any.
  String? _pairedFingerprint;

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
    _code.dispose();
    _clearFocus.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final pairing = await widget.store.load(
        ownPublicKeyB64: widget.ownPublicKeyB64,
      );
      if (!mounted) return;
      setState(() {
        _loading = false;
        _pairedFingerprint = pairing?.fingerprint;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _status = AppLocalizations.of(context).peerLoadFailed;
        _statusIsError = true;
      });
    }
  }

  Future<void> _save() async {
    final l10n = AppLocalizations.of(context);
    final PeerPairing pairing;
    try {
      pairing = PeerPairing.validated(
        _code.text,
        ownPublicKeyB64: widget.ownPublicKeyB64,
      );
    } on FormatException {
      setState(() {
        _status = l10n.peerInvalid;
        _statusIsError = true;
      });
      return;
    }
    setState(() => _busy = true);
    try {
      await widget.store.save(pairing);
      if (!mounted) return;
      setState(() {
        _busy = false;
        _pairedFingerprint = pairing.fingerprint;
        _code.clear();
        _status = l10n.peerSaved;
        _statusIsError = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _busy = false;
        _status = l10n.peerLoadFailed;
        _statusIsError = true;
      });
    }
  }

  /// Remove behind a confirmation: re-pairing needs the
  /// peer's code again, so a stray tap must not drop the
  /// pairing. Cancel/dismiss leaves the stored pairing
  /// untouched; the dialog starts on Cancel so an immediate
  /// Enter never confirms.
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
          title: Text(l10n.peerClear),
          content: Text(l10n.peerClearConfirmBody),
          actions: [
            TextButton(
              autofocus: hadFocus,
              onPressed: () => Navigator.of(dialogContext).pop(false),
              child: Text(l10n.cancel),
            ),
            TextButton(
              onPressed: () => Navigator.of(dialogContext).pop(true),
              child: Text(l10n.peerClear),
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
    SecurePeerPairingStore store,
  ) async {
    if (mounted) setState(() => _busy = true);
    try {
      await store.clear();
      if (!mounted) return;
      setState(() {
        _busy = false;
        _pairedFingerprint = null;
        _code.clear();
        _status = l10n.peerCleared;
        _statusIsError = false;
      });
    } catch (_) {
      if (!mounted) return;
      setState(() {
        _busy = false;
        _status = l10n.peerLoadFailed;
        _statusIsError = true;
      });
    }
  }

  /// Fingerprint in 8-char groups so a human can compare it
  /// against the peer's screen without losing their place.
  static String _grouped(String fingerprint) => [
    for (var i = 0; i < fingerprint.length; i += 8)
      fingerprint.substring(i, i + 8),
  ].join(' ');

  Widget _labelled(String label, String value) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(label, style: const TextStyle(fontWeight: FontWeight.bold)),
          const SizedBox(height: 4),
          SelectableText(
            value,
            textDirection: TextDirection.ltr,
            style: const TextStyle(fontFamily: 'monospace', fontSize: 13),
          ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l10n.peerPairingTitle)),
      body: _loading
          ? Center(
              child: CircularProgressIndicator(
                semanticsLabel: l10n.peerPairingTitle,
              ),
            )
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                _labelled(
                  l10n.peerYourCode,
                  pairingCodeFor(widget.ownPublicKeyB64),
                ),
                _labelled(
                  l10n.peerYourFingerprint,
                  _grouped(widget.ownFingerprint),
                ),
                if (_pairedFingerprint != null)
                  _labelled(
                    l10n.peerPairedFingerprint,
                    _grouped(_pairedFingerprint!),
                  ),
                Padding(
                  padding: const EdgeInsets.only(bottom: 16),
                  child: TextField(
                    controller: _code,
                    autocorrect: false,
                    enableSuggestions: false,
                    // Pairing codes are LTR identifiers even in RTL UI.
                    textDirection: TextDirection.ltr,
                    maxLines: 3,
                    decoration: InputDecoration(
                      labelText: l10n.peerCodeLabel,
                      border: const OutlineInputBorder(),
                    ),
                  ),
                ),
                Text(l10n.peerRestartNote),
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
                  child: Text(l10n.peerSave),
                ),
                const SizedBox(height: 8),
                OutlinedButton(
                  focusNode: _clearFocus,
                  onPressed: _busy ? null : _confirmClear,
                  child: Text(l10n.peerClear),
                ),
              ],
            ),
    );
  }
}
