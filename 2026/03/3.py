import Util.input

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _solve(input_lines, is_grid_aligned):
	square_count = 0
	line_length = len(input_lines[0])
	for i, line in enumerate(input_lines):
		for j, col in enumerate(line):
			if col == '#':
				for k in range(j + 1, min(line_length, line_length + j - i)):
					if line[k] == '#':
						if input_lines[i + k - j][k] == '#' and input_lines[i + k - j][j] == '#':
							square_count += 1
				if not is_grid_aligned:
					for l in range(i + 1, min(line_length, i + j + 1)):
						for k in range(j + 1, min(line_length, line_length + j - l)):
							if input_lines[l][k] == '#' and input_lines[i + k - j][j - l + i] == '#' and input_lines[l + k - j][k - l + i] == '#':
								square_count += 1
	return square_count

def silver(input_lines):
	return _solve(input_lines, True)

def gold(input_lines):
	return _solve(input_lines, False)
