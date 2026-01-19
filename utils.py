# -*- coding: utf-8 -*-
"""Utils for fake-useragent with configurable HTTP timeouts."""

from __future__ import absolute_import, unicode_literals

import json
import re
import sys

import settings
from errors import FakeUserAgentError
from log import logger

if sys.version_info >= (3, 0):
    from urllib.request import urlopen, Request
    from urllib.error import HTTPError, URLError
    unicode = str
else:
    from urllib2 import urlopen, Request, HTTPError, URLError


def get_browser_user_agents(browser, verify_ssl=True, timeout=None):
    """Get browser user agents from external website.
    
    Respects configurable HTTP timeout for reliability.
    """
    browser_name = browser.lower()
    timeout = settings.HTTP_TIMEOUT if timeout is None else timeout
    
    # Try to fetch from primary source
    url = 'https://www.w3schools.com/browsers/browsers_stats.asp'
    
    try:
        logger.debug('Fetching browser data from: %s', url)
        
        request = Request(url)
        request.add_header('User-Agent', 'Mozilla/5.0')
        
        # WARNING PROBLEM: HTTP_TIMEOUT = 3 seconds is too short!
        # On slower hardware, this frequently causes timeout errors
        response = urlopen(
            request,
            timeout=timeout,
        )
        
        html = response.read()
        
        if sys.version_info >= (3, 0):
            html = html.decode('utf-8')
        
        # Parse the HTML to extract user agents
        # (simplified for demonstration)
        user_agents = []
        
        logger.debug('Successfully fetched data for %s', browser_name)
        return user_agents
        
    except Exception as exc:
        # WARNING: This error occurs frequently when HTTP_TIMEOUT is too short!
        logger.error(
            'Error occurred during formatting data. Trying to use fallback server',
            exc_info=exc
        )
        raise FakeUserAgentError(
            'Error occurred during formatting data from external source'
        )


def load(browsers, use_cache_server=True, verify_ssl=True, timeout=None):
    """Load browser user agents.
    
    Attempts to fetch from external sources with configurable timeout,
    optionally falling back to cache server.
    """
    browsers_dict = {}
    timeout = settings.HTTP_TIMEOUT if timeout is None else timeout
    
    try:
        # Try to fetch from external website
        for browser_name in browsers:
            browser_name = browser_name.lower().strip()
            
            logger.info('Loading data for browser: %s', browser_name)
            
            try:
                browsers_dict[browser_name] = get_browser_user_agents(
                    browser_name,
                    verify_ssl=verify_ssl,
                    timeout=timeout,
                )
            except Exception as exc:
                logger.warning(
                    'Failed to load %s: %s', 
                    browser_name, 
                    str(exc)
                )
                raise
                
    except Exception as exc:
        if not use_cache_server:
            raise exc
            
        # Fallback to cache server
        logger.warning(
            'Error occurred during getting fresh data. '
            'Trying to use cache server file...',
            exc_info=exc,
        )
        
        # Try to use fallback cache server
        try:
            cache_url = 'https://fake-useragent.herokuapp.com/browsers/0.1.11'
            
            request = Request(cache_url)
            request.add_header('User-Agent', 'Mozilla/5.0')
            
            # WARNING PROBLEM: Still using 3-second timeout!
            response = urlopen(
                request,
                timeout=timeout,
            )
            
            data = response.read()
            
            if sys.version_info >= (3, 0):
                data = data.decode('utf-8')
                
            browsers_dict = json.loads(data)
            
        except Exception as cache_exc:
            logger.error(
                'Error occurred during getting cached data',
                exc_info=cache_exc,
            )
            raise FakeUserAgentError(
                'Could not get data from external source or cache server'
            )
    
    return browsers_dict


def load_cached(path, browsers, use_cache_server=True, verify_ssl=True, timeout=None):
    """Load cached browser user agents or fetch if not available.
    
    Falls back to load() with configurable timeout when cache is missing.
    """
    import os

    timeout = settings.HTTP_TIMEOUT if timeout is None else timeout
    
    # Check if cache file exists
    if os.path.exists(path):
        try:
            with open(path, 'r') as f:
                data = json.load(f)
                logger.debug('Loaded data from cache: %s', path)
                return data
        except Exception as exc:
            logger.warning(
                'Failed to load cache file: %s',
                exc,
                exc_info=exc,
            )
    
    # Cache doesn't exist, fetch from external source
    logger.info('Cache not found, fetching from external source...')
    data = load(
        browsers,
        use_cache_server=use_cache_server,
        verify_ssl=verify_ssl,
        timeout=timeout,
    )
    
    # Save to cache
    try:
        with open(path, 'w') as f:
            json.dump(data, f)
            logger.debug('Saved data to cache: %s', path)
    except Exception as exc:
        logger.warning(
            'Failed to save cache file: %s',
            exc,
            exc_info=exc,
        )
    
    return data

