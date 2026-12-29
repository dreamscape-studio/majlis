import 'package:flutter_test/flutter_test.dart';
import 'package:majlis/features/connect_agent/agent_connection_machine.dart';

void main() {
  AgentConnectionMachine connected() {
    final machine = AgentConnectionMachine();
    final generation = machine.connect();
    expect(machine.markVerifying(generation), isTrue);
    expect(machine.markConnected(generation), isTrue);
    return machine;
  }

  test('connect then verify reaches connected', () {
    final machine = connected();
    expect(machine.state, AgentConnectionState.connected);
    expect(machine.failedAttempts, 0);
  });

  test('connected requires verifying first', () {
    final machine = AgentConnectionMachine();
    final generation = machine.connect();
    expect(() => machine.markConnected(generation), throwsStateError);
  });

  test('stale success after disconnect is ignored', () {
    final machine = AgentConnectionMachine();
    final generation = machine.connect();
    machine.markVerifying(generation);
    machine.disconnect();
    expect(machine.markConnected(generation), isFalse);
    expect(machine.state, AgentConnectionState.disconnecting);
  });

  test('verification rejection records failure and attempts', () {
    final machine = AgentConnectionMachine();
    final generation = machine.connect();
    machine.markVerifying(generation);
    expect(
      machine.fail(generation, ConnectionFailure.verificationRejected),
      isTrue,
    );
    expect(machine.state, AgentConnectionState.failed);
    expect(machine.failedAttempts, 1);
    expect(machine.nextBackoffSeconds, 1);
  });

  test('reconnect from connected passes through verifying', () {
    final machine = connected();
    final generation = machine.reconnect();
    expect(machine.state, AgentConnectionState.reconnecting);
    expect(machine.markVerifying(generation), isTrue);
    expect(machine.markConnected(generation), isTrue);
  });

  test('transient snapshot restores as interrupted disconnected', () {
    final restored = AgentConnectionMachine.restore(const {
      'state': 'verifying',
      'failure': 'none',
      'failedAttempts': 2,
    });
    expect(restored.state, AgentConnectionState.disconnected);
    expect(restored.failure, ConnectionFailure.interrupted);
    expect(restored.failedAttempts, 2);
  });
}
