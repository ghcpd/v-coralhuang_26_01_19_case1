import json
import os
import tempfile
import unittest
from unittest.mock import patch, mock_open

import fake
import settings
import utils


class TimeoutBehaviorTests(unittest.TestCase):
    def setUp(self):
        # Ensure we start with a clean cache path in a temp directory
        self.temp_db = os.path.join(tempfile.gettempdir(), 'fake_useragent_test.json')
        if os.path.exists(self.temp_db):
            try:
                os.remove(self.temp_db)
            except OSError:
                pass

    def test_settings_timeout_default_is_five(self):
        self.assertEqual(settings.HTTP_TIMEOUT, 5)

    def test_useragent_default_timeout_used(self):
        sample_payload = {'chrome': ['ua-example']}
        with patch('fake.load_cached', return_value=sample_payload) as mock_load_cached:
            ua = fake.UserAgent(path=self.temp_db)
            self.assertEqual(mock_load_cached.call_count, 1)
            kwargs = mock_load_cached.call_args[1]
            self.assertEqual(kwargs['timeout'], 5)
            # Ensure returned data is stored
            self.assertEqual(ua.data_browsers, sample_payload)

    def test_useragent_custom_timeout_propagates(self):
        sample_payload = {'firefox': ['ua-firefox']}
        with patch('fake.load_cached', return_value=sample_payload) as mock_load_cached:
            ua = fake.UserAgent(path=self.temp_db, timeout=10)
            self.assertEqual(mock_load_cached.call_count, 1)
            kwargs = mock_load_cached.call_args[1]
            self.assertEqual(kwargs['timeout'], 10)
            self.assertEqual(ua.data_browsers, sample_payload)

    def test_get_browser_user_agents_passes_timeout_to_urlopen(self):
        def fake_urlopen(request, timeout=None):
            self.assertEqual(timeout, 7)

            class DummyResponse:
                def read(self_inner):
                    return b''

            return DummyResponse()

        with patch('utils.urlopen', side_effect=fake_urlopen) as mock_urlopen:
            utils.get_browser_user_agents('chrome', timeout=7)
            self.assertEqual(mock_urlopen.call_args[1]['timeout'], 7)

    def test_load_cached_forwards_timeout_to_loader(self):
           with patch('os.path.exists', return_value=False), \
               patch('utils.load', return_value={'safari': ['ua-safari']}) as mock_load, \
             patch('builtins.open', mock_open()):
            utils.load_cached(self.temp_db, ['safari'], timeout=9)
            kwargs = mock_load.call_args[1]
            self.assertEqual(kwargs['timeout'], 9)


if __name__ == '__main__':
    unittest.main()
