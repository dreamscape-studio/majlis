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

  test('R1 settled duplicates same generation return false', () {
    final machine = AgentConnectionMachine();
    final generation = machine.connect();
    expect(machine.markVerifying(generation), isTrue);
    expect(machine.markVerifying(generation), isFalse);
    expect(machine.markConnected(generation), isTrue);
    expect(machine.markConnected(generation), isFalse);
    expect(machine.state, AgentConnectionState.connected);
  });

  test('R1 duplicate fail does not recount', () {
    final machine = AgentConnectionMachine();
    final generation = machine.connect();
    expect(machine.fail(generation, ConnectionFailure.network), isTrue);
    expect(machine.fail(generation, ConnectionFailure.timeout), isFalse);
    expect(machine.failedAttempts, 1);
    expect(machine.failure, ConnectionFailure.network);
  });

  test('R2 connected drop and disconnect timeout exit to failed', () {
    final dropped = connected();
    expect(
      dropped.fail(dropped.generation, ConnectionFailure.network),
      isTrue,
    );
    expect(dropped.state, AgentConnectionState.failed);
    expect(dropped.canDisconnect, isFalse);

    final machine = connected();
    final generation = machine.disconnect();
    expect(machine.fail(generation, ConnectionFailure.timeout), isTrue);
    expect(machine.state, AgentConnectionState.failed);
    expect(machine.markDisconnected(generation), isFalse);
  });

  test('R3 backoff unified with five attempt limit', () {
    expect(
      [for (var n = 0; n < 8; n++) AgentConnectionLimits.backoffSeconds(n)],
      [0, 1, 2, 4, 8, 16, 16, 16],
    );
    expect(AgentConnectionLimits.maxReconnectAttempts, 5);
  });
}
