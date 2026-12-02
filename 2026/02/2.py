import Util.input
import Util.Frequency

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

# red, orange, yellow, green, blue, violet
waypoint_order = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
optimal_waypoints = ['r', 'v', 'b', 'g', 'y', 'o']

def _distance(current, next):
	distance = (waypoint_order[next] - waypoint_order[current]) % 6
	if distance == 0:
		return 6
	else:
		return distance

def silver(input_lines):
	instructions = input_lines[0]
	total = 0
	position = 'r'
	for i in instructions:
		total += _distance(position, i)
		position = i
	return total

def gold(input_lines):
	instructions = input_lines[0]
	frequencies = Util.Frequency.Frequency()
	for i in instructions:
		frequencies.add(i)
	total = 0
	position = 'r'
	for waypoint in optimal_waypoints:
		if waypoint in frequencies:
			total += _distance(position, waypoint) + 6 * (frequencies[waypoint] - 1)
			position = waypoint
	return total

