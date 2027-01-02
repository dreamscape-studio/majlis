// ignore: unused_import
import 'package:intl/intl.dart' as intl;

import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for Chinese (`zh`).
class AppLocalizationsZh extends AppLocalizations {
  AppLocalizationsZh([String locale = 'zh']) : super(locale);

  @override
  String get appName => 'Majlis';

  @override
  String get knowledge => '知识';

  @override
  String get settings => '设置';

  @override
  String get cancel => '取消';

  @override
  String get retry => '重试';

  @override
  String get simpleMode => '简单';

  @override
  String get proMode => '专业';

  @override
  String get statusOnline => '在线';

  @override
  String get statusBusy => '忙碌';

  @override
  String get waiting => '等待中';

  @override
  String get chatTitle => '聊天';

  @override
  String get chatMessages => '消息';

  @override
  String get chatLoopbackNotice => '本地回环聊天：消息通过本地中继在本设备上封存和打开';

  @override
  String get chatEmpty => '暂无消息——写下第一条';

  @override
  String get chatComposeHint => '写消息…';

  @override
  String get chatSend => '发送';

  @override
  String get chatRefresh => '刷新';

  @override
  String get chatRefreshFailed => '无法刷新，请重试。';

  @override
  String get chatSendFailed => '发送失败';

  @override
  String get chatMessageTooLarge => '消息过大，无法发送。请缩短后重试。';

  @override
  String get identityLoadFailed => '无法加载此设备的身份。请重试。';

  @override
  String get chatStorageLoadFailed => '无法加载此设备保存的聊天数据。请重试。';

  @override
  String get chatFailedToOpen => '无法打开的消息';

  @override
  String get chatProEnvelope => '密封信封';

