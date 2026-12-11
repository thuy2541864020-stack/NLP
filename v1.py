from steps import *

if __name__ == "__main__":
	sentences = split_sentences.split_sentences_regex(input.SHORT_TEXT)
	graph = build_graph.build_data(stop_word.stop_word(sentences))
	rank = page_rank.page_rank_dict_unweighted(graph)
	top_k = select.select_top_k(rank, sentences)
	print("rank--->", rank)
