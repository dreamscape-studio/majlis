import 'package:flutter/material.dart';

/// Fallback tokens mirroring the I-04 navy/gold design system.
/// At integration these are replaced by app/lib/design tokens;
/// no colour is invented inside this slice (spec section 6).
class KnowledgeTokens {
  static const navy = Color(0xFF12263A);
  static const gold = Color(0xFFC9A227);
  static const surface = Color(0xFFF7F3EA);
  static const ink = Color(0xFF1A1A1A);
  static const minTouchTarget = 48.0; // dp, spec section 6
  static const actionGap = 8.0;
}
