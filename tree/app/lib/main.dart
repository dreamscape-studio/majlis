import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:go_router/go_router.dart';

import 'features/activity/durable_activity_repository.dart';
import 'features/activity/secure_activity_store.dart';
import 'features/chat/chat_controller.dart';
import 'features/chat/http_relay_transport.dart';
import 'features/chat/outbox.dart';
import 'features/chat/relay_http_sender.dart';
import 'features/chat/secure_peer_pairing_store.dart';
import 'features/chat/secure_relay_config_store.dart';
import 'features/chat/replay_guard.dart';
import 'features/chat/sealed_envelope.dart';
import 'features/chat/secure_chat_journals.dart';
import 'features/chat/secure_device_identity_store.dart';
import 'features/design/liquid_glass.dart';
import 'l10n/generated/app_localizations.dart';
import 'l10n/l10n_catalog.dart' as catalog;
import 'features/knowledge/knowledge_models.dart';
import 'features/knowledge/knowledge_repository.dart';
import 'features/routing/majlis_router.dart';
import 'features/security/secure_key_store.dart';

export 'features/home/team_home_screen.dart';

void main() {
  // Shipped identity + chat journals: load-or-create the
  // persistent device identity and load the durable outbox /
  // seen-id journals from the OS credential store, so the
  // fingerprint (and loopback queue), pending/dead-lettered
  // envelopes and the replay guard all survive restarts. A load
  // failure shows the localized error + retry below; it never
  // falls back to an ephemeral identity (which would silently
  // change the device fingerprint) or to in-memory journals
  // (which would fake-lose pending messages and re-show
  // replays). Real-device secure storage is NOT TESTED.
  final keyStore = createKeyStore();
  final identityStore = SecureDeviceIdentityStore(keyStore);
  runApp(
    MajlisApp(
      identityLoader: identityStore.loadOrCreate,
      journalsLoader: () => loadSecureChatJournals(keyStore),
      // User-configured relay (Settings): when a valid config
      // is stored, startup selects HttpRelayTransport over the
      // labelled local loopback. A corrupt/unreadable config
      // never silently loops back unnoticed — Settings surfaces
      // the failure with Clear as explicit recovery.
      relayConfigStore: SecureRelayConfigStore(keyStore),
      // Peer pairing (Settings): with a valid stored pairing
      // AND a valid relay config, startup builds the peer chat
      // (seal to the paired key, peer queue). Either alone
      // stays on the labelled self-chat; a corrupt pairing
      // surfaces in Settings, never silently unpairs.
      peerPairingStore: SecurePeerPairingStore(keyStore),
    ),
  );
}

class MajlisApp extends StatefulWidget {
  const MajlisApp({
    super.key,
    this.locale,
    this.identityLoader,
    this.journalsLoader,
    this.relayConfigStore,
    this.peerPairingStore,
    @visibleForTesting this.onIdentityLoaded,
    @visibleForTesting this.onChatControllerLoaded,
  });

  /// Explicit UI locale (settings override / tests). Null follows the
  /// device: first supported of the 14 launch locales wins, otherwise
  /// English (decided 2026-12-31; Arabic keeps full RTL).
  final Locale? locale;

  /// Loads the persistent device identity. The shipped app passes
  /// [SecureDeviceIdentityStore.loadOrCreate]; null (tests and
  /// previews) keeps the router's labelled ephemeral loopback.
  final Future<DeviceIdentity> Function()? identityLoader;

  /// Loads the durable chat journals (outbox + seen-id). The
  /// shipped app passes [loadSecureChatJournals] over the device
  /// key store; null (tests and previews) keeps the labelled
  /// in-memory journals. A load failure fails startup closed —
  /// never an in-memory substitute.
  final Future<({DurableOutbox outbox, SeenIdJournal seenJournal})> Function()?
  journalsLoader;

  /// Stored relay configuration. The shipped app passes the
  /// secure-store-backed store; null (tests/previews) keeps the
  /// labelled loopback and hides relay Settings. A valid stored
  /// config selects HttpRelayTransport at startup; a corrupt
  /// one stays on the labelled loopback and surfaces in
  /// Settings (never a silent fallback, never a brick).
  final SecureRelayConfigStore? relayConfigStore;

  /// Stored peer pairing. The shipped app passes the
  /// secure-store-backed store; null (tests/previews) hides
  /// pairing Settings. Peer chat needs a valid pairing AND a
  /// valid relay config at startup; a corrupt pairing stays
  /// on the labelled self-chat and surfaces in Settings.
  final SecurePeerPairingStore? peerPairingStore;

  /// Test seam: called with the loaded identity at the moment it
  /// is bound into the chat controller, so a test can pin that
  /// the persistent identity — not an ephemeral fallback — is
  /// what the shipped chat runs on.
  final ValueChanged<DeviceIdentity>? onIdentityLoaded;

  /// Test seam: called with the constructed chat controller, so
  /// a test can pin that the loaded identity and durable
  /// journals — not ephemeral/in-memory substitutes — are what
  /// the shipped chat actually runs on (identical instances).
  final ValueChanged<ChatController>? onChatControllerLoaded;

