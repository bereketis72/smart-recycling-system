"""Feed server-generated predictions into hardware-free safety simulation."""
from simulator.controller import Controller

class DecisionBridge:
    def __init__(self, threshold=.8):
        self.controller=Controller()
        self.controller.score_threshold=threshold

    def process(self, prediction):
        event=self.controller.process(prediction['category'],prediction['score'])
        event['source']='model_simulation'
        event['model_version']=prediction['model_version']
        event['device_validated']=False
        return event
