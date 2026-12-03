from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field, model_validator, field_validator

Category=Literal['glass','metal','plastic','paper','other']
Source=Literal['hardware','simulation']

class Record(BaseModel):
    model_config=ConfigDict(extra='forbid')
    schema_version: Literal[1]=1
    device_id: str=Field(min_length=1,max_length=64,pattern=r'^[a-zA-Z0-9_-]+$')
    timestamp: datetime | None=None
    source: Source

    @field_validator('schema_version',mode='before')
    @classmethod
    def schema(cls,value):
        if type(value) is not int or value!=1: raise ValueError('schema_version must be integer 1')
        return value

    @field_validator('timestamp')
    @classmethod
    def aware(cls,value):
        if value is not None and value.tzinfo is None: raise ValueError('timestamp requires timezone')
        return value

class Event(Record):
    event_id: UUID
    category: Category | None=None
    score: float | None=Field(default=None,ge=0,le=1,allow_inf_nan=False,strict=True)
    model_version: str | None=Field(default=None,min_length=1,max_length=100)
    status: Literal['sorted','blocked','error']
    reason: str=Field(min_length=1,max_length=40)
    target_bin: Category | None=None

    @model_validator(mode='after')
    def route(self):
        if self.status=='sorted':
            if self.category is None or self.target_bin!=self.category or self.score is None or self.model_version is None:
                raise ValueError('sorted event requires matching category/target, score and model')
            if self.reason!='accepted': raise ValueError('sorted event reason must be accepted')
        elif self.target_bin is not None:
            raise ValueError('blocked/error event cannot have a target')
        return self

class Telemetry(Record):
    measurement_id: UUID
    category: Category
    sensor_ok: bool=Field(strict=True)
    distance_cm: float | None=Field(default=None,gt=0,le=500,allow_inf_nan=False,strict=True)
    fill_pct: float | None=Field(default=None,ge=0,le=100,allow_inf_nan=False,strict=True)

    @model_validator(mode='after')
    def validity(self):
        if self.sensor_ok and (self.distance_cm is None or self.fill_pct is None):
            raise ValueError('valid sensor requires distance and fullness')
        if not self.sensor_ok and (self.distance_cm is not None or self.fill_pct is not None):
            raise ValueError('invalid sensor readings must be null')
        return self


class DemoScenario(BaseModel):
    model_config=ConfigDict(extra='forbid')
    category: Category='plastic'
    scenario: Literal['accepted','low_score','bin_full','sensor_invalid','camera_timeout']='accepted'
