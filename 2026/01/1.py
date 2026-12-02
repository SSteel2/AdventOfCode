import Util.input
import Util.Frequency

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _parseLine(line):
	return int(line)

def _solve(input_lines):
	id_list = Util.input.ParseInputLines(input_lines, _parseLine)
	frequency = Util.Frequency.Frequency()
	for id in id_list:
		frequency.add(id)
	return frequency.orderedKeys()

def silver(input_lines):
	sorted_ids = _solve(input_lines)
	return sorted_ids[0] * sorted_ids[1] * sorted_ids[2]

def gold(input_lines):
	sorted_ids = _solve(input_lines)
	return sorted_ids[-1] * sorted_ids[-2] * sorted_ids[-3]