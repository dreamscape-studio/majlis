/// لوحة حالة ربط الوكيل (I-72): عرض الحالة والأفعال المسموحة فقط.
///
/// اللوحة لا تنفذ أي اتصال بنفسها؛ تستدعي callbacks الطبقة الأعلى،
/// والأزرار تُعطَّل حسب حراس [AgentConnectionMachine] نفسها حتى لا
/// تعرض الواجهة فعلًا سترفضه آلة الحالات.
library;

import 'package:flutter/material.dart';

import 'agent_connection_machine.dart';

class AgentConnectionPanel extends StatelessWidget {
  const AgentConnectionPanel({
    super.key,
    required this.machine,
    required this.onConnect,
    required this.onReconnect,
    required this.onDisconnect,
  });

  final AgentConnectionMachine machine;
  final VoidCallback onConnect;
  final VoidCallback onReconnect;
  final VoidCallback onDisconnect;

  static const Color navy = Color(0xFF0B1F3A);
  static const Color gold = Color(0xFFC9A227);

  @override
  Widget build(BuildContext context) {
    final failure = machine.failureLabel;
    return Directionality(
      textDirection: TextDirection.rtl,
      child: Card(
        color: navy,
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            mainAxisSize: MainAxisSize.min,
            children: [
              Row(
                children: [
                  Icon(
                    machine.isConnected
                        ? Icons.link
                        : Icons.link_off,
                    color: gold,
                  ),
                  const SizedBox(width: 8),
                  Expanded(
                    child: Text(
                      machine.stateLabel,
                      style: const TextStyle(
                        color: Colors.white,
                        fontSize: 18,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                  ),
                  if (machine.isBusy)
                    const SizedBox(
                      width: 18,
                      height: 18,
                      child: CircularProgressIndicator(
                        strokeWidth: 2,
                        color: gold,
                      ),
                    ),
                ],
              ),
              if (failure.isNotEmpty) ...[
                const SizedBox(height: 8),
                Text(failure, style: const TextStyle(color: Colors.white70)),
              ],
              if (machine.state == AgentConnectionState.failed &&
                  machine.canReconnect) ...[
                const SizedBox(height: 4),
                Text(
                  'يمكن إعادة المحاولة بعد '
                  '${machine.nextBackoffSeconds} ثانية.',
                  style: const TextStyle(color: Colors.white70),
                ),
              ],
              const SizedBox(height: 16),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: [
                  FilledButton(
                    onPressed: machine.canConnect ? onConnect : null,
                    child: const Text('ربط'),
                  ),
                  OutlinedButton(
                    onPressed: machine.canReconnect ? onReconnect : null,
                    child: const Text('إعادة الربط'),
                  ),
                  TextButton(
                    onPressed: machine.canDisconnect ? onDisconnect : null,
                    child: const Text('قطع الربط'),
                  ),
                ],
              ),
            ],
          ),
        ),
      ),
    );
  }
}
