import Util.input

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _parse(input_line):
	return [i.strip('[]') for i in input_line.split(' ')]

def _perform_instruction(value, instruction):
	if instruction == 'oct':
		return int(oct(value)[2:])
	elif instruction == 'bksp':
		return value // 10
	elif instruction[0] == '*':
		return value * int(instruction[1:])
	elif instruction[0] == '/':
		return value // int(instruction[1:])
	elif '->' in instruction:
		old, new = instruction.split('->')
		return int(str(value).replace(old, new))
	else:
		return value * 10 + int(instruction)

def _find_posibilities(instructions, combinations, max_depth):
	all_combinations = set(combinations)
	for i in range(max_depth):
		new_combinations = set()
		for instruction in instructions:
			for value in combinations:
				new_value = _perform_instruction(value, instruction)
				if new_value not in all_combinations:
					new_combinations.add(new_value)
					all_combinations.add(new_value)
		combinations = new_combinations
	return all_combinations

def _find_all_posibilities(instructions, combinations):
	all_combinations = set(combinations)
	while len(combinations) > 0:
		new_combinations = set()
		for instruction in instructions:
			for value in combinations:
				new_value = _perform_instruction(value, instruction)
				if new_value < 10000 and new_value not in all_combinations:
					new_combinations.add(new_value)
					all_combinations.add(new_value)
		combinations = new_combinations
	return all_combinations

def silver(input_lines):
	instructions = _parse(input_lines[0])
	combinations = _find_posibilities(instructions, set([0]), 3)
	return sum(combinations)

def gold(input_lines):
	instructions = _parse(input_lines[0])
	combinations = _find_all_posibilities(instructions, set([0]))
	return sum(combinations)
