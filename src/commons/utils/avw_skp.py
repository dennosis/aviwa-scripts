import mimetypes
import os
import requests
from commons.consts.environment import AvwSkpConsts


def upload_file_to_temp(file_path: str) -> str:
    url = f"{AvwSkpConsts.API_URL}/temp/upload"

    mime_type, _ = mimetypes.guess_type(file_path)
    if mime_type is None:
        mime_type = "application/octet-stream"

    with open(file_path, "rb") as f:
        files = {"file": (os.path.basename(file_path), f, mime_type)}
        response = requests.post(url, files=files)

    response.raise_for_status()
    return response.json()["id"]


def get_tree_from_skp_file(file_path: str) -> list:

    file_id = upload_file_to_temp(file_path)
    params = {"fileId": file_id}
    response = requests.get(
        f"{AvwSkpConsts.API_URL}/file/structure", params=params, timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_instances_from_skp_file(file_path: str) -> list:

    file_id = upload_file_to_temp(file_path)
    params = {"fileId": file_id}
    response = requests.get(
        f"{AvwSkpConsts.API_URL}/file/instances", params=params, timeout=15
    )
    response.raise_for_status()
    return response.json()


def get_definitions_from_skp_file(file_path: str) -> list:

    file_id = upload_file_to_temp(file_path)
    params = {"fileId": file_id}
    response = requests.get(
        f"{AvwSkpConsts.API_URL}/file/definitions", params=params, timeout=15
    )
    response.raise_for_status()
    return response.json()


def create_painting_skp_file(
    image_path: str,
    width: float,
    height: float,
    thickness: float,
    name: str,
    output_path: str = "file.skp",
) -> bool:

    image_id = upload_file_to_temp(image_path)

    try:
        response = requests.post(
            f"{AvwSkpConsts.API_URL}/create/painting",
            json={
                "imageId": image_id,
                "width": width,
                "height": height,
                "thickness": thickness,
                "name": name,
            },
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

    except requests.HTTPError as e:
        print(e.what())
        print(e.response.json())

    return True


def create_swept_frame_in_skp_file(
    file_path: str,
    width: float,
    height: float,
    name: str,
    profile: list[tuple[float, float]] | None = None,
    output_path: str = "file.skp",
) -> bool:

    file_id = upload_file_to_temp(file_path)

    profile_dict = None

    if profile is not None:
        profile_dict = [{"x": x, "y": y} for x, y in profile]

    try:
        response = requests.post(
            f"{AvwSkpConsts.API_URL}/create/swept-frame",
            json={
                "fileId": file_id,
                "width": width,
                "height": height,
                "name": name,
                "profile": profile_dict,
            },
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

    except requests.HTTPError as e:
        print(e.what())
        print(e.response.json())

    return True


# TODO: deixar mais generica, para colocar imagem em qualquer posicao
def create_informative_image_in_skp_file(
    file_path: str,
    image_path: str,
    scale: float,
    name: str,
    output_path: str = "file.skp",
) -> bool:

    file_id = upload_file_to_temp(file_path)
    image_id = upload_file_to_temp(image_path)

    try:
        response = requests.post(
            f"{AvwSkpConsts.API_URL}/create/informative-image",
            json={"imageId": image_id, "fileId": file_id, "name": name, "scale": scale},
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

    except requests.HTTPError as e:
        print(e.what())
        print(e.response.json())

    return True


def create_wrap_definition_in_skp_file(
    file_path: str, name: str, attributes: list[dict], output_path: str = "file.skp"
) -> bool:

    file_id = upload_file_to_temp(file_path)

    try:
        response = requests.post(
            f"{AvwSkpConsts.API_URL}/file/create/wrap",
            json={"fileId": file_id, "name": name, "attributes": attributes},
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

    except requests.HTTPError as e:
        print(e.what())
        print(e.response.json())

    return True


def set_instance_locked_in_skp_file(
    file_path: str, guid: str, locked: bool = True, output_path: str = "file.skp"
) -> bool:

    file_id = upload_file_to_temp(file_path)

    try:
        response = requests.post(
            f"{AvwSkpConsts.API_URL}/file/update/instance/locked",
            json={"fileId": file_id, "guid": guid, "locked": locked},
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

    except requests.HTTPError as e:
        print(e.what())
        print(e.response.json())

    return True


def set_definition_attributes_in_skp_file(
    file_path: str, guid: str, attributes: list[dict], output_path: str = "file.skp"
) -> bool:

    file_id = upload_file_to_temp(file_path)

    try:
        response = requests.post(
            f"{AvwSkpConsts.API_URL}/file/update/definition",
            json={"fileId": file_id, "guid": guid, "attributes": attributes},
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

    except requests.HTTPError as e:
        print(e.what())
        print(e.response.json())

    return True


def build_attributes_for_reference(
    file_path: str,
    guid: str,
    attributes: list[str],
) -> list[dict]:

    attributes_unique = list(dict.fromkeys(attributes))

    if len(attributes_unique) == 0:
        raise ValueError("At least one attribute must be provided.")

    if len(attributes_unique) != len(attributes):
        raise ValueError("Attributes list contains duplicates.")

    definitions = get_definitions_from_skp_file(file_path)

    definition_name = None

    attributes_values = dict.fromkeys(attributes, None)

    for definition in definitions:
        if definition["guid"] == guid:
            definition_name = definition["name"]
            for dictionary in definition["dictionaries"]:
                for attr in dictionary["attributes"]:
                    if attr["key"] in attributes:
                        attributes_values[attr["key"]] = {
                            "value": attr["value"],
                            "dictName": dictionary["name"],
                        }

    if definition_name is None:
        raise ValueError(f"Definition GUID '{guid}' not found in the file.")

    atributes_none = [key for key, value in attributes_values.items() if value is None]
    if atributes_none:
        raise ValueError(f"Attributes not found for GUID '{guid}': {atributes_none}")

    final_attributes = []
    for key, data in attributes_values.items():
        final_attributes.append(
            {"dictName": data["dictName"], "key": key, "value": data["value"]}
        )
        final_attributes.append(
            {
                "dictName": data["dictName"],
                "key": f"_{key}_error",
                "value": f"<span class=subformula-success>{data['value']}</span>",
            }
        )
        final_attributes.append(
            {"dictName": data["dictName"], "key": f"_{key}_label", "value": key}
        )
        final_attributes.append(
            {
                "dictName": data["dictName"],
                "key": f"_{key}_formula",
                "value": f"{definition_name}!{key}",
            }
        )

    return final_attributes


def _search_tree(nodes: list, definition_name: str) -> tuple[str, str] | None:
    for node in nodes:
        if node["definition"]["name"] == definition_name:
            return node["definition"]["guid"], node["guid"]
        if node.get("children"):
            result = _search_tree(node["children"], definition_name)
            if result:
                return result
    return None


def get_definition_and_instance_guid(
    file_path: str,
    definition_name: str = None,
) -> tuple[str, str, str]:
    file_tree = get_tree_from_skp_file(file_path)
    if definition_name is None:
        if len(file_tree) != 1:
            raise ValueError("The file must contain exactly one top-level definition.")
        definition_name = file_tree[0]["definition"]["name"]
        definition_guid = file_tree[0]["definition"]["guid"]
        instance_guid = file_tree[0]["guid"]
    else:
        result = _search_tree(file_tree, definition_name)
        if result is None:
            raise ValueError(
                f"Definition with name '{definition_name}' not found in the file."
            )
        definition_guid, instance_guid = result
    return definition_name, definition_guid, instance_guid


def apply_image_material(
    file_path: str,
    image_path: str,
    name: str = None,
    output_path: str = "file.skp",
) -> bool:

    file_tree = get_tree_from_skp_file(file_path)

    definition_guid = None
    for inst in file_tree:
        if inst["definition"]["name"] == name:
            definition_guid = inst["definition"]["guid"]
            break

    if definition_guid is None:
        raise ValueError(f"Definition with name '{name}' not found in the file.")

    file_id = upload_file_to_temp(file_path)
    image_id = upload_file_to_temp(image_path)

    try:
        response = requests.post(
            f"{AvwSkpConsts.API_URL}/update/material/texture",
            json={"imageId": image_id, "fileId": file_id, "guid": definition_guid},
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

    except requests.HTTPError as e:
        print(e.what())
        print(e.response.json())

    return True


def apply_color_material(
    file_path: str,
    color: str,
    name: str = None,
    output_path: str = "file.skp",
) -> bool:

    file_tree = get_tree_from_skp_file(file_path)

    definition_guid = None
    for inst in file_tree:
        if inst["definition"]["name"] == name:
            definition_guid = inst["definition"]["guid"]
            break

    if definition_guid is None:
        raise ValueError(f"Definition with name '{name}' not found in the file.")

    file_id = upload_file_to_temp(file_path)

    print(file_id)

    try:
        response = requests.post(
            f"{AvwSkpConsts.API_URL}/update/material/color",
            json={"color": color, "fileId": file_id, "guid": definition_guid},
        )

        with open(output_path, "wb") as f:
            f.write(response.content)

    except requests.HTTPError as e:
        print(e.what())
        print(e.response.json())

    return True


def get_frame_channel_profile(
    a: float, b: float, c: float = 1.0, thickness: float = None
) -> list[tuple[float, float]]:

    inner_thickness = b - c

    if inner_thickness <= 0:
        raise ValueError("Invalid values: b, c.")

    perfil = [
        (a, 0.0),
        (a, b),
        (-0.5, b),
        (-0.5, inner_thickness),
        (0.0, inner_thickness),
        (0.0, inner_thickness - 1),
        (a - 0.5, inner_thickness - 1),
        (a - 0.5, 0.0),
    ]

    if thickness is not None and thickness != inner_thickness:
        diff = thickness - inner_thickness
        perfil = [(x, y + diff) for x, y in perfil]

    return perfil


def get_frame_single_profile(
    a: float, thickness: float = None
) -> list[tuple[float, float]]:

    perfil = [
        (0.0, 0.0),
        (a, 0.0),
        (a, thickness),
        (0.0, thickness),
    ]

    return perfil
