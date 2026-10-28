import unittest
from ml.decision_bridge import DecisionBridge

class BridgeTests(unittest.TestCase):
    def test_low_score_and_clear_interlock(self):
        bridge=DecisionBridge()
        prediction={'category':'plastic','score':.4,'model_version':'test-v2'}
        result=bridge.process(prediction)
        self.assertEqual(result['reason'],'low_score')
        self.assertNotIn('OPEN_GATE',result['trace'])
        prediction['score']=.9
        self.assertEqual(bridge.process(prediction)['reason'],'input_not_clear')
        bridge.controller.clear_input()
        result=bridge.process(prediction)
        self.assertEqual(result['status'],'sorted')
        self.assertEqual(result['model_version'],'test-v2')
        self.assertEqual(result['source'],'model_simulation')

    def test_full_and_invalid_sensor(self):
        bridge=DecisionBridge()
        prediction={'category':'glass','score':.9,'model_version':'test'}
        bridge.controller.set_bin('glass',95,True)
        self.assertEqual(bridge.process(prediction)['reason'],'bin_full')
        bridge.controller.clear_input()
        bridge.controller.set_bin('glass',0,False)
        self.assertEqual(bridge.process(prediction)['reason'],'sensor_invalid')

    def test_high_score_does_not_override_uncertainty_or_filter_disagreement(self):
        for extra in [{'decision':'uncertain'},{'filter_disagreement':True},
                      {'decision':'candidate','filter_disagreement':True}]:
            with self.subTest(extra=extra):
                bridge=DecisionBridge()
                prediction={'category':'glass','score':.99,'model_version':'test',**extra}
                result=bridge.process(prediction)
                self.assertEqual(result['reason'],'uncertain_prediction')
                self.assertIsNone(result['target_bin'])
                self.assertNotIn('POSITION_CHUTE',result['trace'])
                self.assertNotIn('OPEN_GATE',result['trace'])
                self.assertEqual(bridge.process({'category':'glass','score':.99,'model_version':'test'})['reason'],'input_not_clear')
                bridge.controller.clear_input()
                self.assertEqual(bridge.process({'category':'glass','score':.99,'model_version':'test','decision':'candidate'})['reason'],'accepted')

    def test_malformed_prediction_does_not_change_input_state(self):
        invalid=[{'model_version':None},{'model_version':''},{'model_version':3},
                 {'decision':'sorted'},{'filter_disagreement':'false'},{'score':float('nan')}]
        for extra in invalid:
            bridge=DecisionBridge()
            with self.subTest(extra=extra),self.assertRaises(ValueError):
                bridge.process({'category':'glass','score':.99,'model_version':'test',**extra})
            self.assertFalse(bridge.controller.awaiting_clear)
        for threshold in [True,float('nan'),-.1,1.1]:
            with self.assertRaises(ValueError):DecisionBridge(threshold)
