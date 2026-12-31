// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Japanese (`ja`).
class AppLocalizationsJa extends AppLocalizations {
  AppLocalizationsJa([String locale = 'ja']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get home => 'ホーム';

  @override
  String get agents => 'エージェント';

  @override
  String get tasks => 'タスク';

  @override
  String get knowledge => 'ナレッジ';

  @override
  String get settings => '設定';

  @override
  String get ambassador => 'アンバサダー';

  @override
  String get addAgent => 'エージェントを追加';

  @override
  String get search => '検索';

  @override
  String get save => '保存';

  @override
  String get cancel => 'キャンセル';

  @override
  String get delete => '削除';

  @override
  String get edit => '編集';

  @override
  String get done => '完了';

  @override
  String get back => '戻る';

  @override
  String get next => '次へ';

  @override
  String get loading => '読み込み中…';

  @override
  String get errorGeneric => 'エラーが発生しました';

  @override
  String get emptyState => 'まだ何もありません';

  @override
  String get retry => '再試行';

  @override
  String get signIn => 'サインイン';

  @override
  String get signOut => 'サインアウト';

  @override
  String get profile => 'プロフィール';

  @override
  String get notifications => '通知';

  @override
  String get language => '言語';

  @override
  String get theme => 'テーマ';

  @override
  String get simpleMode => 'シンプル';

  @override
  String get proMode => 'プロ';

  @override
  String get statusOnline => 'オンライン';

  @override
  String get statusOffline => 'オフライン';

  @override
  String get statusBusy => '取り込み中';

  @override
  String get waiting => '待機中';

  @override
  String get connected => '接続済み';

  @override
  String get disconnected => '切断済み';

  @override
  String get confirm => '確認';

  @override
  String get close => '閉じる';

  @override
  String get help => 'ヘルプ';

  @override
  String get about => '概要';

  @override
  String version(String version) {
    return 'バージョン $version';
  }

  @override
  String welcomeUser(String name) {
    return 'ようこそ、$name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 件のタスク',
      one: '1 件のタスク',
      zero: 'タスクなし',
    );
    return '$_temp0';
  }

  @override
  String get chatTitle => 'チャット';

  @override
  String get chatMessages => 'メッセージ';

  @override
  String get chatLoopbackNotice =>
      'ローカル・ループバック・チャット：メッセージはローカルリレーを通じてこのデバイスで封印・開封されます';

  @override
  String get chatEmpty => 'メッセージはまだありません — 最初の一通を書いてください';

  @override
  String get chatComposeHint => 'メッセージを書く…';

  @override
  String get chatSend => '送信';

  @override
  String get chatRefresh => '更新';

  @override
  String get chatSendFailed => '送信できませんでした';

  @override
  String get chatFailedToOpen => '開けなかったメッセージ';

  @override
  String get chatProEnvelope => '封印された封筒';

  @override
  String get activityTitle => 'アクティビティ';

  @override
  String get activityEmpty => 'ここにはまだアクティビティがありません';

  @override
  String activityError(String error) {
    return 'エラーが発生しました：$error';
  }

  @override
  String get activityOverviewTitle => '概要';

  @override
  String get activityTimelineTitle => 'タイムライン';

  @override
  String get activityMentionsTitle => 'メンション';

  @override
  String get activityTasksTitle => 'タスク';

  @override
  String get activityApprovalsTitle => '承認';

  @override
  String get activityFilesTitle => 'ファイル';

  @override
  String get activityAgentsTitle => 'エージェント';

  @override
  String get activityRunsTitle => '実行';

  @override
  String get activityMessagesTitle => 'メッセージ';

  @override
  String get activityNotificationsTitle => '通知';

  @override
  String get activitySearchTitle => 'アクティビティ検索';

  @override
  String get activitySavedTitle => '保存済み';

  @override
  String get activityHelpTitle => 'ヘルプ';

  @override
  String get activityAccessibilityTitle => 'アクセシビリティ';

