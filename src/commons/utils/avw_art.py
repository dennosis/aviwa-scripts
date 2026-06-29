from commons.schemas.avw_art import AvwArt, ArtDimension


def dimension_to_text(dimension: ArtDimension):
    refs = []
    dims = []

    if dimension.width:
        refs.append("L")
        dims.append(f"{dimension.width}cm")

    if dimension.height:
        refs.append("A")
        dims.append(f"{dimension.height}cm")

    if dimension.depth:
        refs.append("P")
        dims.append(f"{dimension.depth}cm")

    return " x ".join(dims) + f" ({' x '.join(refs)})"


def create_synthetic_description(art: AvwArt):
    texts = [
        f"Obra: {art.name}",
        f"Artista: {art.artist_name}",
    ]

    if art.year:
        texts.append(f"Ano da obra: {art.year}")

    texts.append(f"Dimensões totais: {dimension_to_text(art.dimensions[0])}")

    if art.materials_tags and len(art.materials_tags) > 0:
        texts.append(f"Meteriais: {'. '.join(art.materials_tags)}")

    if art.delivery_information:
        texts.append(art.delivery_information)

    if art.stock_information:
        texts.append(art.stock_information)

    if art.extra_description:
        texts.append(art.extra_description)

    return "\n".join(texts)
