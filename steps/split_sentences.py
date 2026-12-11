import re
from core import step


# @step("splitter", "regex", requires=["raw_text"], provides=["sentences"])
def split_sentences_regex(text: str) -> list:
	"""Cắt sau dấu . ! ? nếu theo sau là khoảng trắng và chữ hoa (luật tự viết, rất thô)."""
	parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())
	return [p.strip() for p in parts if p.strip()]
