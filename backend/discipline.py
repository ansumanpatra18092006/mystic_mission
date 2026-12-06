"""Two-strike browser violation policy."""
from datetime import timedelta

BROWSER_REASONS = ('tab_hidden', 'window_blur', 'page_exit')
PENALTY_SECONDS = 60


def consequence(count, now, available_at=None):
    if count >= 2:
        return 'disqualified', None
    return 'sailing', max(now, available_at or now) + timedelta(seconds=PENALTY_SECONDS)
