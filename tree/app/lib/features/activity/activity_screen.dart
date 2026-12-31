import 'package:flutter/material.dart';

import 'activity_catalog.dart';
import 'activity_controller.dart';

/// One widget renders all 21 Activity screens from the catalog spec
/// (dedupe single-source: no per-screen widget copies).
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
    return Scaffold(
      appBar: AppBar(title: Text(spec.title)),
      body: ListenableBuilder(
        listenable: controller,
        builder: (context, _) {
          if (controller.loading) {
            return const Center(child: CircularProgressIndicator());
          }
          if (controller.error != null) {
            return Center(child: Text('حصل خطأ: ${controller.error}'));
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
                  const Text('لسا مفيش نشاط هنا'),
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
    return Scaffold(
      appBar: AppBar(title: const Text('النشاط')),
      body: ListView.builder(
        itemCount: visible.length,
        itemBuilder: (context, i) {
          final s = visible[i];
          return ListTile(
            leading: Icon(s.icon),
            title: Text(s.title),
            subtitle: Text(s.subtitle),
            onTap: () => onOpen(s),
          );
        },
      ),
    );
  }
}
