import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:majlis/features/connect_agent/agent_connection_machine.dart';
import 'package:majlis/features/connect_agent/agent_connection_panel.dart';

void main() {
  Future<void> pumpPanel(
    WidgetTester tester,
    AgentConnectionMachine machine,
  ) async {
    tester.view.physicalSize = const Size(390, 844);
    tester.view.devicePixelRatio = 1;
    addTearDown(tester.view.reset);
    await tester.pumpWidget(
      MaterialApp(
        home: Scaffold(
          body: AgentConnectionPanel(
            machine: machine,
            onConnect: () {},
            onReconnect: () {},
            onDisconnect: () {},
          ),
        ),
      ),
    );
  }

  testWidgets('disconnected enables connect only', (tester) async {
    await pumpPanel(tester, AgentConnectionMachine());
    expect(find.text('غير مرتبط'), findsOneWidget);
    final connect = tester.widget<FilledButton>(
      find.widgetWithText(FilledButton, 'ربط'),
    );
    expect(connect.onPressed, isNotNull);
    final disconnect = tester.widget<TextButton>(
      find.widgetWithText(TextButton, 'قطع الربط'),
    );
    expect(disconnect.onPressed, isNull);
  });

  testWidgets('connected enables reconnect and disconnect', (tester) async {
    final machine = AgentConnectionMachine();
    final generation = machine.connect();
    machine.markVerifying(generation);
    machine.markConnected(generation);
    await pumpPanel(tester, machine);
    expect(find.text('مرتبط'), findsOneWidget);
    final reconnect = tester.widget<OutlinedButton>(
      find.widgetWithText(OutlinedButton, 'إعادة الربط'),
    );
    expect(reconnect.onPressed, isNotNull);
  });

  testWidgets('failed shows reason and backoff hint', (tester) async {
    final machine = AgentConnectionMachine();
    final generation = machine.connect();
    machine.fail(generation, ConnectionFailure.network);
    await pumpPanel(tester, machine);
    expect(find.text('تعذّر الربط'), findsOneWidget);
    expect(find.textContaining('الشبكة'), findsOneWidget);
    expect(find.textContaining('ثانية'), findsOneWidget);
  });
}
