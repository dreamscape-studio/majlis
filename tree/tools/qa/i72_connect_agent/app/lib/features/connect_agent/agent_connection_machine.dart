/// آلة حالات دورة حياة ربط وكيل بمجلس (I-72).
///
/// ملف نقي: لا يستورد Flutter ولا أي مكتبة خارجية، ولا يحتفظ بأي سر
/// أو رمز تحقق. كل محاولة تحمل رقم جيل (generation)؛ أي نتيجة متأخرة
/// من محاولة سابقة تُتجاهل بدل أن تُفسد الحالة الحالية.

/// حالات ربط الوكيل.
enum AgentConnectionState {
  disconnected,
  connecting,
  verifying,
  connected,
  disconnecting,
  reconnecting,
  failed,
}

/// أسباب فشل معلنة بلا أي تفاصيل حساسة.
enum ConnectionFailure {
  none,
  network,
  verificationRejected,
  verificationExpired,
  timeout,
  cancelled,
  interrupted,
  unknown,
}

/// حدود إعادة المحاولة والتراجع الزمني.
abstract final class AgentConnectionLimits {
  static const int maxReconnectAttempts = 5;

  /// تراجع حتمي بالثواني حسب رقم المحاولة الفاشلة (1-based)، بسقف 60.
  static int backoffSeconds(int failedAttempts) {
    if (failedAttempts <= 0) return 0;
    const table = <int>[1, 2, 4, 8, 16, 30, 60];
    final index = failedAttempts - 1;
    return table[index >= table.length ? table.length - 1 : index];
  }
}

/// رسائل عربية للحالات وأسباب الفشل.
abstract final class AgentConnectionMessages {
  static String stateLabel(AgentConnectionState state) {
    return switch (state) {
      AgentConnectionState.disconnected => 'غير مرتبط',
      AgentConnectionState.connecting => 'جارٍ الربط…',
      AgentConnectionState.verifying => 'جارٍ التحقق…',
      AgentConnectionState.connected => 'مرتبط',
      AgentConnectionState.disconnecting => 'جارٍ قطع الربط…',
      AgentConnectionState.reconnecting => 'جارٍ إعادة الربط…',
      AgentConnectionState.failed => 'تعذّر الربط',
    };
  }

  static String failureLabel(ConnectionFailure failure) {
    return switch (failure) {
      ConnectionFailure.none => '',
      ConnectionFailure.network => 'تعذّر الوصول إلى الشبكة.',
      ConnectionFailure.verificationRejected => 'رفض الطرف الآخر التحقق.',
      ConnectionFailure.verificationExpired => 'انتهت صلاحية التحقق؛ أعد المحاولة.',
      ConnectionFailure.timeout => 'انتهت مهلة الانتظار.',
      ConnectionFailure.cancelled => 'أُلغيت المحاولة.',
      ConnectionFailure.interrupted => 'انقطعت المحاولة قبل اكتمالها.',
      ConnectionFailure.unknown => 'حدث خطأ غير معروف.',
    };
  }
}

/// آلة حالات الربط/التحقق/القطع/إعادة الربط بانتقالات مضبوطة.
///
/// - [connect]: من disconnected أو failed فقط، ويرجع رقم جيل المحاولة.
/// - [markVerifying] ثم [markConnected]: بجيل المحاولة الحالي فقط؛
///   أي جيل قديم يرجع false دون تغيير الحالة (نتيجة متأخرة).
/// - [fail]: من حالة انتقالية بجيل حالي، ويزيد عداد المحاولات الفاشلة.
/// - [disconnect]: يبطل أي محاولة جارية بزيادة الجيل، ثم
///   [markDisconnected] بجيل القطع نفسه.
/// - [reconnect]: من connected، أو من failed ما دام العداد دون الحد.
/// - نجاح الربط يصفّر عداد الفشل وسبب الفشل.
class AgentConnectionMachine {
  AgentConnectionMachine();

  AgentConnectionState _state = AgentConnectionState.disconnected;
  ConnectionFailure _failure = ConnectionFailure.none;
  int _generation = 0;
  int _failedAttempts = 0;

  AgentConnectionState get state => _state;
  ConnectionFailure get failure => _failure;
  int get generation => _generation;
  int get failedAttempts => _failedAttempts;
  String get stateLabel => AgentConnectionMessages.stateLabel(_state);
  String get failureLabel => AgentConnectionMessages.failureLabel(_failure);

  bool get isBusy =>
      _state == AgentConnectionState.connecting ||
      _state == AgentConnectionState.verifying ||
      _state == AgentConnectionState.disconnecting ||
      _state == AgentConnectionState.reconnecting;
  bool get isConnected => _state == AgentConnectionState.connected;
  bool get canConnect =>
      _state == AgentConnectionState.disconnected ||
      _state == AgentConnectionState.failed;
  bool get canDisconnect =>
      _state != AgentConnectionState.disconnected &&
      _state != AgentConnectionState.disconnecting;
  bool get canReconnect =>
      _state == AgentConnectionState.connected ||
      (_state == AgentConnectionState.failed &&
          _failedAttempts < AgentConnectionLimits.maxReconnectAttempts);

