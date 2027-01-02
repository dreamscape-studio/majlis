// Majlis chat screen: compose/list over ChatController, which seals
// to the peer, enqueues on the relay, polls and opens. Navy-gold,
// Simple surface by default; Pro mode adds envelope diagnostics
// under each bubble. All UI text via AppLocalizations (chat* keys).
// Q07: the message count is a MajlisOdometerCounter fed only by
// controller.messages.length (real opened messages on this device,
// never a seeded/invented number); it rolls when send/poll changes
// that length and snaps under reduced motion (component contract).
// The loopback notice is always visible in the shipped self-chat so
// nobody mistakes it for a paired peer conversation, and nothing here
// claims a verified sender (envelope v1 has no sender authentication
// until Nero's signing decision).
import 'package:flutter/material.dart';

import '../../l10n/generated/app_localizations.dart';
import '../design/liquid_glass.dart';
import '../design/odometer_counter.dart';
import 'chat_controller.dart';

class ChatScreen extends StatefulWidget {
  const ChatScreen({
    super.key,
    required this.controller,
    this.proMode = false,
    this.showLoopbackNotice = true,
    this.showRelayNotice = false,
    this.showPeerNotice = false,
  });

  final ChatController controller;

  /// Pro diagnostics: relay sequence + sealed-envelope size per bubble,
  /// and the failed-to-open count. Simple mode hides all of it.
  final bool proMode;
  final bool showLoopbackNotice;

  /// Configured-relay notice instead of the loopback one: the
  /// transport is the user's own relay, still sealed on-device
  /// and still self-addressed until a peer is paired.
  final bool showRelayNotice;

  /// Paired-peer notice: a peer public key is paired AND the
  /// configured relay carries the envelopes. Wins over the
  /// relay/loopback notices when set.
  final bool showPeerNotice;

  @override
  State<ChatScreen> createState() => _ChatScreenState();
}

/// Dead-letter Retry/Discard style: keyboard focus must be VISIBLE,
/// not only operable. A focused action gets a 2dp gold ring plus a
/// gold overlay; unfocused keeps a transparent ring of the same
/// width so focus never shifts layout. Space/Enter activation is
/// the TextButton default (ActivateIntent) and is pinned by test.
final ButtonStyle _deadLetterActionStyle = ButtonStyle(
  shape: const WidgetStatePropertyAll(StadiumBorder()),
  side: WidgetStateProperty.resolveWith(
    (states) => BorderSide(
      color: states.contains(WidgetState.focused)
          ? MajlisGlass.gold
          : Colors.transparent,
      width: 2,
    ),
  ),
  overlayColor: WidgetStateProperty.resolveWith(
    (states) => states.contains(WidgetState.focused)
        ? MajlisGlass.gold.withValues(alpha: 0.18)
        : null,
  ),
);

/// A busy flight's screen state while its controller is
/// swapped away: the flight token plus the frozen dead-letter
/// snapshot it owns, restored verbatim on swap-back.
class _StashedFlight {
  const _StashedFlight({
    required this.flight,
    required this.retryingId,
    required this.deadSnapshot,
    required this.deadFailureSnapshot,
  });

  final Object flight;
  final String? retryingId;
  final List<String>? deadSnapshot;
  final Map<String, DeadLetterFailure?>? deadFailureSnapshot;
}

class _ChatScreenState extends State<ChatScreen> {
  final _compose = TextEditingController();
  bool _busy = false;
  bool _sendFailed = false;

  /// The standing send failure is the too-large refusal: show
  /// the shorten-it notice, not generic could-not-send.
  bool _sendTooLarge = false;
  bool _retryFailed = false;
  bool _abandonFailed = false;
  bool _refreshFailed = false;

  /// A refresh poll is in flight. Further refresh taps do not stack
  /// concurrent polls (whose completion order could resurrect a
  /// stale failure notice over a fresher success, or vice versa);
  /// they set [_refreshAgain] so exactly one trailing refresh runs
  /// after the current one, fetching anything that arrived after
  /// the in-flight poll's snapshot.
  bool _refreshing = false;
  bool _refreshAgain = false;
  String? _retryingId;

  /// Identity of the send/retry flight that currently owns
  /// [_busy] and the dead-letter snapshot. A controller swap
  /// stashes it under its own controller (the flight belongs
  /// to the old conversation and keeps running in the
  /// background, held on its controller), so when that flight
  /// lands while another conversation is shown it must not
  /// clear a newer flight's busy state, resurrect its notices
  /// on the new conversation, clear a draft typed for it, or
  /// poll it. Swapping back before it lands restores the same
  /// token, busy state and snapshot, so its outcome settles
  /// on its own conversation exactly as if the round-trip had
  /// not happened; swapping back after it landed re-seeds the
  /// held notices (and any local-only notice recorded below).
  /// Comparing controllers alone is not enough: a flight that
  /// landed while swapped away must not look current again
  /// just because its controller is bound again.
  Object? _busyFlight;

  /// Busy flights swapped away from, keyed by controller
  /// identity, restored on swap-back if still in flight. An
  /// outcome landing while swapped away removes its entry, so
  /// a settled flight's busy/snapshot can never resurrect.
  final Map<ChatController, _StashedFlight> _stashedFlights = {};

  /// Screen-local failure notices with no controller-held
  /// record: a no-op retry/discard of an id no longer dead
  /// attempted nothing, so the controller records nothing,
  /// yet the user who tapped must still be told. Keyed by
  /// controller identity so the notice survives a swap
  /// round-trip (including an outcome landing while another
  /// conversation is shown) without ever leaking onto it.
  /// A poll resolves nothing about the attempt, so refresh
  /// and held-notice re-derivation preserve these; a resolving
  /// send/retry/discard outcome on that controller clears
  /// them. They die with this screen: a remount does not
  /// resurrect a no-op notice.
  final Set<ChatController> _localRetryNotices = {};
  final Set<ChatController> _localAbandonNotices = {};

