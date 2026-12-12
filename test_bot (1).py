import unittest
from unittest.mock import Mock

import bot


class BotTests(unittest.TestCase):
    def setUp(self):
        self.old_database = bot.database
        self.old_moderator = bot.moderator

        bot.database = Mock()
        bot.moderator = Mock()
        bot.moderator.analyze.return_value = {
            "flagged": False,
            "severity": "low",
            "confidence": 0.1,
            "reasons": [],
            "suggested_action": "allow",
            "automatic_mute_or_ban": False,
        }

    def tearDown(self):
        bot.database = self.old_database
        bot.moderator = self.old_moderator

    def test_home(self):
        result = bot.home()
        self.assertEqual(result["name"], "FADIVS MOD AI")
        self.assertEqual(result["status"], "running")

    def test_health(self):
        self.assertEqual(bot.health(), {"status": "ok"})

    def test_analyze_saves_message(self):
        request = bot.AnalyzeRequest(
            user="viewer123",
            message="Hello everyone",
            room="fadivs-live",
        )

        result = bot.analyze(request)

        self.assertFalse(result["flagged"])
        self.assertFalse(result["violation"])
        bot.moderator.analyze.assert_called_once_with(
            user="viewer123",
            message="Hello everyone",
            room="fadivs-live",
        )
        bot.database.save_message.assert_called_once()

    def test_analyze_rejects_empty_message(self):
        request = bot.AnalyzeRequest(user="viewer123", message="   ")

        with self.assertRaises(bot.HTTPException) as error:
            bot.analyze(request)

        self.assertEqual(error.exception.status_code, 422)
        bot.database.save_message.assert_not_called()

    def test_stats_endpoint(self):
        bot.database.stats.return_value = {"total": 3, "flagged": 1}
        self.assertEqual(bot.get_stats(), {"total": 3, "flagged": 1})

    def test_review_and_recent_endpoints(self):
        bot.database.flagged.return_value = [{"user": "viewer123"}]
        bot.database.recent.return_value = [{"message": "hello"}]

        self.assertEqual(bot.get_review(10), [{"user": "viewer123"}])
        self.assertEqual(bot.get_recent(5), [{"message": "hello"}])

    def test_clear_history(self):
        result = bot.clear_history()

        self.assertEqual(result, {"status": "cleared"})
        bot.database.clear.assert_called_once()
        bot.moderator.clear_history.assert_called_once()


if __name__ == "__main__":
    unittest.main()
