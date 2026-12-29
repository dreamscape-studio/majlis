"""I-242 structural tests (no Dart SDK in this lane).

Pins the chat-list contract rules and the Flutter wiring, and
mirrors the pure rules (routable id, ordering, badge, Arabic
search normalisation, relative time) in Python so the boundary
behaviour is executable evidence, not only text matching.
Run: python3 -m unittest discover -s tests -v
"""

import re
import unittest
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
CONTRACT = (HOME / "chat_list_contract.dart").read_text(encoding="utf-8")
SCREEN = (HOME / "chat_list_screen.dart").read_text(encoding="utf-8")
EXAMPLE = (HOME / "examples" / "home_wiring_example.dart").read_text(
    encoding="utf-8"
)
DART_TEST = (HOME / "tests" / "chat_list_contract_test.dart").read_text(
    encoding="utf-8"
)


def is_routable(chat_id):
    if not chat_id or len(chat_id) > 128 or chat_id.strip() != chat_id:
        return False
    if chat_id in (".", ".."):
        return False
    for ch in chat_id:
        unit = ord(ch)
        if unit <= 0x20 or unit == 0x7F:
            return False
        if 0x202A <= unit <= 0x202E or 0x2066 <= unit <= 0x2069:
            return False
        if unit in (0x85, 0xA0, 0x1680, 0x2028, 0x2029, 0x202F,
                    0x205F, 0x3000) or 0x2000 <= unit <= 0x200A:
            return False
        if unit in (0xAD, 0x61C, 0x180E, 0xFEFF) or \
                0x200B <= unit <= 0x200F or \
                0x202A <= unit <= 0x202E or \
                0x2060 <= unit <= 0x2064 or \
                0x2066 <= unit <= 0x206F or \
                0xFFF9 <= unit <= 0xFFFB:
            return False
    return not any(c in chat_id for c in "/?#%\\")


def normalize(text):
    out = []
    for ch in text.strip().lower():
        unit = ord(ch)
        if 0x064B <= unit <= 0x0652 or unit == 0x0640:
            continue
        if unit == 0x0629:
            out.append("\u0647")
        elif unit == 0x0649:
            out.append("\u064a")
        elif unit in (0x0622, 0x0623, 0x0625):
            out.append("\u0627")
        elif 0x0660 <= unit <= 0x0669:
            out.append(str(unit - 0x0660))
        elif 0x06F0 <= unit <= 0x06F9:
            out.append(str(unit - 0x06F0))
        else:
            out.append(ch)
    return "".join(out)


def badge(count):
    if count <= 0:
        return None
    return "99+" if count > 99 else str(count)


class ContractText(unittest.TestCase):
    def test_pure_dart_no_flutter(self):
        self.assertNotIn("package:flutter", CONTRACT)
        self.assertIn("import '../navigation/shell_routes.dart';", CONTRACT)

    def test_path_only_through_i241(self):
        self.assertIn("shellPath(ShellDestination.chat", CONTRACT)
        self.assertNotIn("'/chat/", CONTRACT)
        self.assertNotIn('"/chat/', CONTRACT)

    def test_fail_closed_states(self):
        for name in ("invalidId", "duplicateId", "negativeUnread",
                     "sourceError"):
            self.assertIn(name, CONTRACT)
        self.assertIn("sealed class ChatListState", CONTRACT)
        for name in ("ChatListLoading", "ChatListReady",
                     "ChatListEmpty", "ChatListError"):
            self.assertIn(name, CONTRACT)

    def test_ordering_deterministic(self):
        self.assertIn("a.pinned ? -1 : 1", CONTRACT)
        self.assertIn("b.updatedAt.compareTo(a.updatedAt)", CONTRACT)
        self.assertIn("a.id.compareTo(b.id)", CONTRACT)
        self.assertIn("List<ChatListItem>.unmodifiable", CONTRACT)

    def test_arabic_labels_and_plural_forms(self):
        for text in ("محادثة بلا عنوان", "رسالة واحدة غير مقروءة",
                     "رسالتان غير مقروءتين", "رسائل غير مقروءة",
                     "مثبتة", "مكتومة", "الآن"):
            self.assertIn(text, CONTRACT)

    def test_far_future_not_now(self):
        self.assertIn("diff.inMinutes < -5", CONTRACT)


