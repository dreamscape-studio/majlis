// Majlis routing slice (go_router, BSD-3-Clause — see
// docs/THIRD-PARTY-LICENCES.md; trial passed 2026-12-26, adopted
// 2026-12-27 with this slice).
//
// One declarative route table for the whole app so deep links,
// back-stack behaviour, and the Simple/Pro guard live in exactly one
// place. Directionality comes from the resolved locale in
// MaterialApp (ar/fa/ur RTL, the other 11 LTR; device locale with
// English fallback, wired 2026-12-31); paths stay ASCII so links
// never break.
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../activity/activity_catalog.dart';
import '../activity/activity_controller.dart';
import '../activity/activity_models.dart';
import '../activity/activity_repository.dart';
import '../activity/activity_screen.dart';
import '../chat/chat_controller.dart';
import '../chat/chat_screen.dart';
import '../chat/peer_pairing_screen.dart';
import '../chat/relay_config_screen.dart';
import '../chat/secure_peer_pairing_store.dart';
import '../chat/secure_relay_config_store.dart';
import '../design/decision_inbox.dart';
import '../design/decision_inbox_screen.dart';
import '../home/team_home_screen.dart';
import '../knowledge/knowledge_detail_screen.dart';
import '../knowledge/knowledge_list_screen.dart';
import '../knowledge/knowledge_models.dart';
import '../knowledge/knowledge_repository.dart';
import '../knowledge/knowledge_strings.dart';
import '../knowledge/knowledge_strings_l10n.dart';
import '../../l10n/generated/app_localizations.dart';

/// Canonical paths. Screens navigate through these constants only —
/// no string literals scattered through the UI.
abstract final class MajlisRoutes {
  static const String home = '/';
  static const String knowledge = '/knowledge';
  static const String chat = '/chat';
  static const String settings = '/settings';
  static const String relaySettings = '/settings/relay';
  static const String peerSettings = '/settings/peer';
  static const String activity = '/activity';

  /// Pro-only diagnostics surface; guarded by [AppMode].
  static const String pro = '/pro';

  static String knowledgeDetail(String itemId) =>
      '/knowledge/${Uri.encodeComponent(itemId)}';
}

/// Simple surface by default; Pro unlocks the deeper screens.
/// Held in a [ValueNotifier] so the router guard and the settings
/// toggle share one source of truth.
enum AppMode { simple, pro }