  @override
  String get activityDiagnosticsTitle => '診断';

  @override
  String get activityAuditLogTitle => '監査ログ';

  @override
  String get activityRelayActivityTitle => 'リレーアクティビティ';

  @override
  String get activityTokenUsageTitle => 'トークン使用量';

  @override
  String get activityMergeQueueTitle => 'マージキュー';

  @override
  String get activityGatesTitle => '品質ゲート';

  @override
  String get activityExportsTitle => 'エクスポート';

  @override
  String get activityOverviewSubtitle => 'チームのアクティビティの概要';

  @override
  String get activityTimelineSubtitle => 'すべてのイベントを順番に';

  @override
  String get activityMentionsSubtitle => '誰がいつあなたにメンションしたか';

  @override
  String get activityTasksSubtitle => 'あなたのタスクとその状態';

  @override
  String get activityApprovalsSubtitle => 'あなたの判断が必要なリクエスト';

  @override
  String get activityFilesSubtitle => '最近変更されたファイル';

  @override
  String get activityAgentsSubtitle => '各エージェントの状態';

  @override
  String get activityRunsSubtitle => '最近の実行とその結果';

  @override
  String get activityMessagesSubtitle => 'チームの最新メッセージ';

  @override
  String get activityNotificationsSubtitle => '注意が必要なアラート';

  @override
  String get activitySearchSubtitle => 'すべてのアクティビティを検索';

  @override
  String get activitySavedSubtitle => '後で見るために保存した項目';

  @override
  String get activityHelpSubtitle => 'すべての画面をわかりやすい言葉で説明';

  @override
  String get activityAccessibilitySubtitle => 'ズーム、コントラスト、スクリーンリーダー';

  @override
  String get activityDiagnosticsSubtitle => 'システムの詳細な状態';

  @override
  String get activityAuditLogSubtitle => '誰がいつ何をしたか';

  @override
  String get activityRelayActivitySubtitle => '接続とリレーの状態';

  @override
  String get activityTokenUsageSubtitle => 'エージェントごとの使用量';

  @override
  String get activityMergeQueueSubtitle => 'マージ待ちのスライス';

  @override
  String get activityGatesSubtitle => '品質ゲートの結果';

  @override
  String get activityExportsSubtitle => 'アクティビティとレポートをエクスポート';

  @override
  String get activityOverviewHelp => 'チームのアクティビティの概要。「アクティビティ」メニューから開いてください。';

  @override
  String get activityTimelineHelp => 'すべてのイベントを順番に。「アクティビティ」メニューから開いてください。';

  @override
  String get activityMentionsHelp => '誰がいつあなたにメンションしたか。「アクティビティ」メニューから開いてください。';

  @override
  String get activityTasksHelp => 'あなたのタスクとその状態。「アクティビティ」メニューから開いてください。';

  @override
  String get activityApprovalsHelp => 'あなたの判断が必要なリクエスト。「アクティビティ」メニューから開いてください。';

  @override
  String get activityFilesHelp => '最近変更されたファイル。「アクティビティ」メニューから開いてください。';

  @override
  String get activityAgentsHelp => '各エージェントの状態。「アクティビティ」メニューから開いてください。';

  @override
  String get activityRunsHelp => '最近の実行とその結果。「アクティビティ」メニューから開いてください。';

  @override
  String get activityMessagesHelp => 'チームの最新メッセージ。「アクティビティ」メニューから開いてください。';

  @override
  String get activityNotificationsHelp => '注意が必要なアラート。「アクティビティ」メニューから開いてください。';

  @override
  String get activitySearchHelp => 'すべてのアクティビティを検索。「アクティビティ」メニューから開いてください。';

  @override
  String get activitySavedHelp => '後で見るために保存した項目。「アクティビティ」メニューから開いてください。';

  @override
  String get activityHelpHelp => 'すべての画面をわかりやすい言葉で説明。「アクティビティ」メニューから開いてください。';

