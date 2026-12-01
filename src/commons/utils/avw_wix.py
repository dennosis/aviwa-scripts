from typing import Optional
import requests
import glob
from commons.utils.images import download_image
from commons.consts.environment import WixConsts


def get_products(
    api_url: str = WixConsts.API_URL,
    api_key: str = WixConsts.API_KEY,
    site_id: str = WixConsts.SITE_ID,
    limit: int = 100,
    offset: int = 0,
    filter: Optional[dict] = None,
    sort: Optional[dict] = None,
) -> dict:
    """
    Retorna uma lista de produtos do Wix Stores via /stores/v1/products/query.

    Args:
        api_key:  Chave de API do Wix (Authorization header).
        site_id:  ID do site Wix (wix-site-id header).
        limit:    Quantidade de produtos por página (máx. 100).
        offset:   Número de produtos a pular (paginação por offset).
        filter:   Filtro opcional, ex: {"name": {"$startsWith": "Café"}}.
        sort:     Ordenação opcional, ex: {"fieldName": "name", "order": "ASC"}.

    Returns:
        Dict com campos `products` (list) e `metadata` (paginação).
    """
    url = f"{api_url}/stores/v1/products/query"

    headers = {
        "Content-Type": "application/json",
        "Authorization": api_key,
        "wix-site-id": site_id,
    }

    query = {
        "paging": {
            "limit": limit,
            "offset": offset,
        }
    }

    if filter:
        query["filter"] = filter
    if sort:
        query["sort"] = sort

    payload = {"query": query}

    response = requests.post(url, json=payload, headers=headers)
    response.raise_for_status()

    return response.json()


def get_all_products(
    api_url: str = WixConsts.API_URL,
    api_key: str = WixConsts.API_KEY,
    site_id: str = WixConsts.SITE_ID,
) -> list[dict]:
    """
    Itera todas as páginas e retorna a lista completa de produtos.
    """
    all_products = []
    offset = 0
    limit = 100

    while True:
        try:
            data = get_products(api_url, api_key, site_id, limit=limit, offset=offset)
        except Exception as e:
            print(f"Erro ao buscar produtos no offset {offset}: {e}")
            break

        if not data:
            break

        products = data.get("products", [])

        if not products:
            break

        all_products.extend(products)

        total = data.get("totalResults", 0)

        offset += limit

        if offset >= total:
            break

    return all_products


def get_sites(
    api_key: str = WixConsts.API_KEY, account_id: str = WixConsts.ACCOUNT_ID
) -> list:
    """
    Lista todos os sites da conta Wix.
    Requer API Key com permissão de leitura de sites.
    """
    url = f"{WixConsts.WIX_API_BASE}/site-list/v2/sites/query"

    headers = {
        "Authorization": api_key,
        "wix-account-id": account_id,
        "Content-Type": "application/json",
    }

    response = requests.post(url, json={}, headers=headers)
    response.raise_for_status()
    sites = response.json().get("sites", [])
    return sites


def download_artworks_images(artworks: list[dict], base_path: str, base_timeout=10):
    for artwork in artworks:
        try:
            file_prefix = f"{base_path}/{artwork['code']}"

            # procura qualquer arquivo com esse nome + qualquer extensão
            existing_files = glob.glob(f"{file_prefix}.*")

            if existing_files:
                print(
                    f"Image already exists for artwork ID {artwork['code']}, skipping..."
                )
                continue

            download_image(
                artwork["imageUrl"],
                file_prefix,
                timeout=base_timeout,
            )
            print(f"Downloaded image for artwork ID {artwork['code']}")

        except Exception as e:
            print(f"Failed to download image for artwork ID {artwork['code']}: {e}")
