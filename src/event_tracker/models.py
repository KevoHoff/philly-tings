from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class Source(BaseModel):
    name: str
    url: str
    
    
class Address(BaseModel):
    name: Optional[str]
    street: Optional[str]
    city: Optional[str]
    state: Optional[str]
    zip: Optional[int]


class Date(BaseModel):
    date: date
    duration: int
    
class Tag(str, Enum):
    MUSIC="live_music"
    ARTS="arts_crafts"
    SEASONAL="seasonal"
    SHOPPING="shopping"
    NIGHTLIFE="nightlife"
    SPORTS="sports"
    FOOD="food"
    DRINKS="drinks"
    VOLUNTEER="volunteer"
    EXERCISE="exercise"
    NETWORKING="networking"


class Event(BaseModel):
    title: str
    desc: str
    address: Address
    date: date
    url: str
    tags: List[Tag]
    
    
class Events(BaseModel):
    events: List[Event] = Field(default_factory=list)
