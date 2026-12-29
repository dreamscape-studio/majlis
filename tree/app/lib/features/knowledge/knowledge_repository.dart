import 'knowledge_models.dart';

/// Data boundary. The real Pachat-backed implementation is wired at
/// Leader integration (I-00); this slice ships the interface, an
/// in-memory fake for tests/previews, and no network or account access.
abstract class KnowledgeRepository {
  Future<KnowledgeSnapshot> load();
  Future<KnowledgeSnapshot> refresh();
  Future<void> cancelLocalUpload(String itemId);
  Future<void> retryLocalUpload(String itemId);
  Future<void> removeLocalItem(String itemId);
}

class KnowledgeLoadException implements Exception {
  const KnowledgeLoadException(this.message, {this.cached});
  final String message; // human-readable, never a raw code (spec 5)
  final KnowledgeSnapshot? cached;
}

class InMemoryKnowledgeRepository implements KnowledgeRepository {
  InMemoryKnowledgeRepository(this.snapshot, {this.failWith});
  KnowledgeSnapshot snapshot;
  final KnowledgeLoadException? failWith;

  @override
  Future<KnowledgeSnapshot> load() async {
    final failure = failWith;
    if (failure != null) throw failure;
    return snapshot;
  }

  @override
  Future<KnowledgeSnapshot> refresh() => load();

  void _drop(String itemId) {
    snapshot = KnowledgeSnapshot(
      items: [for (final i in snapshot.items) if (i.id != itemId) i],
      usedBytes: snapshot.usedBytes,
      totalBytes: snapshot.totalBytes,
      fetchedAt: snapshot.fetchedAt,
      fromCache: snapshot.fromCache,
    );
  }

  @override
  Future<void> cancelLocalUpload(String itemId) async => _drop(itemId);
  @override
  Future<void> retryLocalUpload(String itemId) async {}
  @override
  Future<void> removeLocalItem(String itemId) async => _drop(itemId);
}