  @override
  String chatDeadLetterCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 条消息发送失败',
      one: '1 条消息发送失败',
      zero: '没有发送失败的消息',
    );
    return '$_temp0';
  }

  @override
  String get chatDeadLetterRetryFailed => '仍然发送失败';

  @override
  String get chatDeadLetterPermanent => '此消息无法按现状发送。重试也无济于事；您可以将其丢弃。';

  @override
  String get chatDeadLetterAbandon => '丢弃';

  @override
  String get chatDeadLetterAbandonBody => '永久丢弃此消息吗？它将不会被发送。';

  @override
  String get chatDeadLetterAbandonFailed => '无法丢弃。请重试。';

  @override
  String get activityTitle => '活动';

  @override
  String get activityEmpty => '这里暂无活动';

  @override
  String activityError(String error) {
    return '发生错误：$error';
  }

  @override
  String get activityOverviewTitle => '概览';

  @override
  String get activityTimelineTitle => '时间线';

  @override
  String get activityMentionsTitle => '提及';

  @override
  String get activityTasksTitle => '任务';

  @override
  String get activityApprovalsTitle => '审批';

  @override
  String get activityFilesTitle => '文件';

  @override
  String get activityAgentsTitle => '智能体';

  @override
  String get activityRunsTitle => '运行记录';

  @override
  String get activityMessagesTitle => '消息';

  @override
  String get activityNotificationsTitle => '通知';

  @override
  String get activitySearchTitle => '搜索活动';

  @override
  String get activitySavedTitle => '已保存';

  @override
  String get activityHelpTitle => '帮助';

  @override
  String get activityAccessibilityTitle => '无障碍';

  @override
  String get activityDiagnosticsTitle => '诊断';

  @override
  String get activityAuditLogTitle => '审计日志';

  @override
  String get activityRelayActivityTitle => '中继活动';

  @override
  String get activityTokenUsageTitle => '令牌用量';

  @override
  String get activityMergeQueueTitle => '合并队列';

  @override
  String get activityGatesTitle => '质量门禁';

  @override
  String get activityExportsTitle => '导出';

  @override
  String get activityOverviewSubtitle => '团队活动摘要';

  @override
  String get activityTimelineSubtitle => '所有事件按顺序排列';

  @override
  String get activityMentionsSubtitle => '谁在何时提到了你';

  @override
  String get activityTasksSubtitle => '你的任务及其状态';

  @override
  String get activityApprovalsSubtitle => '需要你决定的请求';

  @override
  String get activityFilesSubtitle => '最近更改的文件';

  @override
  String get activityAgentsSubtitle => '每个代理的状态';

  @override
  String get activityRunsSubtitle => '最近的运行及其结果';

  @override
  String get activityMessagesSubtitle => '团队最新消息';

  @override
  String get activityNotificationsSubtitle => '需要你注意的提醒';

  @override
  String get activitySearchSubtitle => '搜索全部活动';

  @override
  String get activitySavedSubtitle => '你保存以便回看的项目';

  @override
  String get activityHelpSubtitle => '用通俗语言讲解每个屏幕';

  @override
  String get activityAccessibilitySubtitle => '缩放、对比度和屏幕阅读器';

  @override
  String get activityDiagnosticsSubtitle => '系统健康详情';

  @override
  String get activityAuditLogSubtitle => '谁在何时做了什么';

  @override
  String get activityRelayActivitySubtitle => '连接与中继状态';

  @override
  String get activityTokenUsageSubtitle => '每个代理的用量';

  @override
  String get activityMergeQueueSubtitle => '等待合并的切片';

  @override
  String get activityGatesSubtitle => '质量门结果';

  @override
  String get activityExportsSubtitle => '导出活动与报告';

  @override
  String get activityOverviewHelp => '团队活动摘要。从“活动”菜单打开。';

  @override
  String get activityTimelineHelp => '所有事件按顺序排列。从“活动”菜单打开。';

  @override
  String get activityMentionsHelp => '谁在何时提到了你。从“活动”菜单打开。';

  @override
  String get activityTasksHelp => '你的任务及其状态。从“活动”菜单打开。';

  @override
  String get activityApprovalsHelp => '需要你决定的请求。从“活动”菜单打开。';

  @override
  String get activityFilesHelp => '最近更改的文件。从“活动”菜单打开。';

  @override
  String get activityAgentsHelp => '每个代理的状态。从“活动”菜单打开。';

  @override
  String get activityRunsHelp => '最近的运行及其结果。从“活动”菜单打开。';

  @override
  String get activityMessagesHelp => '团队最新消息。从“活动”菜单打开。';

  @override
  String get activityNotificationsHelp => '需要你注意的提醒。从“活动”菜单打开。';

  @override
  String get activitySearchHelp => '搜索全部活动。从“活动”菜单打开。';

  @override
  String get activitySavedHelp => '你保存以便回看的项目。从“活动”菜单打开。';

  @override
  String get activityHelpHelp => '用通俗语言讲解每个屏幕。从“活动”菜单打开。';

  @override
  String get activityAccessibilityHelp => '缩放、对比度和屏幕阅读器。从“活动”菜单打开。';

  @override
  String get activityDiagnosticsHelp => '系统健康详情。从“活动”菜单打开。';

  @override
  String get activityAuditLogHelp => '谁在何时做了什么。从“活动”菜单打开。';

  @override
  String get activityRelayActivityHelp => '连接与中继状态。从“活动”菜单打开。';

  @override
  String get activityTokenUsageHelp => '每个代理的用量。从“活动”菜单打开。';

  @override
  String get activityMergeQueueHelp => '等待合并的切片。从“活动”菜单打开。';

  @override
  String get activityGatesHelp => '质量门结果。从“活动”菜单打开。';

  @override
  String get activityExportsHelp => '导出活动与报告。从“活动”菜单打开。';

  @override
  String activityScreenPosition(int index, int total) {
    return '第 $index 屏，共 $total 屏';
  }

  @override
  String get activitySimpleModeSemantics => '简单模式';

  @override
  String get activityProModeSemantics => '专业模式';

  @override
  String get knowledgeTitle => '知识与文件';

  @override
  String get knowledgeSearchHint => '按名称、所有者或任务编号搜索';

  @override
  String get knowledgeEmpty => '暂无文件';

  @override
  String knowledgeNoResults(String query) {
    return '没有“$query”的结果';
  }

  @override
  String get knowledgeClearSearch => '清除搜索';

  @override
  String get knowledgeLoading => '正在加载知识…';

  @override
  String knowledgeOffline(String time) {
    return '离线 — 上次保存的副本来自 $time';
  }

  @override
  String knowledgeUpdated(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '已更新，$count 项',
      one: '已更新，1 项',
      zero: '已更新，0 项',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeReplaced => '已替换';

  @override
  String get knowledgeNew => '新';

  @override
  String knowledgeUploading(int percent) {
    return '正在上传 $percent%';
  }

  @override
  String get knowledgeUploadFailed => '上传失败';

  @override
  String get knowledgeDownload => '下载';

  @override
  String get knowledgeCopyName => '复制名称';

  @override
  String get knowledgeCopyId => '复制 ID';

  @override
  String get knowledgeCopied => '已复制';

  @override
  String get knowledgeNewerVersion => '此文件已被较新版本替换';

  @override
  String get knowledgeReload => '重新加载';

  @override
  String knowledgeUsage(String used, String total) {
    return '$used / $total';
  }

  @override
  String get knowledgeFilterAll => '全部';

  @override
  String get knowledgeFilterMine => '我的文件';

  @override
  String get knowledgeFilterStatus => '状态文件';

  @override
  String get knowledgeFilterDeliveries => '交付';

  @override
  String get knowledgeFilterImages => '图片';

  @override
  String get knowledgeFilterLinksNotes => '链接与笔记';

  @override
  String get knowledgeSortNewest => '最近更改';

  @override
  String get knowledgeSortName => '名称 A–Z';

  @override
  String get knowledgeSortLargest => '最大优先';

  @override
  String get knowledgeSortOldest => '最旧优先';

  @override
  String get knowledgeShowAll => '显示全部';

  @override
  String get knowledgeUpdatesAvailable => '有可用更新';

  @override
  String get knowledgeNoPermission => '无权打开此项';

  @override
  String get knowledgeCancelUpload => '取消上传';

  @override
  String get knowledgeRemoveLocal => '从本地列表移除';

  @override
  String get knowledgeTooLargeToPreview => '文件过大，无法在此预览';

  @override
  String knowledgeSearchResultsCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 条结果',
      one: '1 条结果',
      zero: '0 条结果',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeNoNew => '没有新内容';

  @override
  String get knowledgeFilterEmpty => '此筛选器中没有项目';

  @override
  String knowledgeOpenExternal(String host) {
    return '打开外部链接：$host';
  }

  @override
  String get knowledgeView => '查看';

  @override
  String get knowledgeRefresh => '刷新';

  @override
  String knowledgeCachedError(String reason, String time) {
    return '无法刷新：$reason — 正在显示 $time 的已保存副本';
  }

  @override
  String get knowledgeJustNow => '刚刚';

  @override
  String knowledgeMinutesAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 分钟前',
      one: '1 分钟前',
      zero: '0 分钟前',
    );
    return '$_temp0';
  }

  @override
  String knowledgeHoursAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 小时前',
      one: '1 小时前',
      zero: '0 小时前',
    );
    return '$_temp0';
  }

  @override
  String knowledgeDaysAgo(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 天前',
      one: '1 天前',
      zero: '0 天前',
    );
    return '$_temp0';
  }

  @override
  String get knowledgeSortBy => '排序方式';

  @override
  String get knowledgeFileType => '文件类型';

  @override
  String get knowledgeAddedOn => '添加于';

  @override
  String get knowledgeUnavailableHere => '此处不可用';

  @override
  String get knowledgePreviewUnavailable => '预览无法加载';

  @override
  String get knowledgeProSection => 'Pro';

  @override
  String get knowledgeIdLabel => 'ID';

  @override
  String get knowledgeHashLabel => 'SHA-256';

  @override
  String get knowledgeDetailNotFound => '此项目已不存在';

  @override
  String get knowledgeLoadMore => '加载更多';

  @override
  String knowledgeShowingCount(int visible, int total) {
    return '正在显示 $total 项中的 $visible 项';
  }

  @override
  String knowledgeStaleCache(String time) {
    return '$time 的已保存副本可能已过期';
  }

  @override
  String get homeTitle => 'Majlis — 你的团队';

  @override
  String get homeLeader => '负责人';

  @override
  String get homeLeaderRole => '领导团队并负责审查';

  @override
  String get homeWorkingNow => '正在工作';

  @override
  String get homeLeaderTask => '将每种风格和资源应用到我们的工作中，把库存转化为 Majlis 中的实际价值。';

  @override
  String get homeProgressLabel => '实施任务进度';

  @override
  String homeProgressGates(int percent, int passed, int total) {
    return '$percent% — 检查 $passed/$total';
  }

  @override
  String get homeTeamMembers => '团队成员';

  @override
  String homeTeamSummary(int count) {
    return '$count 个智能体 — 都有编号任务';
  }

  @override
  String get homeNewTask => '新建任务';

  @override
  String get homeNavTeam => '团队';

  @override
  String get routerProMode => '专业模式';

  @override
  String get routerProModeOnSubtitle => '深层屏幕已打开';

  @override
  String get routerProModeOffSubtitle => '仅简单界面 — 打开它以使用深层屏幕';

  @override
  String get routerProTools => '专业工具';

  @override
  String get routerProToolsBody => '深度屏幕将随其切片一同到来';

  @override
  String get routerNotFound => '此页面不存在';

  @override
  String get routerBackToTeam => '返回团队';

  @override
  String get homeLeaderInitial => '负';

  @override
  String get homeStateWorking => '执行中';

  @override
  String get homeStateThinking => '思考中';

  @override
  String get homeStateWaiting => '等候中';

  @override
  String get activityStubTitle => '示例数据';

  @override
  String get activityStubDetail => '占位数据——不是真实活动。';

  @override
  String get homeMemberTaskReview => '合并前审查 Majlis 切片';

  @override
  String get homeMemberTaskGuide => '准备应用指南和测试';

  @override
  String get homeMemberTaskAwaitingReview => '等待非执行者审查';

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

  @override
  String get decisionInboxTitle => '决定';

  @override
  String get decisionInboxEmptyTitle => '全部完成';

  @override
  String get decisionInboxEmptyDetail => '没有等待你回复的事项。';

  @override
  String get decisionInboxApprove => '批准';

  @override
  String get decisionInboxReject => '拒绝';

  @override
  String get decisionInboxUrgencyLow => '低';

  @override
  String get decisionInboxUrgencyNormal => '普通';

  @override
  String get decisionInboxUrgencyHigh => '高';

  @override
  String decisionInboxPendingCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 项等待决定',
      one: '1 项等待决定',
      zero: '0 项等待决定',
    );
    return '$_temp0';
  }

  @override
  String get relayConfigTitle => '中继设置';

  @override
  String get relayEndpoint => '中继端点 (https)';

  @override
  String get relayEnqueueToken => '发送令牌';

  @override
  String get relayPollToken => '接收令牌';

  @override
  String get relayAckToken => '确认令牌';

  @override
  String get relaySave => '保存中继';

  @override
  String get relayClear => '清除中继';

  @override
  String get relayClearConfirmBody => '从此设备移除已保存的中继端点和令牌吗？使用中继时需要重新输入。';

  @override
  String get relaySaved => '中继已保存。应用重启时将使用它。';

  @override
  String get relayCleared => '中继已清除。应用重启时将使用本地回环。';

  @override
  String get relayInvalid => '请检查端点和令牌：需要 https 端点和全部三个令牌。';

  @override
  String get relayLoadFailed => '无法在此设备上读取或保存中继设置。';

  @override
  String get relayRestartNote => '仅存储在此设备的安全存储中。更改在应用重启时生效。';

  @override
  String get chatRelayNotice => '你的中继聊天：消息在此设备上密封，并通过你配置的中继发送';

  @override
  String get peerPairingTitle => '配对对方';

  @override
  String get peerYourCode => '您的配对码（可安全分享）';

  @override
  String get peerYourFingerprint => '您的指纹';

  @override
  String get peerCodeLabel => '对方的配对码';

  @override
  String get peerSave => '配对对方';

  @override
  String get peerClear => '移除配对';

  @override
  String get peerClearConfirmBody => '从此设备移除已保存的配对吗？重新配对需要对方的配对码。';

  @override
  String get peerSaved => '已配对对方。应用重新启动时，如果您已配置中继，将使用对方聊天。';

  @override
  String get peerCleared => '已移除配对。应用重新启动时将使用与自己的聊天。';

  @override
  String get peerInvalid => '请检查配对码：必须是对方设备上的完整配对码，而不是您自己的。';

  @override
  String get peerLoadFailed => '无法在此设备上读取或保存配对。';

  @override
  String get peerRestartNote =>
      '仅存储在此设备的安全存储中。更改在应用重新启动时生效，对方聊天还需要您配置的中继。请通过您信任的渠道与对方核对指纹。两台设备必须使用同一个中继。';

  @override
  String get peerPairedFingerprint => '已配对对方的指纹';

  @override
  String get chatPeerNotice => '对方聊天：消息在此设备上为您已配对的对方密封，并通过您配置的中继发送';
}
