# I-515 Usage-limit report guard

`python3 usage_limit_report_guard.py <file>` checks visible Arabic/English
text for one used % and one remaining % (Western or Arabic-Indic digits).
They must each be within 0–100 and sum to 100 (tolerance 0.01).
Output is JSON with `used`, `remaining`, `level`
(`normal` / `warn_90` at used ≥90 / `block_new_tasks` at used ≥95),
`warn_90`, `block_new_tasks`, and `errors`.
Exit 0 = consistent (level may still warn/block), 1 = inconsistent or
incomplete, 2 = usage/IO error. Fenced code, blockquotes, inline code
and HTML comments are ignored. Conflicting repeated values fail.

Example: المستخدم 73%، المتبقي 27% — consistent, level normal.
Tests: `python3 -m unittest test_usage_limit_report_guard -v`
R1: unpunctuated pairs such as "used 90% remaining 10%" are accepted.