  @override
  State<MajlisApp> createState() => _MajlisAppState();
}

class _MajlisAppState extends State<MajlisApp> {
  // Shipped activity source (Q112, Q108 packet option A): the
  // durable repository over the device secure store, one instance
  // for the app's lifetime. The dotted storage key is required —
  // the repository's `activity/v1` default is rejected by the key
  // store's key rules. No startup blocking and no silent stub
  // fallback: the first load surfaces any store failure in the
  // approvals loader's localized error state, and an absent key
  // is an honest empty inbox until relay/agent ingest exists
  // (sample approvals are never seeded).
  late final DurableActivityRepository _activityRepository =
      DurableActivityRepository(
        SecureActivityStore(createKeyStore()),
        storageKey: SecureActivityStore.storageKey,
      );

  // One router for the app's lifetime once the identity is known;
  // the Knowledge repository is in-memory until the sync slice
  // wires the real store.
  GoRouter? _router;
  late bool _startupLoading =
      widget.identityLoader != null ||
      widget.journalsLoader != null ||
      widget.relayConfigStore != null ||
      widget.peerPairingStore != null;
  bool _loadInFlight = false;

  /// Which startup load failed, so the error surface names the
  /// right thing: identity vs saved chat data. Null while
  /// loading or after success.
  bool? _storageLoadFailed;

  @override
  void initState() {
    super.initState();
    if (widget.identityLoader == null &&
        widget.journalsLoader == null &&
        widget.relayConfigStore == null &&
        widget.peerPairingStore == null) {
      _router = _createRouter(null, null, null, false, null, false);
    } else {
      _loadStartup();
    }
  }

  Future<void> _loadStartup() async {
    if (_loadInFlight) return;
    _loadInFlight = true;
    setState(() {
      _startupLoading = true;
      _storageLoadFailed = null;
    });
    DeviceIdentity? identity;
    try {
      identity = await widget.identityLoader?.call();
    } catch (_) {
      _loadInFlight = false;
      if (!mounted) return;
      setState(() {
        _startupLoading = false;
        _storageLoadFailed = false;
      });
      return;
    }
    ({DurableOutbox outbox, SeenIdJournal seenJournal})? journals;
    try {
      journals = await widget.journalsLoader?.call();
    } catch (_) {
      _loadInFlight = false;
      if (!mounted) return;
      setState(() {
        _startupLoading = false;
        _storageLoadFailed = true;
      });
      return;
    }
    RelayConfig? relayConfig;
    var relayConfigError = false;
    try {
      relayConfig = await widget.relayConfigStore?.load();
    } catch (_) {
      // Corrupt/unreadable stored config: enter the app on the
      // labelled loopback and surface it in Settings, where
      // Clear or saving a fresh config is the explicit
      // recovery. Bricking startup would hide that recovery.
      relayConfigError = true;
    }
    PeerPairing? pairing;
    var peerPairingError = false;
    if (identity != null) {
      try {
        pairing = await widget.peerPairingStore?.load(
          ownPublicKeyB64: identity.publicKeyB64,
        );
      } catch (_) {
        // Corrupt/unreadable stored pairing: enter the app on
        // the labelled self-chat and surface it in Settings,
        // where Clear or saving a fresh code is the explicit
        // recovery. Never silently treat it as not paired.
        peerPairingError = true;
      }
    }
    _loadInFlight = false;
    if (!mounted) return;
    setState(() {
      _startupLoading = false;
      _router = _createRouter(
        identity,
        journals,
        relayConfig,
        relayConfigError,
        pairing,
        peerPairingError,
      );
    });
  }