GoRouter createMajlisRouter({
  required KnowledgeRepository knowledgeRepository,
  // Null (the app default) resolves Knowledge strings from the
  // device-locale AppLocalizations in the route builders below;
  // tests may inject a fixed KnowledgeStrings override.
  KnowledgeStrings? knowledgeStrings,
  ValueNotifier<AppMode>? mode,
  ChatController? chatController,
  // Relay config store for Settings; null (tests/previews)
  // hides the relay settings entry. relayConfigured selects
  // the relay notice over the loopback one in chat;
  // relayConfigError surfaces a corrupt/unreadable stored
  // config in Settings instead of silently looping back.
  SecureRelayConfigStore? relayConfigStore,
  bool relayConfigured = false,
  bool relayConfigError = false,
  // Peer pairing store + this device's public identity for
  // Settings; null store or null identity (tests/previews)
  // hides the pairing entry. peerConfigured (paired peer AND
  // configured relay at startup) selects the peer notice in
  // chat; peerPairingError surfaces a corrupt/unreadable
  // stored pairing in Settings instead of silently unpairing.
  SecurePeerPairingStore? peerPairingStore,
  String? ownPublicKeyB64,
  String? ownFingerprint,
  bool peerConfigured = false,
  bool peerPairingError = false,
  // Null uses the labelled StubActivityRepository below (tests/
  // previews); the shipped app injects the durable secure-backed
  // repository from main.dart (Q112).
  ActivityRepository? activityRepository,
  // Decision resolvers for the approvals inbox. An explicit
  // resolver wins; otherwise (Q69) an injected
  // DecisionActivityRepository auto-supplies one that settles the
  // decision in that repository — the shipped durable default
  // does, so approve/reject persist before reporting true. With
  // neither (load-only stub), resolution reports false and the
  // decision stays queued: the inbox never claims a decision was
  // handled when it was not.
  DecisionResolver? onApproveDecision,
  DecisionResolver? onRejectDecision,
  String initialLocation = MajlisRoutes.home,
}) {
  Future<bool> unresolved(MajlisDecision _) async => false;
  // Auto-supplied resolver (Q69): removal is earned only by the
  // repository reporting true; its false or throw propagates to
  // DecisionInboxScreen, which keeps the decision queued. The
  // screen id matches the approvals loader below ('approvals').
  DecisionResolver? autoResolver(DecisionOutcome outcome) {
    final repository = activityRepository;
    if (repository is! DecisionActivityRepository) return null;
    return (decision) => repository.resolveDecision(
          screenId: 'approvals',
          decisionId: decision.id,
          outcome: outcome,
        );
  }

  final approveDecision = onApproveDecision ??
      autoResolver(DecisionOutcome.approved) ??
      unresolved;
  final rejectDecision = onRejectDecision ??
      autoResolver(DecisionOutcome.rejected) ??
      unresolved;
  // Shipped chat is the labelled local loopback unless a valid
  // stored relay config selected the HTTP transport at startup
  // (peer chat when a pairing is stored too); tests inject
  // their own controller.
  final chat = chatController ?? ChatController.loopbackSelf();
  final appMode = mode ?? ValueNotifier<AppMode>(AppMode.simple);
  return GoRouter(
    initialLocation: initialLocation,
    refreshListenable: appMode,
    redirect: (context, state) {
      final goingPro = state.matchedLocation == MajlisRoutes.pro;
      if (goingPro && appMode.value == AppMode.simple) {
        return MajlisRoutes.settings;
      }
      // Activity guard reads the catalog single source: Pro screens
      // redirect in Simple mode; HELP/ACCESSIBILITY never do.
      if (ActivityCatalog.needsRedirect(
        state.matchedLocation,
        proMode: appMode.value == AppMode.pro,
      )) {
        return MajlisRoutes.activity;
      }
      return null;
    },
    routes: [
      GoRoute(
        path: MajlisRoutes.home,
        builder: (context, state) => const TeamHome(),
      ),
      GoRoute(
        path: MajlisRoutes.knowledge,
        builder: (context, state) => KnowledgeListScreen(
          repository: knowledgeRepository,
          strings: knowledgeStrings ??
              AppLocalizationsKnowledgeStrings(
                  AppLocalizations.of(context)),
        ),
        routes: [
          GoRoute(
            path: ':itemId',
            builder: (context, state) => _KnowledgeDetailLoader(
              itemId: state.pathParameters['itemId'] ?? '',
              repository: knowledgeRepository,
              strings: knowledgeStrings ??
                  AppLocalizationsKnowledgeStrings(
                      AppLocalizations.of(context)),
            ),
          ),
        ],
      ),
      GoRoute(
        path: MajlisRoutes.chat,
        builder: (context, state) => ValueListenableBuilder<AppMode>(
          valueListenable: appMode,
          builder: (context, value, _) =>
              ChatScreen(
                controller: chat,
                proMode: value == AppMode.pro,
                showLoopbackNotice: !relayConfigured && !peerConfigured,
                showRelayNotice: relayConfigured && !peerConfigured,
                showPeerNotice: peerConfigured,
              ),
        ),
      ),
      GoRoute(
        path: MajlisRoutes.activity,
        builder: (context, state) => ValueListenableBuilder<AppMode>(
          valueListenable: appMode,
          builder: (context, value, _) => ActivityIndexScreen(
            proMode: value == AppMode.pro,
            onOpen: (spec) => context.go(spec.route),
          ),
        ),
        routes: [
          for (final spec in ActivityCatalog.screens)
            GoRoute(
              path: spec.id,
              builder: (context, state) {
                final l10n = AppLocalizations.of(context);
                final repository = activityRepository ??
                    StubActivityRepository(
                      title: l10n.activityStubTitle,
                      actor: l10n.appName,
                      detail: l10n.activityStubDetail,
                    );
                // Q54: approvals is the decision inbox, not the
                // generic event list. Copy resolves from the
                // 14-locale catalog; pending decisions are the
                // approval-kind Activity events. The shipped
                // durable default (Q112) starts honestly empty
                // until relay/agent ingest records real approvals;
                // the stub fallback (tests/previews) emits
                // kind=system only.
                if (spec.id == 'approvals') {
                  return _ApprovalsInboxLoader(
                    repository: repository,
                    onApprove: approveDecision,
                    onReject: rejectDecision,
                  );
                }
                return ActivityScreen(
                  spec: spec,
                  controller: ActivityController(repository)..load(spec.id),
                );
              },
            ),
        ],
      ),
      GoRoute(
        path: MajlisRoutes.settings,
        builder: (context, state) => _SettingsScreen(
          mode: appMode,
          relayConfigStore: relayConfigStore,
          relayConfigError: relayConfigError,
          showPeerPairing:
              peerPairingStore != null &&
              ownPublicKeyB64 != null &&
              ownFingerprint != null,
          peerPairingError: peerPairingError,
        ),
        routes: [
          if (relayConfigStore != null)
            GoRoute(
              path: 'relay',
              builder: (context, state) =>
                  RelayConfigScreen(store: relayConfigStore),
            ),
          if (peerPairingStore != null &&
              ownPublicKeyB64 != null &&
              ownFingerprint != null)
            GoRoute(
              path: 'peer',
              builder: (context, state) => PeerPairingScreen(
                store: peerPairingStore,
                ownPublicKeyB64: ownPublicKeyB64,
                ownFingerprint: ownFingerprint,
              ),
            ),
        ],
      ),
      GoRoute(
        path: MajlisRoutes.pro,
        builder: (context, state) => const _ProScreen(),
      ),
    ],
    errorBuilder: (context, state) => const _NotFoundScreen(),
  );
}

