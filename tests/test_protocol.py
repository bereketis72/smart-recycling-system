import unittest
from firmware.protocol import LineDecoder, PendingRequest, encode, validate, MAX_MESSAGE_BYTES

EVENT='f8f4f18b-6289-4cf8-ac3b-952ef5d3f5dc'
OTHER='f8f4f18b-6289-4cf8-ac3b-952ef5d3f5dd'

def prediction(event=EVENT):
    return dict(type='prediction',schema_version=1,event_id=event,category='plastic',
                score=.9,model_version='test-model',inference_ms=100)

class ProtocolTests(unittest.TestCase):
    def test_fragmented_and_multiple_messages(self):
        frame=encode(prediction());decoder=LineDecoder()
        self.assertEqual(decoder.feed(frame[:20]),([],[]))
        messages,errors=decoder.feed(frame[20:]+frame)
        self.assertEqual(messages,[prediction(),prediction()]);self.assertFalse(errors)

    def test_oversized_bad_and_recovery(self):
        decoder=LineDecoder()
        messages,errors=decoder.feed(b'x'*(MAX_MESSAGE_BYTES+100)+b'\n'+b'\xff\n'+encode(prediction()))
        self.assertEqual(messages,[prediction()]);self.assertEqual(len(errors),2)
        self.assertEqual(len(decoder.buffer),0)

    def test_invalid_scores_schema_and_categories(self):
        for field,values in [('score',[True,float('nan'),float('inf'),-.1,1.1]),
                             ('schema_version',[True,2]),('category',['unknown']),
                             ('inference_ms',[-1,True]),('event_id',['not-a-uuid'])]:
            for value in values:
                message=prediction();message[field]=value
                with self.assertRaises(ValueError): validate(message)

    def test_duplicate_keys_rejected(self):
        data=encode(prediction()).replace(b'"score":0.9',b'"score":0.9,"score":0.1')
        messages,errors=LineDecoder().feed(data)
        self.assertFalse(messages);self.assertEqual(len(errors),1)

    def test_wrong_repeat_and_timeout(self):
        pending=PendingRequest(1000);pending.begin(EVENT,0)
        self.assertEqual(pending.consume(prediction(OTHER),10)[1],'unmatched_event')
        self.assertEqual(pending.consume(prediction(),999)[1],'prediction')
        self.assertEqual(pending.consume(prediction(),999)[1],'unmatched_event')
        pending.begin(OTHER,1000)
        self.assertEqual(pending.consume(prediction(OTHER),2000)[1],'camera_timeout')
        self.assertIsNone(pending.event_id)

    def test_silence_and_camera_error(self):
        pending=PendingRequest(1000);pending.begin(EVENT,0)
        self.assertIsNone(pending.poll(999));self.assertEqual(pending.poll(1000),'camera_timeout')
        pending.begin(OTHER,1100)
        message=dict(type='camera_error',schema_version=1,event_id=OTHER,reason='capture_failed')
        self.assertEqual(pending.consume(message,1200)[1],'camera_error')
