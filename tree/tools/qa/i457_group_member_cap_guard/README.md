# I-457 Majlis group member-cap guard

Path: `majlis/qa/i457-group-member-cap/`

Validates a receipt `{group_id, member_cap, members[], pending_invites[], proposed_additions[]}` fail-closed: cap must be a positive integer; member/pending/proposed IDs unique and valid; pending must not already be members; members, members+pending, and members+pending+new proposed must not exceed cap; placeholder IDs and IDs containing whitespace are rejected; duplicate JSON keys and non-finite numbers exit 2; secret-named fields at any depth and secret literals (Bearer/sk-/ghp_ and similar) in any string value are rejected and values never printed. Output is JSON codes only. Exit 0 clean, 1 violations, 2 usage/input error.

Run: `python3 i457_group_member_cap_guard.py samples/clean.json`
Tests: `python3 -m unittest test_i457_group_member_cap_guard.py`

NOT TESTED: real Majlis production roster/invite service, concurrent joins racing the cap, expiry of pending invites, CI wiring at merge.
