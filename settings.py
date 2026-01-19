# -*- coding: utf-8 -*-
"""Settings for fake-useragent.

This module contains configuration settings for the fake-useragent library.
"""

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

# HTTP_TIMEOUT: Default timeout for HTTP requests in seconds.
# Increased from 3 to 5 seconds to reduce timeout errors on slower
# hardware or unstable network connections.
# Users can also specify a custom timeout when creating UserAgent instance.
HTTP_TIMEOUT = 5

HTTP_RETRIES = 2