/// Loads the approvals events once, then mounts the decision
/// inbox seeded with the approval-kind ones, newest first (the
/// ActivityController ordering). Strings resolve per build from
/// the device locale via [DecisionInboxStrings.fromLocalizations]
/// so a locale change re-renders copy without remounting the
/// queue. A load failure shows the localized Activity error —
/// never a fake empty inbox.
class _ApprovalsInboxLoader extends StatefulWidget {
  const _ApprovalsInboxLoader({
    required this.repository,
    required this.onApprove,
    required this.onReject,
  });

  final ActivityRepository repository;
  final DecisionResolver onApprove;
  final DecisionResolver onReject;

  @override
  State<_ApprovalsInboxLoader> createState() => _ApprovalsInboxLoaderState();
}

class _ApprovalsInboxLoaderState extends State<_ApprovalsInboxLoader> {
  late final Future<List<ActivityEvent>> _events =
      widget.repository.load('approvals');

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    final strings = DecisionInboxStrings.fromLocalizations(l10n);
    return FutureBuilder<List<ActivityEvent>>(
      future: _events,
      builder: (context, snapshot) {
        if (snapshot.connectionState != ConnectionState.done) {
          return Scaffold(
            backgroundColor: MajlisDecisionInbox.navy,
            body: Center(
              child:
                  CircularProgressIndicator(semanticsLabel: strings.title),
            ),
          );
        }
        if (snapshot.hasError) {
          return Scaffold(
            backgroundColor: MajlisDecisionInbox.navy,
            body: Center(
              child: Text(
                l10n.activityError('${snapshot.error}'),
                style: const TextStyle(color: Colors.white),
              ),
            ),
          );
        }
        final events = [...?snapshot.data]
          ..sort((a, b) => b.at.compareTo(a.at));
        return DecisionInboxScreen(
          initialDecisions: decisionsFromActivityEvents(events),
          strings: strings,
          onApprove: widget.onApprove,
          onReject: widget.onReject,
        );
      },
    );
  }
}

/// Deep-link entry to a Knowledge item: resolve the id against the
/// repository, then hand the real detail screen its seed item.
/// Unknown ids land on the same localized not-found page as bad paths —
/// never a raw error code.
class _KnowledgeDetailLoader extends StatelessWidget {
  const _KnowledgeDetailLoader({
    required this.itemId,
    required this.repository,
    required this.strings,
  });

  final String itemId;
  final KnowledgeRepository repository;
  final KnowledgeStrings strings;

