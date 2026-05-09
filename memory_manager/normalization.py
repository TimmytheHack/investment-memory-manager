import re
import string

from .models import MEMORY_LONG_TERM_PREFERENCE


def normalize_text(text: str) -> str:
    lowered = text.lower()
    punctuation = string.punctuation + "，。！？、；：（）【】《》“”‘’"
    table = str.maketrans("", "", punctuation)
    return re.sub(r"\s+", "", lowered.translate(table))


def canonicalize_content(text: str, memory_type: str) -> str:
    content = text.strip()
    content = re.sub(r"^(以后|后续|之后)[，,、\s]*", "", content)

    replacements = [
        ("少推", "少推荐"),
        ("多推", "多推荐"),
        ("商业化弱", "商业化太弱"),
        (r"gtm\s*弱", "商业化太弱"),
        (r"go-to-market\s*弱", "商业化太弱"),
    ]
    for source, target in replacements:
        content = re.sub(source, target, content, flags=re.IGNORECASE)

    if memory_type == MEMORY_LONG_TERM_PREFERENCE and content.startswith("可以多看"):
        content = "多关注" + content[len("可以多看") :]

    return content
