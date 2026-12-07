from core import step


# @step("tokenizer", "whitespace", requires=["sentences"], provides=["tokens"])
# def tokenize_whitespace(sentences):
# 	# TODO
# 	return [s.lower().split() for s in sentences]


# @step("tokenizer", "pyvi", requires=["sentences"], provides=["tokens"])
# def tokenize_pyvi(sentences):
# 	# TODO: [ViTokenizer.tokenize(s).split() for s in sentences]
# 	return [s.lower().split() for s in sentences]


# @step("tokenizer", "underthesea", requires=["sentences"], provides=["tokens"])
# def tokenize_underthesea(sentences):
# 	# TODO: [word_tokenize(s) for s in sentences]
# 	return [s.lower().split() for s in sentences]
