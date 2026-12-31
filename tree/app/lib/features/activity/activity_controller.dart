import 'package:flutter/foundation.dart';

import 'activity_models.dart';
import 'activity_repository.dart';

/// Holds events for one Activity screen. Dedupe single-source:
/// every ingest path funnels through [ingest], which keys by event
/// id, so duplicates from any source collapse exactly once here.
class ActivityController extends ChangeNotifier {
  ActivityController(this._repository);

  final ActivityRepository _repository;
  final Map<String, ActivityEvent> _byId = {};
  bool _loading = false;
  String? _error;

  bool get loading => _loading;
  String? get error => _error;

  List<ActivityEvent> get events {
    final list = _byId.values.toList()
      ..sort((a, b) => b.at.compareTo(a.at));
    return List.unmodifiable(list);
  }

  int get dedupedCount => _byId.length;

  void ingest(Iterable<ActivityEvent> incoming) {
    var changed = false;
    for (final e in incoming) {
      if (!_byId.containsKey(e.id)) {
        _byId[e.id] = e;
        changed = true;
      }
    }
    if (changed) notifyListeners();
  }

  Future<void> load(String screenId) async {
    _loading = true;
    _error = null;
    notifyListeners();
    try {
      ingest(await _repository.load(screenId));
    } catch (e) {
      _error = '$e';
    } finally {
      _loading = false;
      notifyListeners();
    }
  }

  void clear() {
    _byId.clear();
    notifyListeners();
  }
}
