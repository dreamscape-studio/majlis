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
  String get home => '首页';

  @override
  String get agents => '智能体';

  @override
  String get tasks => '任务';

  @override
  String get knowledge => '知识';

  @override
  String get settings => '设置';

  @override
  String get ambassador => '大使';

  @override
  String get addAgent => '添加智能体';

  @override
  String get search => '搜索';

  @override
  String get save => '保存';

  @override
  String get cancel => '取消';

  @override
  String get delete => '删除';

  @override
  String get edit => '编辑';

  @override
  String get done => '完成';

  @override
  String get back => '返回';

  @override
  String get next => '下一步';

  @override
  String get loading => '正在加载…';

  @override
  String get errorGeneric => '出现了错误';

  @override
  String get emptyState => '这里还没有内容';

  @override
  String get retry => '重试';

  @override
  String get signIn => '登录';

  @override
  String get signOut => '退出登录';

  @override
  String get profile => '个人资料';

  @override
  String get notifications => '通知';

  @override
  String get language => '语言';

  @override
  String get theme => '主题';

  @override
  String get simpleMode => '简单';

  @override
  String get proMode => '专业';

  @override
  String get statusOnline => '在线';

  @override
  String get statusOffline => '离线';

  @override
  String get statusBusy => '忙碌';

  @override
  String get waiting => '等待中';

  @override
  String get connected => '已连接';

  @override
  String get disconnected => '已断开';

  @override
  String get confirm => '确认';

  @override
  String get close => '关闭';

  @override
  String get help => '帮助';

  @override
  String get about => '关于';

  @override
  String version(String version) {
    return '版本 $version';
  }

  @override
  String welcomeUser(String name) {
    return '欢迎，$name';
  }

  @override
  String taskCount(int count) {
    String _temp0 = intl.Intl.pluralLogic(
      count,
      locale: localeName,
      other: '$count 个任务',
      one: '1 个任务',
      zero: '没有任务',
    );
    return '$_temp0';
  }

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
  String get chatSendFailed => '发送失败';

  @override
  String get chatFailedToOpen => '无法打开的消息';

  @override
  String get chatProEnvelope => '密封信封';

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
}
