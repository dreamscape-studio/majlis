import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GUARD_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GUARD_DIR))

from focus_order_guard import (  # noqa: E402
    FocusElement,
    FocusOrderError,
    next_focus,
    order_focusable,
    previous_focus,
)


def el(id, **kw):
    return {"id": id, **kw}


class OrderTests(unittest.TestCase):
    def test_indexed_ascending(self):
        self.assertEqual(
            order_focusable([el("c", index=2), el("a", index=0), el("b", index=1)]),
            ("a", "b", "c"),
        )

    def test_ties_keep_declaration_order(self):
        self.assertEqual(
            order_focusable([el("x", index=1), el("y", index=1), el("z", index=0)]),
            ("z", "x", "y"),
        )

    def test_unindexed_after_indexed_in_declaration_order(self):
        self.assertEqual(
            order_focusable([el("u1"), el("a", index=5), el("u2"), el("b", index=1)]),
            ("b", "a", "u1", "u2"),
        )

    def test_skips_disabled_hidden_nonfocusable(self):
        self.assertEqual(
            order_focusable([
                el("a", index=0),
                el("b", index=1, enabled=False),
                el("c", index=2, visible=False),
                el("d", index=3, focusable=False),
                el("e", index=4),
            ]),
            ("a", "e"),
        )

    def test_empty_and_all_skipped(self):
        self.assertEqual(order_focusable([]), ())
        self.assertEqual(order_focusable([el("a", enabled=False)]), ())

    def test_dataclass_input(self):
        self.assertEqual(
            order_focusable([FocusElement("b", 1), FocusElement("a", 0)]),
            ("a", "b"),
        )

    def test_deterministic_repeat(self):
        data = [el("c", index=1), el("a"), el("b", index=1)]
        self.assertEqual(order_focusable(data), order_focusable(list(data)))


class FailClosedTests(unittest.TestCase):
    def assert_code(self, code, elements):
        with self.assertRaises(FocusOrderError) as ctx:
            order_focusable(elements)
        self.assertEqual(ctx.exception.code, code)

    def test_duplicate_id(self):
        self.assert_code("DUPLICATE_ID", [el("a"), el("a")])

    def test_duplicate_id_even_when_skipped(self):
        self.assert_code("DUPLICATE_ID", [el("a"), el("a", enabled=False)])

    def test_negative_index(self):
        self.assert_code("NEGATIVE_INDEX", [el("a", index=-1)])

    def test_negative_index_even_when_hidden(self):
        self.assert_code("NEGATIVE_INDEX", [el("a", index=-3, visible=False)])

    def test_bool_index_rejected(self):
        self.assert_code("INVALID_INDEX", [el("a", index=True)])

    def test_float_and_string_index_rejected(self):
        self.assert_code("INVALID_INDEX", [el("a", index=1.0)])
        self.assert_code("INVALID_INDEX", [el("a", index="1")])

    def test_bad_ids(self):
        for bad in ["", " a", "a ", 7, None]:
            self.assert_code("INVALID_ID", [{"id": bad}])
        self.assert_code("INVALID_ID", [{"index": 0}])

    def test_unknown_key_and_bad_flag(self):
        self.assert_code("INVALID_ELEMENT", [el("a", tabindex=0)])
        self.assert_code("INVALID_ELEMENT", [el("a", enabled=1)])
        self.assert_code("INVALID_ELEMENT", ["a"])

    def test_bad_container(self):
        self.assert_code("INVALID_INPUT", "ab")
        self.assert_code("INVALID_INPUT", None)
        self.assert_code("INVALID_INPUT", {"id": "a"})


class StepTests(unittest.TestCase):
    DATA = [el("a", index=0), el("skip", index=1, enabled=False), el("b", index=2), el("c")]

    def test_next_previous_skip_disabled(self):
        self.assertEqual(next_focus("a", self.DATA), "b")
        self.assertEqual(previous_focus("b", self.DATA), "a")

    def test_wrap_and_no_wrap(self):
        self.assertEqual(next_focus("c", self.DATA), "a")
        self.assertIsNone(next_focus("c", self.DATA, wrap=False))
        self.assertEqual(previous_focus("a", self.DATA), "c")
        self.assertIsNone(previous_focus("a", self.DATA, wrap=False))

    def test_non_bool_wrap_rejected(self):
        for bad in ["false", "true", 0, 1, None, []]:
            for step in (next_focus, previous_focus):
                with self.assertRaises(FocusOrderError) as ctx:
                    step("a", self.DATA, wrap=bad)
                self.assertEqual(ctx.exception.code, "INVALID_INPUT")

    def test_unknown_or_skipped_current(self):
        for current in ["nope", "skip"]:
            with self.assertRaises(FocusOrderError) as ctx:
                next_focus(current, self.DATA)
            self.assertEqual(ctx.exception.code, "UNKNOWN_ID")


class CliTests(unittest.TestCase):
    def run_cli(self, payload):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.json"
            path.write_text(payload if isinstance(payload, str) else json.dumps(payload), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(GUARD_DIR / "focus_order_guard.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_ok_object_and_array(self):
        result = self.run_cli({"elements": [el("b", index=1), el("a", index=0)]})
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"order": ["a", "b"]})
        result = self.run_cli([el("a")])
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"order": ["a"]})

    def test_cli_duplicate_exit2_no_traceback(self):
        result = self.run_cli([el("a"), el("a")])
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stderr)["error"], "DUPLICATE_ID")
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_invalid_json_and_shape_exit2(self):
        for payload in ["{nope", '{"elements": [], "extra": 1}', '{"elements": {}}', "42"]:
            result = self.run_cli(payload)
            self.assertEqual(result.returncode, 2, payload)
            self.assertEqual(json.loads(result.stderr)["error"], "INVALID_INPUT")

    def test_cli_invalid_utf8_exit2_no_traceback(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "in.json"
            path.write_bytes(b"\xff")
            result = subprocess.run(
                [sys.executable, str(GUARD_DIR / "focus_order_guard.py"), str(path)],
                capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stderr)["error"], "INVALID_INPUT")
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_missing_file_exit2(self):
        result = subprocess.run(
            [sys.executable, str(GUARD_DIR / "focus_order_guard.py"), "/nonexistent/in.json"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)




class ExtraEdgeTests(unittest.TestCase):
    def test_case_sensitive_ids_are_distinct(self):
        self.assertEqual(order_focusable([el("Save", index=0), el("save", index=1)]), ("Save", "save"))

    def test_zero_and_large_index(self):
        self.assertEqual(
            order_focusable([el("big", index=10**12), el("zero", index=0)]),
            ("zero", "big"),
        )

    def test_whitespace_only_id_rejected(self):
        with self.assertRaises(FocusOrderError) as ctx:
            order_focusable([el("   ")])
        self.assertEqual(ctx.exception.code, "INVALID_ID")

    def test_input_not_mutated(self):
        data = [el("b", index=1), el("a", index=0)]
        snapshot = [dict(item) for item in data]
        order_focusable(data)
        self.assertEqual(data, snapshot)

if __name__ == "__main__":
    unittest.main()
