# -*- coding: utf-8 -*-
"""Settings for fake-useragent."""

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
        version='0.1.4',
    ),
)

BROWSERS_COUNT = 50

BROWSERS_STATS_PER_BROWSER = 5

REPLACEMENTS = {
    ' ': '',
    '_': '',
}

# Default HTTP timeout (seconds)
# Increased to reduce timeouts on slower hardware or unstable networks
HTTP_TIMEOUT = 5

HTTP_RETRIES = 2

