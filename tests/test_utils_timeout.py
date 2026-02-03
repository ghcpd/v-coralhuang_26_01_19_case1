import json
import os
import tempfile
import unittest
from unittest import mock

import settings
import utils
from errors import FakeUserAgentError


class DummyResponse:
    def __init__(self, data=b''):
        self._data = data

    def read(self):
        return self._data


class UtilsTimeoutPropagationTest(unittest.TestCase):
    @mock.patch('utils.urlopen')
    def test_get_browser_user_agents_uses_default_timeout(self, mock_urlopen):
        mock_urlopen.return_value = DummyResponse(b'')

        utils.get_browser_user_agents('chrome')

        self.assertTrue(mock_urlopen.called)
        _, kwargs = mock_urlopen.call_args
        self.assertEqual(kwargs.get('timeout'), settings.HTTP_TIMEOUT)

    @mock.patch('utils.urlopen')
    def test_get_browser_user_agents_accepts_custom_timeout(self, mock_urlopen):
        mock_urlopen.return_value = DummyResponse(b'')

        utils.get_browser_user_agents('chrome', timeout=10)

        self.assertTrue(mock_urlopen.called)
        _, kwargs = mock_urlopen.call_args
        self.assertEqual(kwargs.get('timeout'), 10)

    @mock.patch('utils.get_browser_user_agents')
    def test_load_passes_timeout_to_get_browser_user_agents(self, mock_gua):
        mock_gua.return_value = []

        utils.load(['chrome'], timeout=9)

        _, kwargs = mock_gua.call_args
        self.assertEqual(kwargs.get('timeout'), 9)

    @mock.patch('utils.urlopen')
    @mock.patch('utils.get_browser_user_agents')
    def test_load_fallback_cache_server_uses_timeout(self, mock_gua, mock_urlopen):
        mock_gua.side_effect = FakeUserAgentError('fail')
        mock_urlopen.return_value = DummyResponse(json.dumps({'chrome': []}).encode('utf-8'))

        utils.load(['chrome'], timeout=11)

        self.assertTrue(mock_urlopen.called)
        _, kwargs = mock_urlopen.call_args
        self.assertEqual(kwargs.get('timeout'), 11)

    @mock.patch('utils.load')
    def test_load_cached_missing_cache_passes_timeout(self, mock_load):
        mock_load.return_value = {'chrome': []}
        tmpdir = tempfile.mkdtemp()
        cache_path = os.path.join(tmpdir, 'cache.json')

        utils.load_cached(cache_path, ['chrome'], timeout=7)

        _, kwargs = mock_load.call_args
        self.assertEqual(kwargs.get('timeout'), 7)

    def test_load_cached_existing_cache_bypasses_network(self):
        tmpdir = tempfile.mkdtemp()
        cache_path = os.path.join(tmpdir, 'cache.json')
        payload = {'chrome': ['UA-1']}
        with open(cache_path, 'w') as fp:
            json.dump(payload, fp)

        with mock.patch('utils.load') as mock_load:
            data = utils.load_cached(cache_path, ['chrome'], timeout=99)
            self.assertEqual(data, payload)
            mock_load.assert_not_called()


if __name__ == '__main__':
    unittest.main()
