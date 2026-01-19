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

# PROBLEM: HTTP_TIMEOUT is set to 3 seconds
# This causes "Error occurred during formatting data. Trying to use fallback server"
# on slower hardware or network connections
HTTP_TIMEOUT = 3  # WARNING PROBLEM: Too short, causes frequent timeouts!

HTTP_RETRIES = 2

