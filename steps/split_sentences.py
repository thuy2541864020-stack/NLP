import re
from core import step


@step("splitter", "regex", requires=["raw_text"], provides=["sentences"])
def split_regex(raw_text):
	"""Cắt sau dấu . ! ? nếu theo sau là khoảng trắng và chữ hoa"""
	parts = re.split(r"(?<=[.!?])\s+(?=[A-Z])", raw_text.strip())
	return [p.strip() for p in parts if p.strip()]


# @step("splitter", "underthesea", requires=["raw_text"], provides=["sentences"])
# def split_underthesea(raw_text):
# 	# TODO: underthesea.sent_tokenize(raw_text)
# 	return [s.strip() for s in raw_text.split(".") if s.strip()]


# @step("splitter", "nltk", requires=["raw_text"], provides=["sentences"])
# def split_nltk(raw_text):
# 	# TODO: nltk.sent_tokenize(raw_text)
# 	return [s.strip() for s in raw_text.split(".") if s.strip()]
