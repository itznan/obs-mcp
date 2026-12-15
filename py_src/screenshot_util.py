#!/usr/bin/env python3
"""Multimodal screenshot formatting helper matching src/screenshot-util.ts."""

import re
from typing import List, Optional, Tuple
from mcp.types import ImageContent, TextContent


def format_screenshot_content(
    image_data: str,
    source_name: Optional[str] = None,
    image_format: str = "png",
    image_width: int = 960,
) -> List[object]:
    """Strip optional Data URI prefix and return [TextContent, ImageContent]."""
    raw_base64 = image_data or ""
    mime_type = f"image/{image_format.lower()}"
    if mime_type == "image/jpg":
        mime_type = "image/jpeg"

    if raw_base64.startswith("data:"):
        match = re.match(r"^data:([^;]+);base64,(.+)$", raw_base64, flags=re.DOTALL)
        if match:
            mime_type = match.group(1)
            raw_base64 = match.group(2)
        elif "," in raw_base64:
            raw_base64 = raw_base64.split(",", 1)[1]

    summary = TextContent(
        type="text",
        text=(
            f"Captured screenshot for '{source_name or 'active scene'}' "
            f"({image_width}px width, {mime_type}). "
            "Multimodal image payload attached for vision inspection."
        ),
    )
    image = ImageContent(
        type="image",
        data=raw_base64.strip(),
        mimeType=mime_type,
    )
    return [summary, image]
