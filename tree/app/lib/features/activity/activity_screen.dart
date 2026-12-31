import 'package:flutter/material.dart';

import '../../l10n/generated/app_localizations.dart';
import 'activity_catalog.dart';
import 'activity_controller.dart';
import 'activity_titles.dart';

/// One widget renders all 21 Activity screens from the catalog spec
/// (dedupe single-source: no per-screen widget copies). Screen chrome
/// strings via AppLocalizations (activity* keys, Q05 slice) and
/// catalog titles via activity_titles.dart (Q08); subtitles still
/// Arabic from the catalog pending their own slice.
class ActivityScreen extends StatelessWidget {
  const ActivityScreen({
    super.key,
    required this.spec,
    required this.controller,
  });

  final ActivityScreenSpec spec;
  final ActivityController controller;

  @override
  Widget build(BuildContext context) {
    final l10n = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(spec.localizedTitle(l10n))),
      body: ListenableBuilder(
        listenable: controller,
        builder: (context, _) {
          if (controller.loading) {
            return const Center(child: CircularProgressIndicator());
          }
          if (controller.error != null) {
            return Center(
              child: Text(l10n.activityError('${controller.error}')));
          }
          final events = controller.events;
          if (events.isEmpty) {
            return Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(spec.icon, size: 48),
                  const SizedBox(height: 12),
                  Text(spec.subtitle),
                  const SizedBox(height: 8),
                  Text(l10n.activityEmpty),
                ],
              ),
            );
          }
          return ListView.builder(
            itemCount: events.length,
            itemBuilder: (context, i) {
              final e = events[i];
              return ListTile(
                leading: Icon(spec.icon),
                title: Text(e.title),
                subtitle: Text(e.actor),
              );
            },
          );
        },
      ),
    );
  }
}

/// Activity index: Simple mode lists 14, Pro mode lists all 21.
/// HELP and ACCESSIBILITY are always listed (ungated).
class ActivityIndexScreen extends StatelessWidget {
  const ActivityIndexScreen({
    super.key,
    required this.proMode,
    required this.onOpen,
  });

  final bool proMode;
  final void Function(ActivityScreenSpec spec) onOpen;

  @override
  Widget build(BuildContext context) {
    final visible = ActivityCatalog.visibleIn(proMode: proMode);
    final l10n = AppLocalizations.of(context);
    return Scaffold(
      appBar: AppBar(title: Text(l10n.activityTitle)),
      body: ListView.builder(
        itemCount: visible.length,
        itemBuilder: (context, i) {
          final s = visible[i];
          return ListTile(
            leading: Icon(s.icon),
            title: Text(s.localizedTitle(l10n)),
            subtitle: Text(s.subtitle),
            onTap: () => onOpen(s),
          );
        },
      ),
    );
  }
}
