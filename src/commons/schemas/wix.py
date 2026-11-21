from typing import List, Optional
from enum import Enum
from pydantic import BaseModel


class Dimension(BaseModel):
    name: Optional[str] = None
    width: float
    height: float
    depth: Optional[float] = None
    weight: Optional[float] = None


class ArtType(Enum):
    DIGITAL = "digital"
    SCULPTURE = "escultura"
    PAINTING = "pintura"


class DescriptionParsed(BaseModel):
    artist: str
    collection: Optional[str] = None
    dimensions: List[Dimension]
    colors: List[str]
    materials: Optional[List[str]] = None
    code: str
    year: Optional[int] = None
    delivery_information: Optional[str] = None
    stock_information: Optional[str] = None
    presentation_text: Optional[str] = None
    art_type: ArtType
    extra_description: Optional[str] = None
