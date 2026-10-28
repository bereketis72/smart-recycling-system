import unittest
from simulator.controller import Controller, CATEGORIES, fullness


class ControllerTests(unittest.TestCase):
    def test_every_category_routes_before_opening(self):
        for category in CATEGORIES:
            c = Controller()
            event = c.process(category, .95)
            self.assertEqual(event["target_bin"], category)
            self.assertLess(event["trace"].index("POSITION_CHUTE"), event["trace"].index("OPEN_GATE"))
            self.assertLess(event["trace"].index("CLOSE_GATE"), event["trace"].index("RETURN_HOME"))

    def test_low_score_holds_gate(self):
        event = Controller().process("plastic", .79)
        self.assertEqual(event["reason"], "low_score")
        self.assertNotIn("OPEN_GATE", event["trace"])

    def test_camera_timeout_holds_gate(self):
        event = Controller().process("metal", .99, False)
        self.assertEqual(event["reason"], "camera_timeout")
        self.assertNotIn("OPEN_GATE", event["trace"])

    def test_full_and_bad_sensor_hold_gate(self):
        for fill, valid, reason in [(90, True, "bin_full"), (0, False, "sensor_invalid")]:
            c = Controller()
            c.set_bin("glass", fill, valid)
            event = c.process("glass", .9)
            self.assertEqual(event["reason"], reason)
            self.assertIsNone(event["target_bin"])
            self.assertNotIn("OPEN_GATE", event["trace"])

    def test_requires_input_clear_even_after_rejection(self):
        c = Controller()
        c.process("paper", .2)
        self.assertEqual(c.process("paper", .95)["reason"], "input_not_clear")
        c.clear_input()
        self.assertEqual(c.process("paper", .95)["status"], "sorted")

    def test_repeated_requests_cannot_release_again_after_success_or_any_rejection(self):
        for scenario in ['accepted','low_score','camera_timeout','bin_full','sensor_invalid','uncertain_prediction']:
            with self.subTest(scenario=scenario):
                c=Controller()
                if scenario=='bin_full':c.set_bin('glass',90,True)
                if scenario=='sensor_invalid':c.set_bin('glass',0,False)
                event=c.process('glass',.2 if scenario=='low_score' else .99,
                                camera_ok=scenario!='camera_timeout',prediction_ok=scenario!='uncertain_prediction')
                self.assertEqual(event['reason'],scenario)
                for _ in range(3):
                    blocked=c.process('metal',1)
                    self.assertEqual(blocked['reason'],'input_not_clear')
                    self.assertNotIn('OPEN_GATE',blocked['trace'])
                    self.assertIsNone(blocked['target_bin'])
                c.clear_input()
                self.assertEqual(c.process('metal',1)['reason'],'accepted')

    def test_threshold_boundaries_and_other_are_explicit(self):
        c=Controller();c.set_bin('other',89.9,True)
        self.assertEqual(c.process('other',.8)['reason'],'accepted')
        c.clear_input();c.set_bin('other',90,True)
        self.assertEqual(c.process('other',1)['reason'],'bin_full')
        c.clear_input();c.set_bin('other',0,False)
        self.assertEqual(c.process('other',1)['reason'],'sensor_invalid')

    def test_invalid_inputs(self):
        c = Controller()
        for score in [float("nan"), float("inf"), -1, 1.1, True, "0.9"]:
            with self.assertRaises(ValueError):
                c.process("metal", score)
        with self.assertRaises(ValueError):
            c.process("unknown", .9)
        with self.assertRaises(ValueError):
            c.set_bin("glass", 101, True)

    def test_fullness_calibration(self):
        self.assertEqual(fullness(30, 30, 5), 0)
        self.assertEqual(fullness(5, 30, 5), 100)
        self.assertEqual(fullness(17.5, 30, 5), 50)
        self.assertIsNone(fullness(None, 30, 5))
        with self.assertRaises(ValueError):
            fullness(0, 30, 5)
        with self.assertRaises(ValueError):
            fullness(10, 5, 30)


if __name__ == "__main__":
    unittest.main()