class MirrorRules(unittest.TestCase):
    def test_routable_ids(self):
        for good in ("room-1", "a", "chat_42", "غرفة-١"):
            self.assertTrue(is_routable(good), good)
        for bad in ("", " a", "a ", "a/b", "a?b", "a#b", "a%b",
                    "a\\b", ".", "..", "a\tb", "a\u202eb",
                    "a\u200bb", "x" * 129):
            self.assertFalse(is_routable(bad), repr(bad))

    def test_unicode_whitespace_and_invisible_ids_rejected(self):
        # R1 (Muse 17 review seq 19535): one boundary case per class.
        whitespace = [0x85, 0xA0, 0x1680, 0x2000, 0x2007, 0x200A,
                      0x2028, 0x2029, 0x202F, 0x205F, 0x3000]
        invisible = [0xAD, 0x61C, 0x180E, 0x200B, 0x200C, 0x200D,
                     0x200E, 0x200F, 0x202A, 0x202E, 0x2060, 0x2064,
                     0x2066, 0x2069, 0x206F, 0xFEFF, 0xFFF9, 0xFFFB]
        for unit in whitespace + invisible:
            bad = "a" + chr(unit) + "b"
            self.assertFalse(is_routable(bad), hex(unit))
        # The Dart contract must carry the same range endpoints.
        for endpoint in (0x85, 0xA0, 0x1680, 0x2000, 0x200A, 0x2028,
                         0x2029, 0x202F, 0x205F, 0x3000, 0xAD, 0x61C,
                         0x180E, 0x200B, 0x200F, 0x2060, 0x2064,
                         0x2066, 0x206F, 0xFEFF, 0xFFF9, 0xFFFB):
            self.assertIn("0x%X" % endpoint, CONTRACT, hex(endpoint))
        # Visible joiner-like Arabic text stays routable.
        self.assertTrue(is_routable("غرفة-١"))

    def test_ordering_mirror(self):
        rows = [("b", False, 2), ("a", False, 2), ("z", True, 1)]
        ordered = sorted(rows, key=lambda r: (not r[1], -r[2], r[0]))
        self.assertEqual([r[0] for r in ordered], ["z", "a", "b"])

    def test_badge_mirror(self):
        self.assertIsNone(badge(0))
        self.assertEqual(badge(1), "1")
        self.assertEqual(badge(99), "99")
        self.assertEqual(badge(100), "99+")
        self.assertEqual(badge(2**31 - 1), "99+")

    def test_search_normalisation_mirror(self):
        self.assertEqual(normalize("مدرسة"), normalize("مدرسه"))
        self.assertEqual(normalize("إسلام"), normalize("اسلام"))
        self.assertEqual(normalize("مُحادثة"), normalize("محادثه"))
        self.assertEqual(normalize("غرفة ٣"), "غرفه 3")
        self.assertEqual(normalize("  Room "), "room")


class ScreenWiring(unittest.TestCase):
    def test_no_hex_literals(self):
        self.assertIsNone(re.search(r"0x[0-9A-Fa-f]{6,8}", SCREEN))
        self.assertIsNone(re.search(r"Color\(0x", SCREEN))

    def test_theme_and_tokens_only(self):
        self.assertIn("Theme.of(context)", SCREEN)
        self.assertIn("majlis_theme_tokens.dart", SCREEN)
        self.assertIn("majlisMinTouchTarget", SCREEN)
        self.assertIn("MajlisSpacing", SCREEN)
        self.assertIn("MajlisRadius.pill", SCREEN)

    def test_fail_closed_tap(self):
        self.assertIn("isRoutableChatId(item.id)", SCREEN)
        self.assertIn("تعذر فتح هذه المحادثة", SCREEN)
        self.assertIn("widget.onOpenChat(item.id)", SCREEN)

    def test_states_and_arabic_ui(self):
        for text in ("ابحث في المحادثات", "لا محادثات بعد",
                     "تعذر تحميل المحادثات", "إعادة المحاولة",
                     "لا نتائج مطابقة", "جارٍ تحميل المحادثات"):
            self.assertIn(text, SCREEN)
        for name in ("ChatListLoading()", "ChatListEmpty()",
                     "ChatListError(", "ChatListReady("):
            self.assertIn(name, SCREEN)

    def test_semantics_single_label(self):
        self.assertIn("chatRowSemanticsLabel(item)", SCREEN)
        self.assertIn("ExcludeSemantics", SCREEN)
        self.assertIn("semanticLabel: 'مثبتة'", SCREEN)
        self.assertIn("semanticLabel: 'مكتومة'", SCREEN)

    def test_rtl_directional_padding(self):
        self.assertIn("EdgeInsetsDirectional", SCREEN)
        self.assertNotIn("EdgeInsets.only(left", SCREEN)
        self.assertNotIn("EdgeInsets.only(right", SCREEN)

    def test_badge_uses_on_primary(self):
        self.assertIn("color: scheme.primary", SCREEN)
        self.assertIn("color: scheme.onPrimary", SCREEN)


class ExampleAndDartTests(unittest.TestCase):
    def test_example_fake_source_arabic_root(self):
        self.assertIn("fakeChatSource", EXAMPLE)
        self.assertIn("loadChatList(fakeChatSource)", EXAMPLE)
        self.assertIn("Locale('ar')", EXAMPLE)
        self.assertIn("buildMajlisTheme()", EXAMPLE)
        self.assertIn("chatListPath(", EXAMPLE)

    def test_dart_boundary_tests_present(self):
        for text in ("pinned first", "fail closed", "I-241 contract",
                     "fake source throw", "99+"):
            self.assertIn(text, DART_TEST)
        self.assertIn("NOT_RUN", DART_TEST)


if __name__ == "__main__":
    unittest.main()
