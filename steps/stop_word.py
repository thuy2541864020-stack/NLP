from core import step
from steps.tokenize import tokenize_re


STOP_LIST = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
			 "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
			 "will", "with"}


# @step("stopword", "vn_list", requires=["tokens"], provides=["filtered_tokens"])
def stop_word(sentences: list[str]) -> list[list[str]]:
	return [
		[token for token in tokenize_re(sentence) if token not in STOP_LIST]
		for sentence in sentences
	]
