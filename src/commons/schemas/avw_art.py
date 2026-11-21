from enum import Enum

from pydantic import BaseModel


class ArtDimension(BaseModel):
    name: str | None = None
    width: float
    height: float
    depth: float | None = None
    weight: float | None = None


class ArtType(Enum):
    DIGITAL = "digital"
    SCULPTURE = "escultura"
    PAINTING = "pintura"


class AvwArt(BaseModel):
    id: str
    name: str
    raw_description: str | None = None
    image_urls: list[str] = []
    artist_name: str
    collection_name: str | None = None
    dimensions: list[ArtDimension] = []
    colors_tags: list[str] = []
    materials_tags: list[str] = []
    code: str | None = None
    year: int | None = None
    delivery_information: str | None = None
    stock_information: str | None = None
    presentation_text: str | None = None
    type: ArtType
    url: str
    extra_description: str | None = None
    price: float
    model_file_path: str
