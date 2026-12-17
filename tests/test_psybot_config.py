import unittest
from unittest.mock import patch

from psybot.config import Config


class TestConfig(unittest.TestCase):
    def test_valid(self):
        env = {'DISCORD_TOKEN': 'synthetic', 'DISCORD_GUILD_ID': '123',
               'GOOGLE_SPREADSHEET_ID': 'example',
               'GOOGLE_APPLICATION_CREDENTIALS': 'example.json'}
        with patch.dict('os.environ', env, clear=True), patch('psybot.config.load_dotenv'):
            config = Config.load()
        self.assertEqual(config.guild_id, 123)
        self.assertNotIn('synthetic', repr(config))

    def test_missing(self):
        with patch.dict('os.environ', {}, clear=True), patch('psybot.config.load_dotenv'):
            with self.assertRaisesRegex(ValueError, 'Missing configuration'):
                Config.load()

    def test_invalid_guild(self):
        env = {'DISCORD_TOKEN': 'synthetic', 'DISCORD_GUILD_ID': 'invalid',
               'GOOGLE_SPREADSHEET_ID': 'example',
               'GOOGLE_APPLICATION_CREDENTIALS': 'example.json'}
        with patch.dict('os.environ', env, clear=True), patch('psybot.config.load_dotenv'):
            with self.assertRaisesRegex(ValueError, 'positive numeric ID'):
                Config.load()