  /// Compose drafts swapped away from, keyed by controller
  /// identity: a draft belongs to the conversation it was
  /// typed for, so a swap must neither carry it into the new
  /// conversation (one tap would send it there) nor destroy
  /// it. Restored verbatim (text and selection) on swap-back;
  /// the IME composing region is committed (cleared) at stash
  /// time, because a composition cannot survive typing in the
  /// other conversation — restoring the stale span into a new
  /// IME session could make the next keystroke replace it.
  /// A send that lands accepted while swapped away removes
  /// its own text from the stash, so the sent message never
  /// resurrects as a draft; a failed send keeps it, exactly
  /// as a failure on the bound screen leaves the field full.
  /// Drafts die with this screen (a remount starts empty).
  final Map<ChatController, TextEditingValue> _stashedDrafts = {};

  /// Revision of the bound conversation's compose draft, bumped
  /// by every user edit (TextField.onChanged — programmatic
  /// stash/restore/clear never fires it). A send captures the
  /// revision it sent; its accepted landing may clear/remove
  /// only that exact draft revision. Text equality is not
  /// identity: deleting and retyping the sent text while the
  /// send is in flight is a new draft that merely reads the
  /// same, and must survive the landing. Stashed/restored with
  /// the draft itself, keyed by controller identity, so edits
  /// in one conversation never move another's revision.
  int _draftRevision = 0;
  final Map<ChatController, int> _stashedDraftRevisions = {};

  /// A discard confirmation dialog is open (or opening). Two rapid
  /// Discard taps can both land before the dialog route builds, so
  /// re-entry is guarded in code: a second Discard (or a Retry)
  /// while the dialog is up must not stack a second dialog or race
  /// the pending decision.
  bool _abandonDialogOpen = false;

  /// Banner ids frozen while a retry is in flight. Requeue moves the
  /// retrying envelope dead -> pending, so reading deadLetterIds live
  /// would drop its row (and the Waiting label) and shrink the count
  /// before the relay has accepted anything. The snapshot keeps the
  /// row visible until the outcome is known; it is cleared with
  /// _busy, after which the live list is truth again.
  List<String>? _deadSnapshot;

  /// Row failures frozen with [_deadSnapshot]: deadLetterFailure()
  /// returns null for the retrying envelope (it is pending, not
  /// dead), so live labels would drop the Pro refusal code / flip
  /// the Simple permanent explanation to generic text mid-flight.
  /// The failure DATA is frozen, never the rendered label: a
  /// locale or Simple/Pro switch mid-retry re-renders the same
  /// captured failure instead of stranding the row in the
  /// language/mode from tap time.
  Map<String, DeadLetterFailure?>? _deadFailureSnapshot;

  /// One focus node per dead envelope's Retry action, keyed by
  /// envelope id — never by row position. Busy disables every
  /// banner action, which drops keyboard focus from the activated
  /// Retry, and a failed retry renumbers its envelope to the end
  /// of the dead list: with positional (button-internal) focus
  /// the focus stayed on the first row, so the next Enter
  /// silently retried a DIFFERENT letter. Keyed nodes plus
  /// explicit restoration at the retry outcome put focus back on
  /// the same envelope's Retry; a successful retry moves it to
  /// the first remaining Retry, or to Refresh when none remain,
  /// so keyboard focus never vanishes with the row. Restoration
  /// only happens when the Retry actually held focus at
  /// activation, so touch/semantics activation never steals it.
  final Map<String, FocusNode> _retryFocusNodes = {};

  /// Same keying for Discard: the confirmation dialog is its own
  /// route, so without a keyed node the banner Discard that held
  /// keyboard focus is anonymous when the dialog closes — focus
  /// was lost to the scope on cancel, and the dialog itself
  /// opened with nothing focused. Keyed nodes let cancel/failure
  /// return focus to the same envelope's Discard and a confirmed
  /// discard land on a safe target (see _abandonDeadLetter).
  final Map<String, FocusNode> _discardFocusNodes = {};
  final FocusNode _refreshFocusNode = FocusNode();

  FocusNode _retryFocusNode(String envelopeId) =>
      _retryFocusNodes.putIfAbsent(envelopeId, FocusNode.new);

  FocusNode _discardFocusNode(String envelopeId) =>
      _discardFocusNodes.putIfAbsent(envelopeId, FocusNode.new);

  /// Dispose focus nodes whose envelope is no longer dead (and
  /// not the one mid-retry). Deferred to post-frame: a node must
  /// not be disposed while its button is still in the tree.
  void _pruneDeadLetterFocusNodes() {
    final controller = widget.controller;
    final live = controller.deadLetterIds.toSet();
    bool staleId(String id) => !live.contains(id) && id != _retryingId;
    final staleRetry = _retryFocusNodes.keys.where(staleId).toList();
    final staleDiscard = _discardFocusNodes.keys.where(staleId).toList();
    if (staleRetry.isEmpty && staleDiscard.isEmpty) return;
    WidgetsBinding.instance.addPostFrameCallback((_) {
      // Screen disposed (dispose() already disposed every node)
      // or controller swapped (swap-clear disposed them) before
      // this frame: disposing again throws. The captured
      // controller also stops the re-check below reading a
      // different conversation's dead list.
      if (!mounted || controller != widget.controller) return;
      // Re-check: the envelope may be dead again by now (a
      // re-dead-lettered retry reuses its nodes).
      final dead = widget.controller.deadLetterIds;
      for (final id in staleRetry) {
        if (!dead.contains(id)) {
          _retryFocusNodes.remove(id)?.dispose();
        }
      }
      for (final id in staleDiscard) {
        if (!dead.contains(id)) {
          _discardFocusNodes.remove(id)?.dispose();
        }
      }
    });
  }

