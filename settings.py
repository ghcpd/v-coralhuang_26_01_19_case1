# -*- coding: utf-8 -*-
"""Settings for fake-useragent - PROBLEM VERSION with HTTP_TIMEOUT = 3."""

from __future__ import absolute_import, unicode_literals

import os
import tempfile

__all__ = [
    'DB',
    'BROWSERS_COUNT',
    'BROWSERS_STATS_PER_BROWSER',
    'REPLACEMENTS',
    'HTTP_TIMEOUT',
    'HTTP_RETRIES',
]

DB = os.path.join(
    tempfile.gettempdir(),
    'fake_useragent_{version}.json'.format(
        version='0.1.4',  # Problem version
    ),
)

BROWSERS_COUNT = 50

BROWSERS_STATS_PER_BROWSER = 5

REPLACEMENTS = {
    ' ': '',
    '_': '',
}

# FIXED: HTTP_TIMEOUT increased from 3 to 5 seconds
# This reduces timeout errors on slower hardware and network connections
# User feedback: "Hardcoding settings.HTTP_TIMEOUT to large value like 10 makes it go away"
# Solution: Increased default to 5, and added ability to customize via UserAgent(timeout=X)
HTTP_TIMEOUT = 5  # FIXED: Increased from 3 to 5 seconds

HTTP_RETRIES = 2

