from core import step


STOP_LIST = {"a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
			 "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
			 "will", "with"}


# @step("stopword", "vn_list", requires=["tokens"], provides=["filtered_tokens"])
def stop_word(tokenize) -> list[list]:
    return [token for token in tokenize(tokenize) if token not in STOP_LIST]