  /// مهلة الانتظار المقترحة قبل إعادة الربط بعد آخر فشل.
  int get nextBackoffSeconds =>
      AgentConnectionLimits.backoffSeconds(_failedAttempts);

  int connect() {
    if (!canConnect) {
      throw StateError('لا يمكن بدء الربط والحالة الحالية: $stateLabel.');
    }
    _generation++;
    _failure = ConnectionFailure.none;
    _state = AgentConnectionState.connecting;
    return _generation;
  }

  int reconnect() {
    if (!canReconnect) {
      throw StateError('لا يمكن إعادة الربط والحالة الحالية: $stateLabel.');
    }
    _generation++;
    _failure = ConnectionFailure.none;
    _state = AgentConnectionState.reconnecting;
    return _generation;
  }

  bool markVerifying(int generation) {
    if (generation != _generation) return false;
    if (_state != AgentConnectionState.connecting &&
        _state != AgentConnectionState.reconnecting) {
      throw StateError('لا يمكن بدء التحقق والحالة الحالية: $stateLabel.');
    }
    _state = AgentConnectionState.verifying;
    return true;
  }

  bool markConnected(int generation) {
    if (generation != _generation) return false;
    if (_state != AgentConnectionState.verifying) {
      throw StateError('لا يمكن إعلان الربط قبل التحقق: $stateLabel.');
    }
    _state = AgentConnectionState.connected;
    _failure = ConnectionFailure.none;
    _failedAttempts = 0;
    return true;
  }

  bool fail(int generation, ConnectionFailure failure) {
    if (generation != _generation) return false;
    if (_state != AgentConnectionState.connecting &&
        _state != AgentConnectionState.verifying &&
        _state != AgentConnectionState.reconnecting) {
      throw StateError('لا يمكن إعلان الفشل والحالة الحالية: $stateLabel.');
    }
    _state = AgentConnectionState.failed;
    _failure =
        failure == ConnectionFailure.none ? ConnectionFailure.unknown : failure;
    _failedAttempts++;
    return true;
  }

  /// بدء القطع؛ يبطل فورًا أي نتيجة متأخرة من المحاولة الجارية.
  int disconnect() {
    if (!canDisconnect) {
      throw StateError('لا يمكن قطع الربط والحالة الحالية: $stateLabel.');
    }
    _generation++;
    _state = AgentConnectionState.disconnecting;
    return _generation;
  }

  bool markDisconnected(int generation) {
    if (generation != _generation) return false;
    if (_state != AgentConnectionState.disconnecting) {
      throw StateError('لا يمكن إعلان القطع والحالة الحالية: $stateLabel.');
    }
    _state = AgentConnectionState.disconnected;
    _failure = ConnectionFailure.none;
    _failedAttempts = 0;
    return true;
  }

  /// لقطة قابلة للحفظ بلا أسرار: الحالة وسبب الفشل وعداد المحاولات فقط.
  Map<String, Object?> snapshot() => <String, Object?>{
        'state': _state.name,
        'failure': _failure.name,
        'failedAttempts': _failedAttempts,
      };

  /// استرجاع لقطة محفوظة. الحالات الانتقالية لا تُستأنف بعد إعادة تشغيل:
  /// ترجع إلى disconnected بسبب interrupted، وconnected تبقى كما هي
  /// بانتظار تحقق الطبقة الأعلى من الجلسة الفعلية.
  static AgentConnectionMachine restore(Map<String, Object?> snapshot) {
    final machine = AgentConnectionMachine();
    final stateName = snapshot['state'];
    final failureName = snapshot['failure'];
    final attempts = snapshot['failedAttempts'];
    machine._failedAttempts =
        attempts is int && attempts > 0 ? attempts : 0;
    final restored = AgentConnectionState.values
        .where((s) => s.name == stateName)
        .firstOrNull;
    if (restored == null ||
        restored == AgentConnectionState.connecting ||
        restored == AgentConnectionState.verifying ||
        restored == AgentConnectionState.disconnecting ||
        restored == AgentConnectionState.reconnecting) {
      machine._state = AgentConnectionState.disconnected;
      machine._failure = restored == null
          ? ConnectionFailure.unknown
          : ConnectionFailure.interrupted;
      return machine;
    }
    machine._state = restored;
    machine._failure = ConnectionFailure.values
            .where((f) => f.name == failureName)
            .firstOrNull ??
        ConnectionFailure.none;
    return machine;
  }
}
