import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:go_router/go_router.dart';

import 'features/activity/durable_activity_repository.dart';
import 'features/activity/secure_activity_store.dart';
import 'features/design/liquid_glass.dart';
import 'l10n/generated/app_localizations.dart';
import 'l10n/l10n_catalog.dart' as catalog;
import 'features/knowledge/knowledge_models.dart';
import 'features/knowledge/knowledge_repository.dart';
import 'features/routing/majlis_router.dart';
import 'features/security/secure_key_store.dart';

export 'features/home/team_home_screen.dart';

void main() => runApp(const MajlisApp());

class MajlisApp extends StatefulWidget {
  const MajlisApp({super.key, this.locale});

  /// Explicit UI locale (settings override / tests). Null follows the
  /// device: first supported of the 14 launch locales wins, otherwise
  /// English (decided 2026-12-31; Arabic keeps full RTL).
  final Locale? locale;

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

  // One router for the app's lifetime; the Knowledge repository is
  // in-memory until the sync slice wires the real store.
  late final GoRouter _router = createMajlisRouter(
    activityRepository: _activityRepository,
    knowledgeRepository: InMemoryKnowledgeRepository(
      KnowledgeSnapshot(
        items: const [],
        usedBytes: 0,
        totalBytes: 200 * 1024 * 1024,
        fetchedAt: DateTime.now(),
      ),
    ),
  );

  @override
  void dispose() {
    _router.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp.router(
      onGenerateTitle: (context) => AppLocalizations.of(context).appName,
      locale: widget.locale,
      supportedLocales: [
        for (final info in catalog.supportedLocales) Locale(info.code),
      ],
      localizationsDelegates: const [
        AppLocalizations.delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],
      // Device-locale resolution with English fallback: Flutter's
      // default would fall back to supportedLocales.first (ar), so
      // resolve explicitly through the catalog (single source).
      localeListResolutionCallback: (deviceLocales, supported) => Locale(
        catalog.resolveDeviceLanguageCode(
          (deviceLocales ?? const <Locale>[]).map(
            (locale) => locale.languageCode,
          ),
        ),
      ),
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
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
      ),
      routerConfig: _router,
    );
  }
}
