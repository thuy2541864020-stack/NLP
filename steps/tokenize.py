import re
from core import step


# @step("tokenizer", "whitespace", requires=["sentences"], provides=["tokens"])
def tokenize_re(sentence: str) -> list[str]:
	"""Viết thường rồi lấy các chuỗi chữ cái; giữ gạch nối trong từ ghép (battle-field)."""
	return re.findall(r"[a-z]+(?:-[a-z]+)*", sentence.lower())
