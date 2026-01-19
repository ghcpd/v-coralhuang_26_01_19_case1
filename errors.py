# -*- coding: utf-8 -*-
"""Errors for fake-useragent."""

from __future__ import absolute_import, unicode_literals


class FakeUserAgentError(Exception):
    """Base exception for fake-useragent.
    
    This error is raised when:
    - HTTP request times out (common when HTTP_TIMEOUT=3)
    - External data source is unavailable
    - Cache server is unreachable
    - Data parsing fails
    """
    pass


# Alias for backward compatibility
UserAgentError = FakeUserAgentError

