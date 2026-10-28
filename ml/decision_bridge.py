"""Feed server-generated predictions into hardware-free safety simulation."""
from simulator.controller import Controller,number

class DecisionBridge:
    def __init__(self, threshold=.8):
        self.controller=Controller()
        self.controller.score_threshold=number(threshold,0,1)

    def process(self, prediction):
        if not isinstance(prediction,dict):raise ValueError('Tahmin nesnesi gerekli')
        model_version=prediction.get('model_version')
        if not isinstance(model_version,str) or not model_version.strip() or len(model_version)>100:
            raise ValueError('Geçerli model sürümü gerekli')
        decision=prediction.get('decision')
        if decision is not None and decision not in ('candidate','uncertain'):
            raise ValueError('Geçersiz tahmin kararı')
        disagreement=prediction.get('filter_disagreement',False)
        if type(disagreement) is not bool:raise ValueError('Filtre uyuşmazlığı boolean olmalı')
        # A high score cannot override an explicit uncertain/disagreement result.
        event=self.controller.process(prediction['category'],prediction['score'],
                                      prediction_ok=decision!='uncertain' and not disagreement)
        event['source']='model_simulation'
        event['model_version']=model_version
        event['device_validated']=False
        return event
