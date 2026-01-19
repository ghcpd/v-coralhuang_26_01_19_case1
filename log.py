# -*- coding: utf-8 -*-
"""Logging configuration for fake-useragent."""

from __future__ import absolute_import, unicode_literals

import logging


logger = logging.getLogger('fake_useragent')

# Set default level to WARNING to avoid spam
logger.setLevel(logging.WARNING)

# Create console handler
handler = logging.StreamHandler()
handler.setLevel(logging.DEBUG)

# Create formatter
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
handler.setFormatter(formatter)

# Add handler to logger
if not logger.handlers:
    logger.addHandler(handler)

