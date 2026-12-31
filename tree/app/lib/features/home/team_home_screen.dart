// Majlis team home: the Simple surface, premium liquid-glass pass
// (2026-12-30 v2). Leader hero with live state + progress, member
// rows with agent-state chips (state = claim, not decoration), one
// surfaced gold primary action, floating glass nav. Navy-gold
// identity unchanged; glass is the material layer over it.
import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';

import '../../l10n/generated/app_localizations.dart';
import '../design/liquid_glass.dart';
import '../routing/majlis_router.dart';

class TeamHome extends StatelessWidget {
  const TeamHome({super.key});

  @override
  Widget build(BuildContext context) {
    // Home chrome strings from the 14-locale ARB catalogs (Q05 A=16
    // occurrences: 11 new home* keys + settings/chatTitle/knowledge
    // reuse); state chips + leader initial +4 keys 196 -> 200 (2026-12-31);
    // member task text below stays mock data, not ARB. Remaining
    // literals extracted 2026-12-31: member name pattern +
    // progress percent semantics -> homeMemberName/homeProgressPercent
    // (208 -> 210 keys); avatar labels are the numeric member id.
    // Unused-key audit 2026-12-31: presence dots announce
    // statusOnline/statusBusy/waiting (color-only before).
    final l10n = AppLocalizations.of(context);
    // Large text (a11y matrix scale 2.0 on 320px): state chips stack
    // under the name instead of squeezing/overflowing the row —
    // measured RenderFlex overflow 89px in run 52967422604.
    final largeText = MediaQuery.textScalerOf(context).scale(1) > 1.5;
    return Scaffold(
      body: GlassBackground(
        child: SafeArea(
          child: Stack(
            children: [
              ListView(
                padding: const EdgeInsets.fromLTRB(20, 10, 20, 118),
                children: [
                  Row(
                    children: [
                      Expanded(
                        // O3-03: no AppBar here, so the title carries
                        // header semantics itself (TalkBack heading nav).
                        child: Semantics(
                          header: true,
                          child: Text(
                            l10n.homeTitle,
                            style: const TextStyle(
                                fontSize: 26, fontWeight: FontWeight.w700),
                          ),
                        ),
                      ),
                      GlassSurface(
                        radius: 15,
                        padding: const EdgeInsets.all(10),
                        child: IconButton(
                          icon: const Icon(Icons.tune, size: 21),
                          tooltip: l10n.settings,
                          onPressed: () =>
                              context.go(MajlisRoutes.settings),
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 14),
                  // Leader hero: who, live state, current task, progress.
                  GlassSurface(
                    radius: MajlisGlassPremium.radiusHero,
                    padding: const EdgeInsets.all(18),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        if (largeText) ...[
                          Row(
                            children: [
                              GlassAvatar(
                                  label: l10n.homeLeaderInitial,
                                  size: 54,
                                  presenceLabel: l10n.statusOnline),
                              const SizedBox(width: 13),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment:
                                      CrossAxisAlignment.start,
                                  children: [
                                    Text(l10n.homeLeader,
                                        style: const TextStyle(
                                            fontSize: 20,
                                            fontWeight: FontWeight.w700)),
                                    Text(l10n.homeLeaderRole,
                                        style: const TextStyle(
                                            fontSize: 13.5,
                                            color:
                                                MajlisGlassPremium.textMuted)),
                                  ],
                                ),
                              ),
                            ],
                          ),
                          const SizedBox(height: 10),
                          AgentStateChip(
                              state: AgentState.done,
                              label: l10n.homeWorkingNow),
                        ] else
                          Row(
                            children: [
                              GlassAvatar(
                                  label: l10n.homeLeaderInitial,
                                  size: 54,
                                  presenceLabel: l10n.statusOnline),
                              const SizedBox(width: 13),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment:
                                      CrossAxisAlignment.start,
                                  children: [
                                    Text(l10n.homeLeader,
                                        style: const TextStyle(
                                            fontSize: 20,
                                            fontWeight: FontWeight.w700)),
                                    Text(l10n.homeLeaderRole,
                                        style: const TextStyle(
                                            fontSize: 13.5,
                                            color:
                                                MajlisGlassPremium.textMuted)),
                                  ],
                                ),
                              ),
                              AgentStateChip(
                                  state: AgentState.done,
                                  label: l10n.homeWorkingNow),
                            ],
                          ),
                        const SizedBox(height: 13),
                        Text(
                          l10n.homeLeaderTask,
                          style:
                              const TextStyle(fontSize: 15, height: 1.6),
                        ),
                        const SizedBox(height: 12),
                        ClipRRect(
                          borderRadius: BorderRadius.circular(99),
                          child: LinearProgressIndicator(
                            // O3 slice2 R2: spoken name + value
                            // (was an unlabeled progress node).
                            // semanticsValue must be a plain number
                            // (progress-bar min 0 / max 100): localized
                            // forms like fa '72٪' or tr '%72' throw in
                            // SemanticsNode. The localized percent rides
                            // in the label instead.
                            semanticsLabel:
                                '${l10n.homeProgressLabel} ${l10n.homeProgressPercent(72)}',
                            semanticsValue: '72',
                            value: 0.72,
                            minHeight: 8,
                            backgroundColor: const Color(0x24FFFFFF),
                            valueColor: const AlwaysStoppedAnimation(
                                MajlisGlass.gold),
                          ),
                        ),
                        const SizedBox(height: 8),
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Flexible(
                                child: Text(l10n.homeProgressLabel,
                                style: const TextStyle(
                                    fontSize: 13,
                                    color: MajlisGlassPremium.textMuted))),
                            Flexible(
                                child: Text(l10n.homeProgressGates(72, 15, 15),
                                style: const TextStyle(
                                    fontSize: 13,
                                    fontWeight: FontWeight.w600,
                                    color: Color(0xFFFFE9A8)))),
                          ],
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 18),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    crossAxisAlignment: CrossAxisAlignment.baseline,
                    textBaseline: TextBaseline.alphabetic,
                    children: [
                      Flexible(
                          // O3-03: section title is a heading too.
                          child: Semantics(
                            header: true,
                            child: Text(l10n.homeTeamMembers,
                                style: const TextStyle(
                                    fontSize: 17.5,
                                    fontWeight: FontWeight.w700)),
                          )),
                      Flexible(
                          child: Text(l10n.homeTeamSummary(19),
                          style: const TextStyle(
                              fontSize: 13,
                              color: MajlisGlassPremium.textMuted))),
                    ],
                  ),
                  const SizedBox(height: 10),
                  _Member(
                    number: 7,
                    task: l10n.homeMemberTaskReview,
                    state: AgentState.working,
                    stateLabel: l10n.homeStateWorking,
                    colors: const [Color(0xFFBDEBFF), MajlisGlass.sky],
                    presence: MajlisGlassPremium.presenceBusy,
                    presenceLabel: l10n.statusBusy,
                  ),
                  _Member(
                    number: 16,
                    task: l10n.homeMemberTaskGuide,
                    state: AgentState.thinking,
                    stateLabel: l10n.homeStateThinking,
                    colors: const [Color(0xFFA7F0E6), MajlisGlass.teal],
                    presence: MajlisGlassPremium.presenceOn,
                    presenceLabel: l10n.statusOnline,
                  ),
                  _Member(
                    number: 20,
                    task: l10n.homeMemberTaskAwaitingReview,
                    state: AgentState.waiting,
                    stateLabel: l10n.homeStateWaiting,
                    colors: const [Color(0xFFFFD3DC), Color(0xFFF28BA8)],
                    presence: MajlisGlassPremium.presenceWait,
                    presenceLabel: l10n.waiting,
                  ),
                  const SizedBox(height: 4),
                  GoldAction(
                    label: l10n.homeNewTask,
                    icon: Icons.add,
                    onPressed: () => context.go(MajlisRoutes.chat),
                  ),
                ],
              ),
              // Floating glass nav: one active gold pill, rest quiet.
              PositionedDirectional(
                start: 20,
                end: 20,
                bottom: 18,
                child: GlassSurface(
                  radius: 30,
                  padding:
                      const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.spaceAround,
                    children: [
                      Expanded(child: _NavItem(
                          icon: Icons.groups_outlined,
                          label: l10n.homeNavTeam,
                          active: true)),
                      Expanded(child: _NavItem(
                        icon: Icons.chat_bubble_outline,
                        label: l10n.chatTitle,
                        onTap: () => context.go(MajlisRoutes.chat),
                      )),
                      Expanded(child: _NavItem(
                        icon: Icons.menu_book_outlined,
                        label: l10n.knowledge,
                        onTap: () => context.go(MajlisRoutes.knowledge),
                      )),
                      Expanded(child: _NavItem(
                        icon: Icons.tune,
                        label: l10n.settings,
                        onTap: () => context.go(MajlisRoutes.settings),
                      )),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _Member extends StatelessWidget {
  const _Member({
    required this.number,
    required this.task,
    required this.state,
    required this.stateLabel,
    required this.colors,
    required this.presence,
    required this.presenceLabel,
  });

  final int number;
  final String task;
  final AgentState state;
  final String stateLabel;
  final List<Color> colors;
  final Color presence;
  final String presenceLabel;

  @override
  Widget build(BuildContext context) {
    // Same large-text rule as the leader hero: chip stacks under the
    // name/task instead of squeezing them into a sliver.
    final largeText = MediaQuery.textScalerOf(context).scale(1) > 1.5;
    final nameTask = Expanded(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(AppLocalizations.of(context).homeMemberName(number),
              style:
                  const TextStyle(fontSize: 16, fontWeight: FontWeight.w600)),
          Text(task,
              maxLines: 1,
              overflow: TextOverflow.ellipsis,
              style: const TextStyle(
                  fontSize: 13.5, color: MajlisGlassPremium.textMuted)),
        ],
      ),
    );
    final avatar = GlassAvatar(
        label: '$number',
        size: 46,
        colors: colors,
        presence: presence,
        presenceLabel: presenceLabel);
    return GlassSurface(
      radius: MajlisGlassPremium.radiusCard,
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.symmetric(horizontal: 15, vertical: 11),
      child: largeText
          ? Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(children: [
                  avatar,
                  const SizedBox(width: 12),
                  nameTask,
                ]),
                const SizedBox(height: 8),
                AgentStateChip(state: state, label: stateLabel),
              ],
            )
          : Row(
              children: [
                avatar,
                const SizedBox(width: 12),
                nameTask,
                AgentStateChip(state: state, label: stateLabel),
              ],
            ),
    );
  }
}

class _NavItem extends StatelessWidget {
  const _NavItem({
    required this.icon,
    required this.label,
    this.active = false,
    this.onTap,
  });

  final IconData icon;
  final String label;
  final bool active;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final content = Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        Icon(icon,
            size: 22,
            color: active
                ? MajlisGlassPremium.ink
                : MajlisGlassPremium.textMuted),
        const SizedBox(height: 3),
        FittedBox(
          fit: BoxFit.scaleDown,
          child: Text(label,
              maxLines: 1,
              style: TextStyle(
                  fontSize: 12.5,
                fontWeight: active ? FontWeight.w700 : FontWeight.w400,
                  color: active
                      ? MajlisGlassPremium.ink
                      : MajlisGlassPremium.textMuted)),
        ),
      ],
    );
    // O3-02: nav item announces as a button; the active tab carries
    // selected state (was focusable+tap only, active tab plain text).
    return Semantics(
      button: onTap != null,
      selected: active,
      label: label,
      onTap: onTap,
      excludeSemantics: true,
      child: InkWell(
      borderRadius: BorderRadius.circular(20),
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 7),
        decoration: active
            ? BoxDecoration(
                borderRadius: BorderRadius.circular(20),
                gradient: const LinearGradient(colors: [
                  MajlisGlassPremium.goldLight,
                  MajlisGlass.gold,
                ]),
              )
            : null,
        child: content,
      ),
      ),
    );
  }
}
