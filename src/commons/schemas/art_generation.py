from pydantic import BaseModel


class ArtPainting(BaseModel):
    name: str = "PAINTING"
    image_path: str
    width: float
    height: float
    thickness: float

    frame_name: str = "SWEPT_FRAME"
    frame_profile: list[tuple[float, float]]
    frame_material_path: str
