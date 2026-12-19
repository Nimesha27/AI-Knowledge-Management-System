def extract_rich_text(block: dict) -> str:
    block_type = block.get("type")
    block_data = block.get(block_type, {})
    rich_text = block_data.get("rich_text", [])
    return " ".join(part.get("plain_text", "") for part in rich_text)


def extract_file_from_block(block: dict) -> dict | None:
    block_type = block.get("type")

    if block_type not in ["file", "image", "pdf"]:
        return None

    block_data = block.get(block_type, {})

    file_data = block_data.get("file") or block_data.get("external") or {}

    name = block_data.get("caption", [])
    caption = " ".join(part.get("plain_text", "") for part in name)

    return {
        "name": caption or f"{block_type} attachment",
        "source": "notion",
        "block_id": block.get("id"),
        "block_type": block_type,
        "temporary_url": file_data.get("url"),
    }


def blocks_to_text(blocks: list[dict]) -> str:
    lines = []

    for block in blocks:
        text = extract_rich_text(block).strip()
        if text:
            lines.append(text)

    return "\n".join(lines)


def extract_files_from_blocks(blocks: list[dict]) -> list[dict]:
    files = []

    for block in blocks:
        file_item = extract_file_from_block(block)
        if file_item:
            files.append(file_item)

    return files