  /// Post-frame keyboard-focus restoration after a dead-letter
  /// action outcome, only for an action that held focus at
  /// activation (touch/semantics never steals it). Still dead:
  /// the same envelope's own action ([discard] picks which).
  /// Row gone: the first remaining Retry — never the next
  /// Discard, which is one Enter from another destructive
  /// dialog — else Refresh, never compose (keyboard popup).
  /// Deferred: requesting focus on a still-disabled or
  /// still-covered button is dropped.
  void _restoreDeadLetterFocus(
    ChatController controller,
    String envelopeId, {
    required bool discard,
  }) {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (!mounted || controller != widget.controller) return;
      final deadIds = controller.deadLetterIds;
      final target = deadIds.contains(envelopeId)
          ? (discard
              ? _discardFocusNode(envelopeId)
              : _retryFocusNode(envelopeId))
          : deadIds.isNotEmpty
              ? _retryFocusNode(deadIds.first)
              : _refreshFocusNode;
      target.requestFocus();
    });
  }

  /// Re-derive every notice for [controller] from its held
  /// failures plus this screen's local-only no-op notices for
  /// that same controller. The single derivation used by
  /// seeding, swap re-seeding, refresh and held-notice
  /// outcomes, so no path can drop a local notice or leak
  /// another conversation's.
  void _deriveNotices(ChatController controller) {
    _refreshFailed = controller.hasRefreshFailure;
    _sendFailed = controller.hasSendFailure;
    _sendTooLarge = controller.hasSendTooLargeFailure;
    _retryFailed =
        controller.hasRetryFailure || _localRetryNotices.contains(controller);
    _abandonFailed = controller.hasAbandonFailure ||
        _localAbandonNotices.contains(controller);
  }

  /// A flight landed while its controller was swapped away
  /// (or a newer flight owns busy): its held/local notices
  /// are already recorded for its own controller, so only
  /// forget its stash — a settled flight must never restore
  /// busy/snapshot on a later swap-back. If this screen is
  /// bound to that controller again and idle (the outcome
  /// outlived a newer flight), derive its notices now.
  void _settleAwayFlight(ChatController controller, Object flight) {
    final stashed = _stashedFlights[controller];
    if (stashed != null && identical(stashed.flight, flight)) {
      _stashedFlights.remove(controller);
    }
    if (mounted && controller == widget.controller && _busyFlight == null) {
      setState(() => _deriveNotices(controller));
    }
  }

  @override
  void initState() {
    super.initState();
    // A confirmed discard can fail after an earlier screen was
    // disposed (the dialog route outlives the State); the
    // controller holds that failure, so surface it here instead
    // of letting it vanish with the dead screen. Same for a send
    // or a dead-letter retry that failed after its screen was
    // disposed (the flush outlives the State). Same for a
    // refresh whose poll failed after its screen was disposed.
    _deriveNotices(widget.controller);
    // A recovery (or failure) started on an earlier screen can
    // land after this screen's seed and first poll — remounting
    // during that flight must not leave the notices stale until
    // the next refresh, so held-notice outcomes re-derive live.
    widget.controller.addNoticeListener(_onHeldNoticesChanged);
    _refresh();
  }

  @override
  void didUpdateWidget(ChatScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (oldWidget.controller == widget.controller) return;
    // Stash the old controller's busy flight under its own
    // identity before anything is cleared: it keeps running
    // in the background, and a swap back before it lands
    // restores it (below) instead of showing its conversation
    // idle with the retrying row vanished and a second flight
    // startable over the first.
    final oldFlight = _busyFlight;
    if (oldFlight != null) {
      _stashedFlights[oldWidget.controller] = _StashedFlight(
        flight: oldFlight,
        retryingId: _retryingId,
        deadSnapshot: _deadSnapshot,
        deadFailureSnapshot: _deadFailureSnapshot,
      );
    }
    oldWidget.controller.removeNoticeListener(_onHeldNoticesChanged);
    // Re-seed from the new controller: the old controller's held
    // failures describe a different conversation and must not
    // carry over, and its later outcomes must not touch this
    // screen (listener removed above). Local-only no-op
    // notices are keyed by controller, so the new
    // conversation's own — recorded while it was swapped
    // away — re-seed with its held failures.
    _deriveNotices(widget.controller);
    widget.controller.addNoticeListener(_onHeldNoticesChanged);
    // Busy state and the frozen dead-letter snapshot belong to
    // whichever flight the now-bound controller has in the
    // air: restore its stashed flight if one is still running,
    // otherwise clear — leaving the old controller's up would
    // show its banner rows/labels over the new conversation
    // and disable its actions until the old flight lands.
    final stashed = _stashedFlights.remove(widget.controller);
    _busy = stashed != null;
    _busyFlight = stashed?.flight;
    _retryingId = stashed?.retryingId;
    _deadSnapshot = stashed?.deadSnapshot;
    _deadFailureSnapshot = stashed?.deadFailureSnapshot;
    // The compose draft was typed for the old conversation;
    // carrying it over would let one tap send it to the new
    // one (busy no longer disables send after the swap), and
    // clearing it would destroy it. Stash it under the old
    // controller and restore the new conversation's own.
    if (_compose.text.isEmpty) {
      _stashedDrafts.remove(oldWidget.controller);
    } else {
      _stashedDrafts[oldWidget.controller] =
          _compose.value.copyWith(composing: TextRange.empty);
    }
    // The revision stashes even for an empty draft: deleting
    // the sent text, swapping round-trip and retyping it must
    // not land back on the sent revision by reset.
    _stashedDraftRevisions[oldWidget.controller] = _draftRevision;
    _compose.value =
        _stashedDrafts.remove(widget.controller) ?? TextEditingValue.empty;
    _draftRevision = _stashedDraftRevisions.remove(widget.controller) ?? 0;
    // Envelope ids are only unique within one conversation: the
    // old controller's Retry/Discard focus nodes must not be
    // reused for same-id envelopes of the new one.
    final staleNodes = [
      ..._retryFocusNodes.values,
      ..._discardFocusNodes.values,
    ];
    _retryFocusNodes.clear();
    _discardFocusNodes.clear();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      for (final node in staleNodes) {
        node.dispose();
      }
    });
    _refresh();
  }

  /// A held notice was recorded or cleared on the controller,
  /// possibly by work this screen did not start (a recovery in
  /// flight across a remount, a background flush reconciled at
  /// poll). Re-derive every notice from the controller, the
  /// source of truth. While this screen's own send/retry is busy
  /// its outcome re-derives anyway, so skip here rather than
  /// flicker the frozen banner snapshot mid-flight.
  void _onHeldNoticesChanged() {
    if (!mounted || _busy) return;
    setState(() => _deriveNotices(widget.controller));
  }

  @override
  void dispose() {
    widget.controller.removeNoticeListener(_onHeldNoticesChanged);
    for (final node in _retryFocusNodes.values) {
      node.dispose();
    }
    for (final node in _discardFocusNodes.values) {
      node.dispose();
    }
    _refreshFocusNode.dispose();
    _compose.dispose();
    super.dispose();
  }

  /// Poll for new messages. A poll failure (relay down, journal
  /// error) is surfaced as a live-region notice instead of escaping
  /// as an uncaught async error or silently leaving stale messages
  /// looking current; the next successful refresh clears it.
  /// A call made while a refresh is in flight coalesces into one
  /// trailing refresh and returns immediately — its future does
  /// NOT mean fresh data has arrived.
  Future<void> _refresh() async {
    if (_refreshing) {
      _refreshAgain = true;
      return;
    }
    _refreshing = true;
    try {
      do {
        _refreshAgain = false;
        final controller = widget.controller;
        try {
          await controller.poll();
        } catch (_) {
          // Held on the controller; re-derived below.
        }
        // Only the latest completed poll sets the notice, and polls
        // complete in start order (controller serializes them), so
        // the notice always describes the freshest known state.
        // Every held notice is re-derived here, not just refresh:
        // a poll reconciles outgoing envelopes a background flush
        // accepted (clearing their retry/discard failures on the
        // controller), and a recovery that completed while this
        // screen was mounted — or before it, during a remount —
        // must not leave a stale notice up. The controller is the
        // source of truth for held notices; local-only no-op
        // notices survive the poll, which resolves nothing about
        // the attempt — in particular the automatic swap-back
        // refresh must not eat a notice the swap preserved.
        // A swap mid-poll queued a trailing refresh for the new
        // controller (didUpdateWidget); this pass describes the
        // old one and must not re-derive over it.
        if (mounted && controller == widget.controller) {
          setState(() => _deriveNotices(controller));
        }
      } while (_refreshAgain && mounted);
    } finally {
      _refreshing = false;
      _refreshAgain = false;
    }
  }

  Future<void> _send() async {
    final text = _compose.text.trim();
    if (text.isEmpty || _busy) return;
    final controller = widget.controller;
    final flight = Object();
    final sentRevision = _draftRevision;
    setState(() {
      _busy = true;
      _busyFlight = flight;
      _sendFailed = false;
      _sendTooLarge = false;
      // A send flushes every pending entry, including one stranded
      // pending by a journal-failed retry, so the retry failure
      // notice is re-derived from the controller at the outcome
      // below: cleared if that flush accepted the stranded letter,
      // kept if it is still dead/pending. A discard failure
      // describes a still-dead letter, which a send does not
      // touch, so that notice stays until the letter is discarded
      // or requeued.
      _retryFailed = false;
      _localRetryNotices.remove(controller);
    });
    var sent = false;
    try {
      await controller.send(text);
      sent = true;
      // Screen may have been disposed while the send was in
      // flight: _compose is disposed with it, and touching it
      // would throw into the catch below, falsely flagging an
      // accepted send as failed on the dead State. A swap
      // mid-flight means the compose field now holds a draft
      // for the new conversation, which this send must not eat.
      // Only clear if the field still holds the sent draft
      // revision: edits typed while the send was in flight are
      // a new draft, not part of what was sent — including a
      // draft deleted and retyped identically, which text
      // comparison alone cannot tell from the sent one.
      if (mounted &&
          identical(_busyFlight, flight) &&
          _draftRevision == sentRevision &&
          _compose.text.trim() == text) {
        _compose.clear();
      } else if (mounted && controller != widget.controller) {
        // Accepted while swapped away: the stashed draft is
        // this sent revision and must not resurrect on
        // swap-back. A newer stashed revision — different
        // text, or the same text retyped — stays.
        final stashed = _stashedDrafts[controller];
        if (stashed != null &&
            _stashedDraftRevisions[controller] == sentRevision &&
            stashed.text.trim() == text) {
          _stashedDrafts.remove(controller);
        }
      }
    } catch (_) {
      // Recorded on the controller before rethrowing; the outcome
      // below re-derives the notice from there.
    }
    if (sent) {
      // Fetch back whatever the relay now holds for us (in the shipped
      // self-loopback this is the just-sealed envelope, opened here).
      // A trailing-poll failure is a refresh failure, not a send
      // failure: the envelope was accepted, the list may be stale.
      try {
        await controller.poll();
      } catch (_) {
        // Held on the controller; re-derived below.
      }
    }
    // A send outcome resolves this controller's local-only
    // notices either way: its held state is the whole truth
    // again (a stranded letter was flushed or re-dead-lettered
    // by this send, a discard failure re-derives held).
    _localRetryNotices.remove(controller);
    _localAbandonNotices.remove(controller);
    // Only the flight that still owns busy settles the screen;
    // a swapped-away flight's outcome is held on its controller
    // and re-seeds on swap-back.
    if (mounted && identical(_busyFlight, flight)) {
      setState(() {
        _busy = false;
        _busyFlight = null;
        // Re-derive every held notice: a refresh completing
        // mid-send re-derives from the controller too and can
        // resurrect the send notice this send is about to clear,
        // so the outcome — not the start — is what must settle it.
        _deriveNotices(controller);
      });
    } else if (mounted) {
      _settleAwayFlight(controller, flight);
    }
  }

  /// Pro diagnostics for a dead letter: envelope id plus the relay's
  /// last refusal code when known (never invented; absent after a
  /// restart until the next attempt). Simple mode shows neither.
  String _deadLetterProLabel(
      String envelopeId, DeadLetterFailure? failure) {
    if (failure == null) return envelopeId;
    final status = failure.status == null ? '' : ' ${failure.status}';
    return '$envelopeId · ${failure.code}$status';
  }

  /// Simple-mode label for a dead letter: a permanent refusal
  /// (retrying unchanged will keep failing) gets its own localized
  /// explanation instead of the generic send-failed text, so the
  /// user is not left pressing Retry forever. Retryable or unknown
  /// reasons keep the generic text — permanence is never claimed
  /// for the unknown bucket.
  String _deadLetterSimpleLabel(
      AppLocalizations strings, DeadLetterFailure? failure) {
    return (failure?.permanent ?? false)
        ? strings.chatDeadLetterPermanent
        : strings.chatSendFailed;
  }

  /// Row label for [envelopeId]: while a retry snapshot is up,
  /// the failure captured at tap time (the retrying envelope's
  /// live lookup is null while pending); otherwise the live
  /// failure. Rendered fresh every build, so locale and
  /// Simple/Pro switches apply mid-flight.
  String _deadLetterLabel(AppLocalizations strings, String envelopeId) {
    final snapshot = _deadFailureSnapshot;
    final failure = snapshot != null && snapshot.containsKey(envelopeId)
        ? snapshot[envelopeId]
        : widget.controller.deadLetterFailure(envelopeId);
    return widget.proMode
        ? _deadLetterProLabel(envelopeId, failure)
        : _deadLetterSimpleLabel(strings, failure);
  }

  /// Discard a dead letter for good, behind a confirmation: the
  /// envelope is dropped from the durable outbox and will never be
  /// sent. Cancel leaves everything untouched.
  Future<void> _abandonDeadLetter(String envelopeId) async {
    if (_busy || _abandonDialogOpen) return;
    final strings = AppLocalizations.of(context);
    // Captured before the dialog route covers the banner: only
    // a Discard that held focus (keyboard activation) gets the
    // dialog's initial focus and focus restoration afterwards.
    final hadFocus = _discardFocusNodes[envelopeId]?.hasFocus ?? false;
    _abandonDialogOpen = true;
    // Captured before the await: the dialog is its own route and can
    // outlive this screen (the user navigates away, then confirms).
    // A confirmed discard must still land in the controller, which
    // outlives the screen — silently dropping it because the State
    // died would lose an explicit user decision. Only the setState
    // below is mounted-guarded. If the whole Navigator dies, the
    // dialog future completes null and nothing is abandoned.
    final controller = widget.controller;
    bool? confirmed;
    try {
      confirmed = await showDialog<bool>(
        context: context,
        builder: (dialogContext) => AlertDialog(
          title: Text(strings.chatDeadLetterAbandon),
          content: Text(strings.chatDeadLetterAbandonBody),
          actions: [
            TextButton(
              style: _deadLetterActionStyle,
              // Safe default: a keyboard-opened dialog starts on
              // Cancel, so an immediate/repeated Enter can never
              // confirm the destructive action. Touch/semantics
              // opening does not steal focus.
              autofocus: hadFocus,
              onPressed: () => Navigator.of(dialogContext).pop(false),
              child: Text(strings.cancel),
            ),
            TextButton(
              style: _deadLetterActionStyle,
              onPressed: () => Navigator.of(dialogContext).pop(true),
              child: Text(strings.chatDeadLetterAbandon),
            ),
          ],
        ),
      );
    } finally {
      _abandonDialogOpen = false;
    }
    if (confirmed != true) {
      // Cancel/dismiss: the letter is untouched, so keyboard
      // focus returns to its own Discard.
      if (hadFocus && mounted && controller == widget.controller) {
        _restoreDeadLetterFocus(controller, envelopeId, discard: true);
      }
      return;
    }
    var abandoned = false;
    try {
      abandoned = await controller.abandonDeadLetter(envelopeId);
    } catch (_) {
      // Journal/store failure: entry stays dead (never lost); tell
      // the user instead of letting the exception escape.
      abandoned = false;
    }
    // Record the local-only extra before the bound check: a
    // no-op discard (id no longer dead) records nothing held,
    // so without this the notice would vanish if the outcome
    // lands while another conversation is shown and never
    // surface on swap-back. A held journal failure needs no
    // extra; a successful discard clears any earlier one.
    // The discard outcome also re-derives the retry notice
    // from held truth, clearing its local extra.
    if (!abandoned && !controller.hasAbandonFailure) {
      _localAbandonNotices.add(controller);
    } else {
      _localAbandonNotices.remove(controller);
    }
    _localRetryNotices.remove(controller);
    // A controller swap while the dialog was open binds this
    // screen to another conversation; the captured controller's
    // outcome must not resurrect its notices here — they are
    // recorded for it above and re-seed on swap-back.
    if (mounted && controller == widget.controller) {
      setState(() {
        // Aggregate: discarding this letter clears only its own
        // retry failure; another letter's standing failure keeps
        // the notice up. Same for the discard notice.
        _deriveNotices(controller);
      });
      _pruneDeadLetterFocusNodes();
      if (hadFocus) {
        // Confirmed: row gone -> first remaining Retry or
        // Refresh. Journal-failed (still dead) -> its own
        // Discard, so the user can retry the decision.
        _restoreDeadLetterFocus(controller, envelopeId, discard: true);
      }
    }
    // Unmounted: a journal failure is already recorded on the
    // controller and surfaces on the next screen (initState).
  }

  Future<void> _retryDeadLetter(String envelopeId) async {
    if (_busy || _abandonDialogOpen) return;
    final controller = widget.controller;
    // Captured before busy disables the button and drops focus:
    // only a Retry that held focus (keyboard activation) gets it
    // restored at the outcome.
    final hadFocus = _retryFocusNodes[envelopeId]?.hasFocus ?? false;
    final flight = Object();
    setState(() {
      _busy = true;
      _busyFlight = flight;
      _retryingId = envelopeId;
      _deadSnapshot = List.of(controller.deadLetterIds);
      _deadFailureSnapshot = {
        for (final id in _deadSnapshot!)
          id: controller.deadLetterFailure(id),
      };
      _retryFailed = false;
      _localRetryNotices.remove(controller);
      // _abandonFailed is re-derived from the controller at the
      // outcome: a successful requeue clears that letter's discard
      // failure, a journal-failed requeue leaves it true.
    });
    var accepted = false;
    try {
      accepted = await controller.retryDeadLetter(envelopeId);
    } catch (_) {
      accepted = false;
    }
    if (accepted) {
      // Poll failure after relay acceptance must not fake a retry
      // failure: the envelope is sent; refresh will fetch it back.
      // The outcome is held on the controller and re-derived
      // below, so the notice never outlives a demonstrably
      // successful poll — and a refresh that completed during
      // the retry is not overwritten by a stale snapshot.
      try {
        await controller.poll();
      } catch (_) {
        // Held on the controller; re-derived below.
      }
    }
    // Record the local-only extra before the token check: a
    // no-op retry (id no longer dead) records nothing held,
    // so without this its notice would vanish if the outcome
    // lands while another conversation is shown and never
    // surface on swap-back. A held failure needs no extra;
    // acceptance clears any earlier one. The retry outcome
    // also re-derives the discard notice from held truth,
    // clearing its local extra.
    if (!accepted && !controller.hasRetryFailure) {
      _localRetryNotices.add(controller);
    } else {
      _localRetryNotices.remove(controller);
    }
    _localAbandonNotices.remove(controller);
    // Only the flight that still owns busy settles the screen;
    // a swapped-away retry's outcome (including its failure
    // notice) is held/recorded on its own controller, never
    // shown over the new conversation or clearing its newer
    // flight, and re-seeds on swap-back.
    if (mounted && identical(_busyFlight, flight)) {
      setState(() {
        _busy = false;
        _busyFlight = null;
        _retryingId = null;
        _deadSnapshot = null;
        _deadFailureSnapshot = null;
        // Aggregate: accepting this letter clears only its own
        // retry failure; another letter's standing failure keeps
        // the notice up.
        _deriveNotices(controller);
      });
      _pruneDeadLetterFocusNodes();
      if (hadFocus) {
        _restoreDeadLetterFocus(controller, envelopeId, discard: false);
      }
    } else if (mounted) {
      _settleAwayFlight(controller, flight);
    }
  }

  /// Standalone failure notice, announced as a live region. Retry
  /// and abandon failures render through this OUTSIDE the dead-letter
  /// banner: a journal/store failure mid-retry can leave the sole
  /// envelope pending (requeued, never acked, not dead again), so
  /// gating the failure text on deadIds would hide exactly the
  /// failure the user most needs to see.
  Widget _failureNotice(String text) {
    return Container(
      width: double.infinity,
      color: const Color(0xFF3F1220),
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
      child: Semantics(liveRegion: true, child: Text(text)),
    );
  }

  /// One dead-letter action (Retry or Discard) with its numbered
  /// semantics label and keyed focus node.
  Widget _deadLetterAction({
    required String label,
    required String semanticsLabel,
    required FocusNode focusNode,
    required VoidCallback onPressed,
  }) {
    return Semantics(
      button: true,
      enabled: !_busy,
      label: semanticsLabel,
      onTap: _busy ? null : onPressed,
      child: ExcludeSemantics(
        child: TextButton(
          style: _deadLetterActionStyle,
          focusNode: focusNode,
          onPressed: _busy ? null : onPressed,
          child: Text(label),
        ),
      ),
    );
  }

  /// One dead-letter row. At large text (1.5x and up) Retry and
  /// Discard stack full-width under the label, Retry above
  /// Discard: squeezed side by side in Flexible buttons their
  /// labels wrapped into narrow tall columns (measured at
  /// 320dp, 2x text: Discard top y=1010.8 against Retry bottom
  /// y=1150.79 in scroll content). At normal text they stay
  /// side by side on the label row, wrapping inside Flexible
  /// buttons instead of overflowing (139px at 320dp, 2x text
  /// before that fix; 67px at 280dp Arabic, 1x).
  Widget _deadLetterRow(
      AppLocalizations strings, List<String> deadIds, int i, bool stack) {
    final retry = _deadLetterAction(
      label: _retryingId == deadIds[i] ? strings.waiting : strings.retry,
      semanticsLabel: '${strings.retry} ${i + 1}',
      focusNode: _retryFocusNode(deadIds[i]),
      onPressed: () => _retryDeadLetter(deadIds[i]),
    );
    final discard = _deadLetterAction(
      label: strings.chatDeadLetterAbandon,
      semanticsLabel: '${strings.chatDeadLetterAbandon} ${i + 1}',
      focusNode: _discardFocusNode(deadIds[i]),
      onPressed: () => _abandonDeadLetter(deadIds[i]),
    );
    final labelRow = Row(
      children: [
        const Icon(Icons.error_outline, size: 16, color: Color(0xFFD4AF37)),
        const SizedBox(width: 8),
        Expanded(
          child: Text(
            _deadLetterLabel(strings, deadIds[i]),
            overflow: TextOverflow.ellipsis,
            maxLines: 3,
            style: const TextStyle(fontSize: 12),
          ),
        ),
        if (!stack) ...[
          Flexible(child: retry),
          Flexible(child: discard),
        ],
      ],
    );
    if (!stack) return labelRow;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      mainAxisSize: MainAxisSize.min,
      children: [labelRow, retry, discard],
    );
  }

  @override
  Widget build(BuildContext context) {
    final strings = AppLocalizations.of(context);
    final messages = widget.controller.messages;
    final deadIds = _deadSnapshot ?? widget.controller.deadLetterIds;
    return Scaffold(
      appBar: AppBar(
        title: Text(strings.chatTitle),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            tooltip: strings.chatRefresh,
            focusNode: _refreshFocusNode,
            onPressed: _busy ? null : _refresh,
          ),
        ],
      ),
      body: GlassBackground(
          child: LayoutBuilder(builder: (context, constraints) {
        // Header cap = body - compose reserve - minimum list.
        // Compose reserve: 8+16 padding around a row whose
        // height is the 56dp send button or the scaled text
        // field, whichever is taller, plus the Pro failed-to-
        // open line when shown and the bottom safe-area inset.
        // The old flat 2/3-of-body cap clipped the second
        // dead-letter row at normal 360x640 (viewport ended
        // y=445.3, row ended y=492.4) while the list still had
        // slack to give; this cap lets the header use that
        // slack and starts scrolling only once the list would
        // fall below its 64dp minimum.
        final textScale = MediaQuery.textScalerOf(context).scale(1);
        // The Pro failed-to-open line wraps at narrow width /
        // large text, so measure its wrapped height instead of
        // assuming one line (a one-line reserve overflowed the
        // column by 26px at 240dp, 2x text, German, Pro).
        var failedLineReserve = 0.0;
        if (widget.proMode && widget.controller.failedToOpen > 0) {
          final defaultStyle = DefaultTextStyle.of(context);
          final painter = TextPainter(
            text: TextSpan(
              text:
                  '${strings.chatFailedToOpen}: ${widget.controller.failedToOpen}',
              style: MediaQuery.boldTextOf(context)
                  ? defaultStyle.style
                      .copyWith(fontWeight: FontWeight.bold)
                  : defaultStyle.style,
            ),
            textDirection: Directionality.of(context),
            textScaler: MediaQuery.textScalerOf(context),
            locale: Localizations.maybeLocaleOf(context),
            textHeightBehavior: defaultStyle.textHeightBehavior,
          )..layout(
              maxWidth: constraints.maxWidth.isFinite
                  ? (constraints.maxWidth - 32).clamp(0.0, double.infinity)
                  : double.infinity);
          failedLineReserve = painter.height;
          painter.dispose();
        }
        final composeReserve = 24 +
            (48 * textScale > 56 ? 48 * textScale : 56) +
            failedLineReserve +
            MediaQuery.paddingOf(context).bottom;
        const minListHeight = 64.0;
        // Header floor: at a very small body height the cap
        // above reaches zero, which collapses the header
        // viewport entirely — the dead-letter banner then has
        // no visible slice to scroll to and its semantics
        // nodes are flagged hidden, so assistive tech can
        // neither hear the count nor reach Retry/Discard
        // (measured at 360x200: header height 0, banner node
        // isHidden). Keep a 48dp floor (one tap target)
        // whenever the raw cap is under 48dp, taken from the
        // list minimum; compose keeps its full reserve. The
        // floor itself
        // shrinks when even compose plus 48dp cannot fit.
        final rawHeaderCap = constraints.maxHeight.isFinite
            ? (constraints.maxHeight - composeReserve - minListHeight)
                .clamp(0.0, constraints.maxHeight)
            : double.infinity;
        final headerFloor = constraints.maxHeight.isFinite
            ? (constraints.maxHeight - composeReserve).clamp(0.0, 48.0)
            : 0.0;
        final headerCap =
            rawHeaderCap < headerFloor ? headerFloor : rawHeaderCap;
        return Column(
        children: [
          // Header block (loopback notice, odometer, failure
          // notices, dead-letter banner) scrolls when narrow
          // width or large text makes it taller than the space
          // above the message list: without this the column
          // overflowed vertically and pushed compose off-screen
          // (measured 654px at 320dp, 2x text, Arabic Pro).
          // Non-flex height cap, NOT Flexible: a loose Flexible
          // still reserves its flex share up front and the
          // slack becomes blank space below compose instead of
          // going to the message list (measured send button
          // floating 107px above the bottom at 360x640, no dead
          // letters). Under the cap above, the header takes
          // only its intrinsic height at normal sizes and the
          // Expanded list absorbs all remaining slack.
          ConstrainedBox(
            constraints: BoxConstraints(maxHeight: headerCap),
            child: SingleChildScrollView(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
          if (widget.showLoopbackNotice ||
              widget.showRelayNotice ||
              widget.showPeerNotice)
            Padding(
              padding: const EdgeInsets.fromLTRB(34, 12, 34, 2),
              child: GlassSurface(
              radius: 999,
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 9),
              child: Row(
                children: [
                  const Icon(
                    Icons.lock_outline,
                    size: 16,
                    color: Color(0xFFD4AF37),
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                      child: Text(widget.showPeerNotice
                              ? strings.chatPeerNotice
                              : widget.showRelayNotice
                                  ? strings.chatRelayNotice
                                  : strings.chatLoopbackNotice,
                          style: const TextStyle(
                              fontSize: 13, color: Color(0xFFFFE9A8)))),
                ],
              ),
              ),
            ),
          // Q07 odometer: real count only — messages actually opened
          // into controller.messages. Gold digits on navy glass;
          // reduced-motion snap + RTL LTR-island live in the widget.
          Padding(
            padding: const EdgeInsets.fromLTRB(16, 10, 16, 2),
            child: Align(
              alignment: AlignmentDirectional.centerStart,
              child: GlassSurface(
                radius: 24,
                padding:
                    const EdgeInsets.symmetric(horizontal: 18, vertical: 10),
                child: MajlisOdometerCounter(
                  value: messages.length,
                  label: strings.chatMessages,
                  style: const TextStyle(fontSize: 22),
                ),
              ),
            ),
          ),
          if (_refreshFailed) _failureNotice(strings.chatRefreshFailed),
          if (_sendFailed)
            _failureNotice(_sendTooLarge
                ? strings.chatMessageTooLarge
                : strings.chatSendFailed),
          if (_retryFailed)
            _failureNotice(strings.chatDeadLetterRetryFailed),
          if (_abandonFailed)
            _failureNotice(strings.chatDeadLetterAbandonFailed),
          if (deadIds.isNotEmpty)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 2),
              child: GlassSurface(
                radius: 24,
                padding:
                    const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Semantics(
                      liveRegion: true,
                      child: Text(
                        strings.chatDeadLetterCount(
                            deadIds.length),
                        style: const TextStyle(color: Color(0xFFFFE9A8)),
                      ),
                    ),
                    ConstrainedBox(
                      constraints: const BoxConstraints(maxHeight: 180),
                      child: SingleChildScrollView(
                        child: Column(
                          mainAxisSize: MainAxisSize.min,
                          children: [
                            for (var i = 0;
                                i < deadIds.length;
                                i++)
                              _deadLetterRow(strings, deadIds, i,
                                  textScale >= 1.5),
                          ],
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
                ],
              ),
            ),
          ),
          Expanded(
            child: messages.isEmpty
                ? Center(child: Text(strings.chatEmpty))
                : ListView.builder(
                    padding: const EdgeInsets.all(16),
                    itemCount: messages.length,
                    itemBuilder: (context, index) =>
                        _bubble(context, messages[index]),
                  ),
          ),
          if (widget.proMode && widget.controller.failedToOpen > 0)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: Align(
                alignment: AlignmentDirectional.centerStart,
                child: Text(
                  '${strings.chatFailedToOpen}: ${widget.controller.failedToOpen}',
                ),
              ),
            ),
          SafeArea(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 16),
              child: Row(
                children: [
                  Expanded(
                    child: GlassSurface(
                      radius: 999,
                      padding:
                          const EdgeInsets.symmetric(horizontal: 20),
                      child: TextField(
                        controller: _compose,
                        decoration: InputDecoration(
                          hintText: strings.chatComposeHint,
                          border: InputBorder.none,
                          hintStyle: const TextStyle(
                              color: MajlisGlassPremium.textMuted),
                        ),
                        textInputAction: TextInputAction.send,
                        onChanged: (_) => _draftRevision++,
                        onSubmitted: (_) => _send(),
                      ),
                    ),
                  ),
                  const SizedBox(width: 10),
                  DecoratedBox(
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      gradient: const LinearGradient(colors: [
                        MajlisGlassPremium.goldLight,
                        MajlisGlass.gold,
                        MajlisGlassPremium.goldDeep,
                      ]),
                      boxShadow: [
                        BoxShadow(
                          color: MajlisGlass.gold.withValues(alpha: 0.45),
                          blurRadius: 24,
                          offset: const Offset(0, 12),
                        ),
                      ],
                    ),
                    child: IconButton(
                      onPressed: _busy ? null : _send,
                      icon: const Icon(Icons.send,
                          color: MajlisGlassPremium.ink),
                      tooltip: strings.chatSend,
                      padding: const EdgeInsets.all(16),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
        );
      })),
    );
  }

  Widget _bubble(BuildContext context, ChatMessage message) {
    final strings = AppLocalizations.of(context);
    final outgoing = message.direction == ChatDirection.outgoing;
    return Align(
      alignment: outgoing
          ? AlignmentDirectional.centerEnd
          : AlignmentDirectional.centerStart,
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 420),
        child: GlassSurface(
        margin: const EdgeInsets.only(bottom: 8),
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        radius: 24,
        fill: outgoing ? MajlisGlass.fillGold : MajlisGlass.fillStrong,
        edge: outgoing ? MajlisGlass.edgeGold : MajlisGlass.edge,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            Text(
              message.text,
              style: TextStyle(
                color: Colors.white,
              ),
            ),
            if (widget.proMode)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text(
                  '${strings.chatProEnvelope}: '
                  '#${message.relaySeq ?? '-'} · '
                  '${message.envelopeBytes ?? '-'} B · ${message.id}',
                  style: TextStyle(
                    fontSize: 11,
                    color: outgoing
                        ? const Color(0xFF0A1628)
                        : const Color(0xFF4FC3F7),
                  ),
                ),
              ),
          ],
        ),
        ),
      ),
    );
  }
}