  @override
  String get activityAccessibilityHelp => 'ズーム、コントラスト、スクリーンリーダー。「アクティビティ」メニューから開いてください。';

  @override
  String get activityDiagnosticsHelp => 'システムの詳細な状態。「アクティビティ」メニューから開いてください。';

  @override
  String get activityAuditLogHelp => '誰がいつ何をしたか。「アクティビティ」メニューから開いてください。';

  @override
  String get activityRelayActivityHelp => '接続とリレーの状態。「アクティビティ」メニューから開いてください。';

  @override
  String get activityTokenUsageHelp => 'エージェントごとの使用量。「アクティビティ」メニューから開いてください。';

  @override
  String get activityMergeQueueHelp => 'マージ待ちのスライス。「アクティビティ」メニューから開いてください。';

  @override
  String get activityGatesHelp => '品質ゲートの結果。「アクティビティ」メニューから開いてください。';

  @override
  String get activityExportsHelp => 'アクティビティとレポートをエクスポート。「アクティビティ」メニューから開いてください。';

  @override
  String activityScreenPosition(int index, int total) {
    return '$total 画面中 $index 画面目';
  }

  @override
  String get activitySimpleModeSemantics => 'シンプルモード';

  @override
  String get activityProModeSemantics => 'プロモード';

  @override
  String get knowledgeTitle => 'ナレッジとファイル';

  @override
  String get knowledgeSearchHint => '名前、所有者、タスク番号で検索';

  @override
  String get knowledgeEmpty => 'ファイルはまだありません';

  @override
  String knowledgeNoResults(String query) {
    return '「$query」の結果はありません';
  }

  @override
  String get knowledgeClearSearch => '検索をクリア';

  @override
  String get knowledgeLoading => 'ナレッジを読み込み中…';

  @override
  String knowledgeOffline(String time) {
    return 'オフライン — $time の最後に保存されたコピー';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '更新しました、$count 件',
      one: '更新しました、1 件',
      zero: '更新しました、0 件',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => '置き換え済み';

  @override
  String get knowledgeNew => '新規';

  @override
  String knowledgeUploading(int percent) {
    return 'アップロード中 $percent%';
  }

  @override
  String get knowledgeUploadFailed => 'アップロードに失敗しました';

  @override
  String get knowledgeDownload => 'ダウンロード';

  @override
  String get knowledgeCopyName => '名前をコピー';

  @override
  String get knowledgeCopyId => 'IDをコピー';

  @override
  String get knowledgeCopied => 'コピーしました';

  @override
  String get knowledgeNewerVersion => 'このファイルは新しいバージョンに置き換えられました';

  @override
  String get knowledgeReload => '再読み込み';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used / $total';
  }

  @override
  String get knowledgeFilterAll => 'すべて';

  @override
  String get knowledgeFilterMine => 'マイファイル';

  @override
  String get knowledgeFilterStatus => 'ステータスファイル';

  @override
  String get knowledgeFilterDeliveries => '納品物';

  @override
  String get knowledgeFilterImages => '画像';

  @override
  String get knowledgeFilterLinksNotes => 'リンクとメモ';

  @override
  String get knowledgeSortNewest => '最近変更';

  @override
  String get knowledgeSortName => '名前 A–Z';

  @override
  String get knowledgeSortLargest => '大きい順';

  @override
  String get knowledgeSortOldest => '古い順';

  @override
  String get knowledgeShowAll => 'すべて表示';

  @override
  String get knowledgeUpdatesAvailable => '更新があります';

  @override
  String get knowledgeNoPermission => 'この項目を開く権限がありません';

  @override
  String get knowledgeCancelUpload => 'アップロードをキャンセル';

  @override
  String get knowledgeRemoveLocal => 'ローカルリストから削除';

  @override
  String get knowledgeTooLargeToPreview => 'ここでプレビューするには大きすぎます';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 件の結果',
      one: '1 件の結果',
      zero: '0 件の結果',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => '新しいものはありません';

