import mimetypes
import requests


def download_image(url: str, name: str, timeout=10):
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()

    content_type = response.headers.get("content-type")
    extension = mimetypes.guess_extension(content_type)

    if not extension:
        extension = ".jpg"

    file_name = f"{name}{extension}"

    with open(file_name, "wb") as f:
        f.write(response.content)
