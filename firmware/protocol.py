"""Executable UART reference; no GPIO or motor operations."""
import json
import math
from uuid import UUID

CATEGORIES=('glass','metal','plastic','paper','other')
MAX_MESSAGE_BYTES=512

def validate(message):
    if not isinstance(message,dict):
        raise ValueError('message must be an object')
    if type(message.get('schema_version')) is not int or message['schema_version']!=1:
        raise ValueError('unsupported schema')
    kind=message.get('type')
    if kind not in ('classify_request','prediction','camera_error'):
        raise ValueError('unknown message type')
    event=message.get('event_id')
    if not isinstance(event,str) or str(UUID(event))!=event:
        raise ValueError('canonical UUID required')
    if kind=='prediction':
        if message.get('category') not in CATEGORIES:
            raise ValueError('unknown category')
        score=message.get('score')
        if type(score) not in (float,int) or not math.isfinite(score) or not 0<=score<=1:
            raise ValueError('invalid score')
        version=message.get('model_version')
        if not isinstance(version,str) or not 1<=len(version)<=80:
            raise ValueError('invalid model version')
        timing=message.get('inference_ms')
        if type(timing) is not int or not 0<=timing<=120_000:
            raise ValueError('invalid inference duration')
    if kind=='camera_error' and message.get('reason') not in ('capture_failed','inference_failed','not_ready'):
        raise ValueError('invalid camera error')
    return message

def encode(message):
    data=json.dumps(validate(message),ensure_ascii=True,allow_nan=False,separators=(',',':')).encode()
    if len(data)>MAX_MESSAGE_BYTES:
        raise ValueError('message too long')
    return data+b'\n'

def unique_keys(pairs):
    result={}
    for key,value in pairs:
        if key in result: raise ValueError('duplicate JSON key')
        result[key]=value
    return result

class LineDecoder:
    """Bounded buffer; discard an oversized frame through its newline."""
    def __init__(self):
        self.buffer=bytearray()
        self.discard=False

    def feed(self,chunk):
        messages=[];errors=[]
        for byte in chunk:
            if byte==10:
                if not self.discard:
                    try:
                        messages.append(validate(json.loads(self.buffer.decode('utf-8'),object_pairs_hook=unique_keys)))
                    except (ValueError,TypeError,UnicodeError) as error:
                        errors.append(str(error))
                self.buffer.clear();self.discard=False
            elif not self.discard:
                if len(self.buffer)>=MAX_MESSAGE_BYTES:
                    self.buffer.clear();self.discard=True;errors.append('message too long')
                else: self.buffer.append(byte)
        return messages,errors

class PendingRequest:
    """Correlation and single-consumption guard; caller uses a monotonic clock."""
    def __init__(self,timeout_ms=5000):
        if type(timeout_ms) is not int or timeout_ms<=0: raise ValueError('invalid timeout')
        self.timeout_ms=timeout_ms
        self.event_id=None
        self.started_ms=None

    def begin(self,event_id,now_ms):
        if self.event_id is not None: raise ValueError('request already pending')
        message=validate({'type':'classify_request','schema_version':1,'event_id':event_id})
        self.event_id=event_id;self.started_ms=now_ms
        return message

    def expired(self,now_ms):
        return self.event_id is not None and now_ms-self.started_ms>=self.timeout_ms

    def consume(self,message,now_ms):
        validate(message)
        if self.expired(now_ms):
            self.event_id=None;return None,'camera_timeout'
        if self.event_id is None or message['event_id']!=self.event_id:
            return None,'unmatched_event'
        if message['type'] not in ('prediction','camera_error'):
            return None,'unexpected_message'
        self.event_id=None
        return message, 'prediction' if message['type']=='prediction' else 'camera_error'

    def poll(self,now_ms):
        if self.expired(now_ms):
            self.event_id=None;return 'camera_timeout'
        return None
