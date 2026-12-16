import Util.input
import Util.ranges

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _parse_line(line):
	parts = line.split(' ')
	if parts[3] == '+':
		operation = 'add'
		value = int(parts[4])
	elif parts[3] == '-':
		operation = 'r_sub'  # reverese and subtract
		value = int(parts[2])
	if len(parts) > 5:
		condition = parts[7]
		condition_value = int(parts[8])
	else:
		condition = None
		condition_value = None
	return {'operation': operation, 'value': value, 'condition': condition, 'condition_value': condition_value}

def _perform_instruction(instruction, value):
	if instruction['condition'] is not None:
		if instruction['condition'] == '>' and value <= instruction['condition_value']:
			return value
		if instruction['condition'] == '<' and value >= instruction['condition_value']:
			return value
	if instruction['operation'] == 'add':
		return value + instruction['value']
	elif instruction['operation'] == 'r_sub':
		return instruction['value'] - value

def _spans_add(spans, value):
	for i in spans.spans:
		i.move(value)
	return spans

def _spans_invert(spans):
	for i in spans.spans:
		i.start, i.end = -i.end + 1, -i.start + 1
	return spans

def _perform_inverse_instruction(instruction, spans):
	if instruction['condition'] is not None:
		if instruction['condition'] == '>':
			if instruction['operation'] == 'add':
				_, A = spans.split(instruction['condition_value'] + instruction['value'] + 1)
				A = _spans_add(A, -instruction['value'])
			elif instruction['operation'] == 'r_sub':
				A, _ = spans.split(instruction['value'] - instruction['condition_value'])
				A = _spans_add(_spans_invert(A), instruction['value'])
			B, _ = spans.split(instruction['condition_value'] + 1)
			return A.union(B)
		if instruction['condition'] == '<':
			if instruction['operation'] == 'add':
				A, _ = spans.split(instruction['condition_value'] + instruction['value'])
				A = _spans_add(A, -instruction['value'])
			elif instruction['operation'] == 'r_sub':
				_, A = spans.split(instruction['value'] - instruction['condition_value'] + 1)
				A = _spans_add(_spans_invert(A), instruction['value'])
			_, B = spans.split(instruction['condition_value'])
			return A.union(B)
	elif instruction['operation'] == 'add':
		return _spans_add(spans, -instruction['value'])
	elif instruction['operation'] == 'r_sub':
		return _spans_add(_spans_invert(spans), instruction['value'])

def silver(input_lines):
	instructions = Util.input.ParseInputLines(input_lines, _parse_line)
	accumulator = 2026
	for i in instructions:
		accumulator = _perform_instruction(i, accumulator)
	return accumulator

def gold(input_lines):
	instructions = Util.input.ParseInputLines(input_lines, _parse_line)
	possible_accumulator = Util.ranges.Spans(Util.ranges.Span(2026, 2027))
	for i in instructions[::-1]:
		possible_accumulator = _perform_inverse_instruction(i, possible_accumulator)
	return len(possible_accumulator)
