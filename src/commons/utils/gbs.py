from pathlib import Path
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from playwright.async_api import Page, Locator
from commons.schemas.ui_entity_mapping import UIInputIdElement, ScrapingListingItem
from commons.helpers.ui_entity_processor import (
    UiEntityWithListingProcessor,
    UiEntityWithListingModalProcessor,
)
from commons.utils.dict import MatchType, subdict, is_match_dict
from commons.utils.playwright_with_ui_entity_mapping import CustomFill


class GbsData(BaseModel):
    resource: Dict[str, Any]
    resource_price: Dict[str, Any]
    product: Dict[str, Any]
    product_parts: Dict[str, Any]
    product_part_resources: Dict[str, Any]
    composition: Dict[str, Any]
    composition_library: Dict[str, Any]


async def fill_input_code(
    form: Locator, input: UIInputIdElement, value: Any, page: Page
):
    if not isinstance(value, str):
        raise ValueError(f"O campo {input.id_} possui valor inválido.")

    await form.locator(f"input[name='{input.name}']").first.click()

    code_editor = page.locator(".modal-content #code .CodeMirror")
    await code_editor.wait_for(state="visible", timeout=10000)

    await code_editor.click()

    await page.keyboard.press("Control+A")
    await page.keyboard.press("Backspace")
    await page.keyboard.type(value)

    await page.locator(".modal-content #salvar-modal-large").first.click()


def find_match(
    items: List[ScrapingListingItem],
    match: Dict[str, Any],
    match_type: Optional[MatchType] = None,
) -> Optional[Dict[str, Any]]:

    for item in items:
        data = item.data
        if is_match_dict(data, match, match_type):
            return data
    return None


def find_field(
    items: List[ScrapingListingItem],
    match: Dict[str, Any],
    field_name: str,
    match_type: Optional[MatchType] = None,
) -> Optional[str]:
    item = find_match(items, match, match_type) or {}
    return item.get(field_name)


async def create_or_update(
    page: Page,
    file_mapping: Path,
    data: Dict[str, Any],
    match: Optional[Dict[str, str]] = None,
    match_type: Optional[MatchType] = None,
    checker_field_name: Optional[str] = "id",
    url_params: Optional[Dict[str, str]] = None,
    is_modal: bool = False,
    ignore_disabled: bool = False,
):
    if match is None:
        match = subdict(data, ["name"])

    custom_fill: CustomFill = {"text_code_modal": fill_input_code}

    if is_modal:
        entity_proc = UiEntityWithListingModalProcessor(
            page,
            file_mapping,
            url_params,
            custom_fill=custom_fill,
            ignore_disabled=ignore_disabled,
        )
    else:
        entity_proc = UiEntityWithListingProcessor(
            page,
            file_mapping,
            url_params,
            custom_fill=custom_fill,
            ignore_disabled=ignore_disabled,
        )

    field = find_field(
        await entity_proc.list_items(), match, checker_field_name, match_type
    )
    if field is None:
        await entity_proc.create_item(data)
        field = find_field(
            await entity_proc.list_items(), match, checker_field_name, match_type
        )
    else:
        await entity_proc.update_item(data, match, match_type)

    if field is None:
        raise ValueError("Falha ao criar/atualizar item")

    return entity_proc, field
