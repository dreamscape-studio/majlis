import 'package:flutter/material.dart';

import '../../l10n/generated/app_localizations.dart';
import 'activity_catalog.dart';
import 'activity_titles.dart';

/// FD3 CA2DX4 layer: catalog-driven accessibility semantics.
/// Every Activity screen announces its localized title (Q08),
/// subtitle, position and tier mode — all from the 14 ARB
/// catalogs, no hardcoded fragments. HELP and ACCESSIBILITY stay
/// ungated and reachable with large text and screen readers in
/// Simple mode. Help bodies are the `activity<Screen>Help` ARB
/// keys, resolved by [ActivityScreenLocalization.localizedHelp]
/// (unknown id throws, never a silent fallback).
class ActivitySemantics extends StatelessWidget {
  const ActivitySemantics({
    super.key,
    required this.spec,
    required this.child,
  });

  final ActivityScreenSpec spec;
  final Widget child;

  String label(AppLocalizations l10n) {
    final index = ActivityCatalog.screens.indexOf(spec) + 1;
    final mode = spec.isPro
        ? l10n.activityProModeSemantics
        : l10n.activitySimpleModeSemantics;
    return '${spec.localizedTitle(l10n)}. ${spec.localizedSubtitle(l10n)}. '
        '${l10n.activityScreenPosition(index, ActivityCatalog.screens.length)}. '
        '$mode.';
  }

  @override
  Widget build(BuildContext context) {
    return Semantics(
      container: true,
      label: label(AppLocalizations.of(context)),
      child: ExcludeSemantics(child: child),
    );
  }
}
