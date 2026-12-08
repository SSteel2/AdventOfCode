import Util.input
import math

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _parse(input_lines):
	seed = input_lines[0].split(' ')[-1]
	start = int(input_lines[1].split(' ')[-1])
	length = int(input_lines[2].split(' ')[-1])
	return {'seed': seed, 'start': start, 'length': length}

def _create_password_string(parameters):
	password_string = parameters['seed']
	repetition_length = 1
	position = 0
	while len(password_string) < parameters['start'] + parameters['length']:
		addition = password_string[position : position + repetition_length]
		position += 1
		password_string += addition[::-1]
		repetition_length += 1
	return password_string

def silver(input_lines):
	parameters = _parse(input_lines)
	password_string = _create_password_string(parameters)
	return password_string[parameters['start'] - 1: parameters['start'] - 1 + parameters['length']]

def _simplify_parameters(parameters):
	repetition = int((math.sqrt(1 + 4 * (parameters['start'] * 2 + len(parameters['seed']))) - 1) / 2)
	repetition_start = len(parameters['seed']) + (repetition + 1) * repetition // 2
	actual_offset = parameters['start'] - repetition_start
	repetition_offset = repetition + 1 - actual_offset - parameters['length']
	parameters['inverse'] *= -1
	parameters['start'] = repetition + 2 + repetition_offset
	return parameters

def gold(input_lines):
	parameters = _parse(input_lines)
	parameters['start'] += 100000000000000
	parameters['inverse'] = 1

	while parameters['start'] > 1000:
		parameters = _simplify_parameters(parameters)

	password_string = _create_password_string(parameters)
	return password_string[parameters['start'] - 1: parameters['start'] - 1 + parameters['length']][::parameters['inverse']]