  @override
  Widget build(BuildContext context) {
    return FutureBuilder<KnowledgeSnapshot>(
      future: repository.load(),
      builder: (context, snapshot) {
        if (snapshot.connectionState != ConnectionState.done) {
          return Scaffold(
            body: Center(
              child: CircularProgressIndicator(
                  semanticsLabel: strings.loading),
            ),
          );
        }
        final items = snapshot.data?.items ?? const <KnowledgeItem>[];
        for (final item in items) {
          if (item.id == itemId) {
            return KnowledgeDetailScreen(
              item: item,
              strings: strings,
              repository: repository,
              snapshot: snapshot.data,
            );
          }
        }
        return const _NotFoundScreen();
      },
    );
  }
}

class _SettingsScreen extends StatelessWidget {
  const _SettingsScreen({
    required this.mode,
    this.relayConfigStore,
    this.relayConfigError = false,
    this.showPeerPairing = false,
    this.peerPairingError = false,
  });
  final ValueNotifier<AppMode> mode;
  final SecureRelayConfigStore? relayConfigStore;
  final bool relayConfigError;
  final bool showPeerPairing;
  final bool peerPairingError;

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l10n.settings)),
      body: ValueListenableBuilder<AppMode>(
        valueListenable: mode,
        builder: (context, value, _) {
          final isPro = value == AppMode.pro;
          return ListView(
            padding: const EdgeInsets.all(16),
            children: [
              Card(
                // O3-04: one labelled toggle node (SwitchListTile alone
                // produced two toggle stops, the second unlabelled).
                child: Semantics(
                  toggled: isPro,
                  label: l10n.routerProMode,
                  // Current mode by name (unused-key audit 2026-12-31:
                  // simpleMode/proMode wired here, not just on/off).
                  value: isPro ? l10n.proMode : l10n.simpleMode,
                  onTap: () =>
                      mode.value = isPro ? AppMode.simple : AppMode.pro,
                  excludeSemantics: true,
                  child: SwitchListTile(
                    title: Text(l10n.routerProMode),
                    subtitle: Text(
                      isPro
                          ? l10n.routerProModeOnSubtitle
                          : l10n.routerProModeOffSubtitle,
                    ),
                    value: isPro,
                    onChanged: (on) =>
                        mode.value = on ? AppMode.pro : AppMode.simple,
                  ),
                ),
              ),
              if (relayConfigStore != null) ...[
                const SizedBox(height: 16),
                Card(
                  child: ListTile(
                    leading: const Icon(Icons.dns_outlined),
                    title: Text(l10n.relayConfigTitle),
                    subtitle: relayConfigError
                        ? Text(l10n.relayLoadFailed)
                        : null,
                    trailing: const Icon(Icons.chevron_right),
                    onTap: () => context.go(MajlisRoutes.relaySettings),
                  ),
                ),
              ],
              if (showPeerPairing) ...[
                const SizedBox(height: 16),
                Card(
                  child: ListTile(
                    leading: const Icon(Icons.link_outlined),
                    title: Text(l10n.peerPairingTitle),
                    subtitle: peerPairingError
                        ? Text(l10n.peerLoadFailed)
                        : null,
                    trailing: const Icon(Icons.chevron_right),
                    onTap: () => context.go(MajlisRoutes.peerSettings),
                  ),
                ),
              ],
              if (isPro) ...[
                const SizedBox(height: 16),
                FilledButton.icon(
                  onPressed: () => context.go(MajlisRoutes.pro),
                  icon: const Icon(Icons.tune),
                  label: Text(l10n.routerProTools),
                ),
              ],
            ],
          );
        },
      ),
    );
  }
}

class _ProScreen extends StatelessWidget {
  const _ProScreen();

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l10n.routerProTools)),
      body: Center(child: Text(l10n.routerProToolsBody)),
    );
  }
}

class _NotFoundScreen extends StatelessWidget {
  const _NotFoundScreen();

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l10n.appName)),
      body: Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            const Icon(Icons.explore_off, size: 48),
            const SizedBox(height: 16),
            Text(l10n.routerNotFound),
            const SizedBox(height: 16),
            FilledButton(
              onPressed: () => context.go(MajlisRoutes.home),
              child: Text(l10n.routerBackToTeam),
            ),
          ],
        ),
      ),
    );
  }
}
