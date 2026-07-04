import unittest
import time
from main1 import SlidingWindowRateLimiter
from main2 import ThrottlingRateLimiter

class TestSlidingWindowRateLimiter(unittest.TestCase):
    def setUp(self):
        self.limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)
        self.user_id = "test_user"

    def test_first_message_allowed(self):
        self.assertTrue(self.limiter.can_send_message(self.user_id))
        self.assertTrue(self.limiter.record_message(self.user_id))

    def test_second_message_blocked_within_window(self):
        self.limiter.record_message(self.user_id)
        self.assertFalse(self.limiter.can_send_message(self.user_id))
        self.assertFalse(self.limiter.record_message(self.user_id))

    def test_wait_time_calculation(self):
        self.limiter.record_message(self.user_id)
        wait_time = self.limiter.time_until_next_allowed(self.user_id)
        self.assertGreater(wait_time, 0)
        self.assertLessEqual(wait_time, 10.0)

    def test_cleanup_window(self):
        self.limiter.record_message(self.user_id)
        self.assertIn(self.user_id, self.limiter.user_history)
        
        # Manually backdate the user history to test cleanup
        self.limiter.user_history[self.user_id][0] = time.time() - 11.0
        self.limiter._cleanup_window(self.user_id, time.time())
        self.assertNotIn(self.user_id, self.limiter.user_history)

class TestThrottlingRateLimiter(unittest.TestCase):
    def setUp(self):
        self.limiter = ThrottlingRateLimiter(min_interval=10.0)
        self.user_id = "test_user_throttle"

    def test_first_message_allowed(self):
        self.assertTrue(self.limiter.can_send_message(self.user_id))
        self.assertTrue(self.limiter.record_message(self.user_id))

    def test_second_message_blocked_within_interval(self):
        self.limiter.record_message(self.user_id)
        self.assertFalse(self.limiter.can_send_message(self.user_id))
        self.assertFalse(self.limiter.record_message(self.user_id))

    def test_wait_time_calculation(self):
        self.limiter.record_message(self.user_id)
        wait_time = self.limiter.time_until_next_allowed(self.user_id)
        self.assertGreater(wait_time, 0)
        self.assertLessEqual(wait_time, 10.0)

    def test_message_allowed_after_interval(self):
        self.limiter.user_history[self.user_id] = time.time() - 11.0
        self.assertTrue(self.limiter.can_send_message(self.user_id))
        self.assertTrue(self.limiter.record_message(self.user_id))

if __name__ == '__main__':
    unittest.main()