  GoRouter _createRouter(
    DeviceIdentity? identity,
    ({DurableOutbox outbox, SeenIdJournal seenJournal})? journals,
    RelayConfig? relayConfig,
    bool relayConfigError,
    PeerPairing? pairing,
    bool peerPairingError,
  ) {
    if (identity != null) widget.onIdentityLoaded?.call(identity);
    // A valid stored relay config selects the HTTP transport
    // (self-addressed until a peer is also paired, and the
    // chat notice says relay, not loopback). Sender creation
    // can throw where no sender exists yet (web): that is a
    // surfaced config error on the labelled loopback, never a
    // silent claim of relay delivery.
    HttpRelayTransport? relayTransport;
    if (relayConfig != null) {
      try {
        relayTransport = HttpRelayTransport(
          baseUri: relayConfig.endpoint,
          tokens: relayConfig.tokens,
          sender: createDefaultRelayHttpSender(),
        );
      } catch (_) {
        relayConfigError = true;
      }
    }
    // Peer chat only when BOTH halves exist: a paired peer key
    // and the configured relay transport. Pairing without a
    // relay would seal peer envelopes into the in-memory
    // loopback and call acceptance delivery — never claimed;
    // that state stays on the labelled self-chat until the
    // relay is configured too.
    final peerConfigured =
        identity != null && pairing != null && relayTransport != null;
    final chatController =
        identity == null &&
            journals == null &&
            relayTransport == null &&
            widget.relayConfigStore == null &&
            widget.peerPairingStore == null
        ? null
        : peerConfigured
        ? ChatController(
            transport: relayTransport,
            identity: identity,
            peerPublicKeyB64: pairing.publicKeyB64,
            myQueue: deviceQueueName(identity.fingerprint),
            peerQueue: pairing.peerQueue,
            outbox: journals?.outbox,
            seenJournal: journals?.seenJournal,
          )
        : ChatController.loopbackSelf(
            transport: relayTransport,
            identity: identity,
            outbox: journals?.outbox,
            seenJournal: journals?.seenJournal,
          );
    if (chatController != null) {
      widget.onChatControllerLoaded?.call(chatController);
    }
    return createMajlisRouter(
      activityRepository: _activityRepository,
      chatController: chatController,
      relayConfigStore: widget.relayConfigStore,
      relayConfigured: relayTransport != null,
      relayConfigError: relayConfigError,
      peerPairingStore: widget.peerPairingStore,
      ownPublicKeyB64: identity?.publicKeyB64,
      ownFingerprint: identity?.fingerprint,
      peerConfigured: peerConfigured,
      peerPairingError: peerPairingError,
      knowledgeRepository: InMemoryKnowledgeRepository(
        KnowledgeSnapshot(
          items: const [],
          usedBytes: 0,
          totalBytes: 200 * 1024 * 1024,
          fetchedAt: DateTime.now(),
        ),
      ),
    );
  }

  @override
  void dispose() {
    _router?.dispose();
    super.dispose();
  }

  ThemeData get _theme => ThemeData(
    brightness: Brightness.dark,
    scaffoldBackgroundColor: const Color(0xFF0A1628), // deep navy
    colorScheme: const ColorScheme.dark(
      primary: Color(0xFFD4AF37), // gold leader
      secondary: Color(0xFF4FC3F7), // sky member
      tertiary: Color(0xFF2EC4B6), // teal member
      surface: Color(0xFF12233F),
    ),
    useMaterial3: true,
    // Liquid-glass layer over navy-gold (2026-12-30): app bars are
    // translucent so the GlassBackground glows refract through.
    appBarTheme: const AppBarTheme(
      backgroundColor: Color(0xCC0A1628),
      foregroundColor: Colors.white,
      elevation: 0,
    ),
    cardTheme: const CardThemeData(color: MajlisGlass.fill, elevation: 0),
  );

  List<Locale> get _supportedLocales => [
    for (final info in catalog.supportedLocales) Locale(info.code),
  ];

  static const _delegates = [
    AppLocalizations.delegate,
    GlobalMaterialLocalizations.delegate,
    GlobalWidgetsLocalizations.delegate,
    GlobalCupertinoLocalizations.delegate,
  ];

  // Device-locale resolution with English fallback: Flutter's
  // default would fall back to supportedLocales.first (ar), so
  // resolve explicitly through the catalog (single source).
  Locale _resolveLocale(List<Locale>? deviceLocales, Iterable<Locale> _) =>
      Locale(
        catalog.resolveDeviceLanguageCode(
          (deviceLocales ?? const <Locale>[]).map(
            (locale) => locale.languageCode,
          ),
        ),
      );

  @override
  Widget build(BuildContext context) {
    final router = _router;
    if (router == null) {
      // Startup data still loading or failed: a plain localized
      // surface, never the app on an ephemeral identity or
      // in-memory journals.
      return MaterialApp(
        onGenerateTitle: (context) => AppLocalizations.of(context).appName,
        locale: widget.locale,
        supportedLocales: _supportedLocales,
        localizationsDelegates: _delegates,
        localeListResolutionCallback: _resolveLocale,
        debugShowCheckedModeBanner: false,
        theme: _theme,
        home: Builder(
          builder: (context) {
            final l10n = AppLocalizations.of(context);
            return Scaffold(
              body: Center(
                child: _startupLoading
                    ? CircularProgressIndicator(semanticsLabel: l10n.appName)
                    : Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Padding(
                            padding: const EdgeInsets.all(24),
                            child: Semantics(
                              liveRegion: true,
                              child: Text(
                                _storageLoadFailed == true
                                    ? l10n.chatStorageLoadFailed
                                    : l10n.identityLoadFailed,
                                textAlign: TextAlign.center,
                                style: const TextStyle(color: Colors.white),
                              ),
                            ),
                          ),
                          FilledButton(
                            onPressed: _loadStartup,
                            child: Text(l10n.retry),
                          ),
                        ],
                      ),
              ),
            );
          },
        ),
      );
    }
    return MaterialApp.router(
      onGenerateTitle: (context) => AppLocalizations.of(context).appName,
      locale: widget.locale,
      supportedLocales: _supportedLocales,
      localizationsDelegates: _delegates,
      localeListResolutionCallback: _resolveLocale,
      debugShowCheckedModeBanner: false,
      theme: _theme,
      routerConfig: router,
    );
  }
}
