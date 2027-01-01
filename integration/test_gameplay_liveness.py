#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Regression for the 0009-C false-positive playable-state predicate."""
import unittest
from types import SimpleNamespace

from live_hzl_auth import active


class PlayableStateTests(unittest.TestCase):
    def fixture(self, **updates):
        return SimpleNamespace(**({"closed": False, "state": "play",
                                   "reconfigurations": 1, "death_packets": 0} | updates))

    def test_living_backend_session(self):
        self.assertTrue(active(self.fixture()))

    def test_dead_socket_still_open(self):
        self.assertFalse(active(self.fixture(death_packets=1)))

    def test_waiting_limbo_is_not_backend(self):
        self.assertFalse(active(self.fixture(reconfigurations=0)))

    def test_closed_socket(self):
        self.assertFalse(active(self.fixture(closed=True)))

    def test_configuration_transition(self):
        self.assertFalse(active(self.fixture(state="config")))


if __name__ == "__main__":
    unittest.main()
