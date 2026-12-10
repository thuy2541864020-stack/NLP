def print_matrix(W):
	n = len(W)
	print("      " + "".join(f"S{j+1:<5d}" for j in range(n)))
	for i in range(n):
		print(f"S{i+1:<4d} " + "".join(f"{W[i][j]:<6.0f}" for j in range(n)))
