from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
from PIL import Image
from scripts.start_camera_panel import PanelServer, ROOT


class CandidateModelTests(unittest.TestCase):
    def test_explicit_model_is_used_without_replacing_default_or_teaching_expected(self):
        with tempfile.TemporaryDirectory(dir=ROOT/'data') as tmp:
            folder=Path(tmp)
            photo=folder/'fixture.jpg'
            Image.new('RGB',(64,48),'white').save(photo)
            predicted={'category':'plastic','score':0.91,'decision':'candidate','model_version':'candidate-test'}
            model=Mock();model.predict.return_value=predicted
            factory=Mock(return_value=model)
            server=PanelServer(0,'NO_HARDWARE',folder/'captures',test_image=photo,
                               artifacts=folder/'candidate')
            try:
                with patch.dict('sys.modules',{'ml.predict':SimpleNamespace(Classifier=factory)}):
                    result=server.capture('metal',color_mode='raw')
                factory.assert_called_once_with(artifacts=(folder/'candidate').resolve())
                self.assertEqual(result['prediction']['category'],'plastic')
                self.assertEqual(server.trials.recent()[0]['expected'],'metal')
                self.assertTrue(photo.exists())
                self.assertFalse((folder/'candidate').exists())
            finally:server.server_close()


if __name__=='__main__':unittest.main()
