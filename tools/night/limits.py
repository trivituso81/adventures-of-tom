#!/usr/bin/env python3
"""perfnightfix1: the time rules of the night run, in one place (used by run_tests.py, manifest_check.py and night_test.py).
A group job has a 240 minute cap (timeout-minutes in .github/workflows/night-tests.yml). Evidence: group g1 was cancelled at the cap in 13 of 13 nights because b3_test
(declared 70 minutes) had a row limit of 2 x 70 = 140 minutes per try and one retry, so one row could take 280 minutes.
Rules: a row's limit is LIMIT_FACTOR (1.5) x its declared minutes, never under MIN_LIMIT_MIN (3); only a row declared under RETRY_UNDER_MIN (10) minutes is run
once more when it fails, and never after it timed out (a hang repeats); a group stops starting rows when its budget (BUDGET_MIN, 180: the 240 minute cap less a
20 percent margin of 48 minutes, which also covers installing the browser) is spent, and no row may run past the budget."""
LIMIT_FACTOR = 1.5
MIN_LIMIT_MIN = 3
RETRY_UNDER_MIN = 10
CAP_MIN = 240
MARGIN = 0.20
BUDGET_MIN = 180
def limit_seconds(row):
    return max(MIN_LIMIT_MIN, LIMIT_FACTOR * row['minutes']) * 60
def may_retry(row, timed_out):
    return row['minutes'] < RETRY_UNDER_MIN and not timed_out
