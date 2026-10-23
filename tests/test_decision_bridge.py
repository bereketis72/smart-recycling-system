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
