// I-07 Knowledge/files UI slice. Owner: DreamScape Muse 8 (G1/8).
// Spec: I14-MUSE8-KNOWLEDGE-FILES-UX.md (R1-R3 accepted, seq 7560).
// No delete/archive/rename/replace/upload-start action exists in this slice.

enum KnowledgeKind { document, image, archive, link, note }

/// Local items whose upload started outside this screen (spec R2).
/// This screen only follows them: cancel / retry / remove-local.
enum LocalUploadState { none, uploading, failed }

enum KnowledgeFilter { all, mine, status, deliveries, images, linksNotes }

enum KnowledgeSort { newest, name, largest, oldest }

/// The ten mandatory states of spec section 5.
enum KnowledgeViewState {
  loading,
  empty,
  noResults,
  filterEmpty,
  networkError,
  offline,
  uploading,
  uploadFailed,
  tooLargeToPreview,
  noPermission,
  ready,
}

class KnowledgeItem {
  const KnowledgeItem({
    required this.id,
    required this.name,
    required this.kind,
    required this.owner,
    required this.sizeBytes,
    required this.addedAt,
    this.taskNumber,
    this.replacedAt,
    this.hash,
    this.url,
    this.previewText,
    this.canOpen = true,
    this.isMine = false,
    this.uploadState = LocalUploadState.none,
    this.uploadProgress = 0,
    this.uploadError,
  });

  final String id;
  final String name;
  final KnowledgeKind kind;
  final String owner;
  final int sizeBytes;
  final DateTime addedAt;

  /// Explicit task number such as 'I-14' or 'M-785' (spec section 2).
  /// When null it is derived from the file name by [derivedTaskNumber].
  final String? taskNumber;
  final DateTime? replacedAt;
  final String? hash;
  final Uri? url;
  final String? previewText;
  final bool canOpen;
  final bool isMine;
  final LocalUploadState uploadState;
  final double uploadProgress; // 0..1, local items only
  final String? uploadError;

  DateTime get changedAt => replacedAt ?? addedAt;
  bool get isReplaced => replacedAt != null;

  /// "New" is based on addedAt, never on replacedAt (spec section 3).
  bool isNew(DateTime now) =>
      now.difference(addedAt) < const Duration(hours: 24) &&
      !addedAt.isAfter(now);

  bool get isStatusFile => name.toUpperCase().contains('-STATUS');
  bool get isDelivery =>
      RegExp(r'^[A-Z]\d+-|DELIVERY|REVIEW').hasMatch(name.toUpperCase());

  /// Task number from the name: a leading 'I14-' / 'I-14-' token, or a
  /// hyphenated 'M-785' token anywhere. 'MUSE8-STATUS' yields null.
  String? get derivedTaskNumber {
    final lead = RegExp(r'^([A-Za-z])-?(\d+)(?=[-_.]|$)').firstMatch(name);
    if (lead != null) return '${lead.group(1)}-${lead.group(2)}';
    final inner = RegExp(r'\b([A-Za-z])-(\d+)\b').firstMatch(name);
    if (inner != null) return '${inner.group(1)}-${inner.group(2)}';
    return null;
  }

  String? get effectiveTaskNumber => taskNumber ?? derivedTaskNumber;

  String get extension {
    final dot = name.lastIndexOf('.');
    return dot < 0 ? '' : name.substring(dot + 1).toLowerCase();
  }
}

class KnowledgeSnapshot {
  const KnowledgeSnapshot({
    required this.items,
    required this.usedBytes,
    required this.totalBytes,
    required this.fetchedAt,
    this.fromCache = false,
  });

  final List<KnowledgeItem> items;
  final int usedBytes;
  final int totalBytes; // 200 MB group budget
  final DateTime fetchedAt;
  final bool fromCache;
}
