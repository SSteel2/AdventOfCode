import Util.input

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _find_min_instruction_length(barcode):
	for instruction_length in range(1, len(barcode)):
		constraints = [None] * instruction_length
		for i, letter in enumerate(barcode):
			is_correct = True
			if letter != '?':
				current_constraint = constraints[i % instruction_length]
				if current_constraint == None or current_constraint == letter:
					constraints[i % instruction_length] = letter
				else:
					is_correct = False
					break
		if is_correct:
			return instruction_length
	return len(barcode)

def silver(input_lines):
	total_instructions = 0
	for line in input_lines:
		total_instructions += _find_min_instruction_length(line)
	return total_instructions

def gold(input_lines):
	return _find_min_instruction_length(''.join(input_lines))