  @override
  String get knowledgeFilterEmpty => 'このフィルターに項目がありません';

  @override
  String knowledgeOpenExternal(String host) {
    return '外部リンクを開く: $host';
  }

  @override
  String get knowledgeView => '表示';

  @override
  String get knowledgeRefresh => '更新';

  @override
  String knowledgeCachedError(String reason, String time) {
    return '更新できませんでした: $reason — $time の保存済みコピーを表示しています';
  }

  @override
  String get knowledgeJustNow => 'たった今';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 分前',
      one: '$count 分前',
      zero: '0 分前',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 時間前',
      one: '$count 時間前',
      zero: '0 時間前',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 日前',
      one: '$count 日前',
      zero: '0 日前',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => '並び替え';

  @override
  String get knowledgeFileType => 'ファイルの種類';

  @override
  String get knowledgeAddedOn => '追加日';

  @override
  String get knowledgeUnavailableHere => 'ここでは利用できません';

  @override
  String get knowledgePreviewUnavailable => 'プレビューを読み込めませんでした';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => 'この項目はもう存在しません';

  @override
  String get knowledgeLoadMore => 'さらに読み込む';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return '$total 件中 $visible 件を表示';
  }

  @override
  String knowledgeStaleCache(String time) {
    return '$time の保存済みコピーは古い可能性があります';
  }

  @override
  String get homeTitle => 'Majlis — あなたのチーム';

  @override
  String get homeLeader => 'リーダー';

  @override
  String get homeLeaderRole => 'チームを率いてレビューします';

  @override
  String get homeWorkingNow => '作業中';

  @override
  String get homeLeaderTask => 'あらゆるスタイルとリソースを私たちの仕事に適用し、在庫を Majlis の実際の価値に変えています。';

  @override
  String get homeProgressLabel => '実装タスクの進捗';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — チェック $passed/$total';
  }

  @override
  String get homeTeamMembers => 'チームメンバー';

  @override
  String homeTeamSummary(int count) {
    return '$count エージェント — 全員に番号付きタスク';
  }

  @override
  String get homeNewTask => '新しいタスク';

  @override
  String get homeNavTeam => 'チーム';

  @override
  String get routerProMode => 'プロモード';

  @override
  String get routerProModeOnSubtitle => '深い画面が開いています';

  @override
  String get routerProModeOffSubtitle => 'シンプルな画面のみ — 深い画面を使うにはオンにしてください';

  @override
  String get routerProTools => 'プロツール';

  @override
  String get routerProToolsBody => '深さの画面はそのスライスと一緒に届きます';

  @override
  String get routerNotFound => 'このページは存在しません';

  @override
  String get routerBackToTeam => 'チームに戻る';

  @override
  String get homeLeaderInitial => 'リ';

  @override
  String get homeStateWorking => '実行中';

  @override
  String get homeStateThinking => '思考中';

  @override
  String get homeStateWaiting => '待機中';

  @override
  String get activityStubTitle => 'サンプルデータ';

  @override
  String get activityStubDetail => 'プレースホルダーデータです。実際のアクティビティではありません。';

  @override
  String get homeMemberTaskReview => 'マージ前にMajlisスライスを確認中';

  @override
  String get homeMemberTaskGuide => 'アプリガイドとテストを準備中';

  @override
  String get homeMemberTaskAwaitingReview => '非実行者のレビュー待ち';

  @override
  String knowledgeSizeBytes(String value) {
    return '$value B';
  }

  @override
  String knowledgeSizeKilobytes(String value) {
    return '$value KB';
  }

  @override
  String knowledgeSizeMegabytes(String value) {
    return '$value MB';
  }
  @override
  String homeMemberName(int number) {
    return 'Muse $number';
  }

  @override
  String homeProgressPercent(int percent) {
    return '$percent%';
  }

}
