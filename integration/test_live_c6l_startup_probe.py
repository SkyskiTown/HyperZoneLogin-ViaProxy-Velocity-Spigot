# SPDX-License-Identifier: AGPL-3.0-or-later
from types import SimpleNamespace
import unittest
from live_c6l_startup_probe import classify

def observed(**kwargs):
    counters=dict(state="config",closed=False,login_completed=True,login_acks=1,initial_settings=1,
                  config_completions=0,reconfigurations=0,registries=0,known_pack_requests=0,play_logins=0)
    counters.update(kwargs)
    return SimpleNamespace(**counters)

class StartupOracleTests(unittest.TestCase):
    def test_historical_signature(self):
        self.assertEqual(classify(observed(),False),"historical-empty-config-stall")
    def test_other_no_waiting(self):
        for alteration in ({"closed":True},{"login_completed":False},{"login_acks":0},
                           {"initial_settings":0},{"registries":1},{"known_pack_requests":1}):
            self.assertEqual(classify(observed(**alteration),False),"other-no-waiting")
    def test_exact_completed_config(self):
        client=observed(state="play",config_completions=1,registries=20,known_pack_requests=1,play_logins=1)
        self.assertEqual(classify(client,True),"waiting-config-complete")
        client.registries=0
        self.assertEqual(classify(client,True),"unexpected-waiting-counters")
