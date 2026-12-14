import Util.input
import Util.directions
import Util.PriorityQueue
from collections import deque
import math

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _parse(input_lines):
	regions = []
	board = []
	for line in input_lines:
		if line == '':
			regions.append(board)
			board = []
			continue
		board.append(line)
	regions.append(board)
	return regions

def _create_distance_board(board, start_positions):
	distance_board = Util.directions.Convert(board, {'#': -1, '.': math.inf, 'S': math.inf, '@': math.inf})
	for start in start_positions:
		queue = deque()
		queue.append((start, 0))
		while len(queue) > 0:
			current, distance = queue.popleft()
			if distance < Util.directions.Get(distance_board, current):
				Util.directions.Set(distance_board, current, distance)
				for direction in Util.directions.DirectionsTable:
					new_location = Util.directions.Move(current, direction)
					if Util.directions.Get(distance_board, current) != -1:
						queue.append((new_location, distance + 1))
	return distance_board
	
def silver(input_lines):
	regions = _parse(input_lines)
	total = 1
	for region in regions:
		start_positions = Util.directions.Find(region, '@')
		end_positions = Util.directions.Find(region, 'S')
		distance_board = _create_distance_board(region, start_positions)
		total *= sum(Util.directions.Get(distance_board, i) for i in end_positions)
	return total

def _calculate_estimate(positions, distance_board):
	return sum(Util.directions.Get(distance_board, i) for i in positions)

def _best_possible_distance(positions, distance_board):
	return max(Util.directions.Get(distance_board, i) for i in positions)

def _create_visited_key(positions):
	return tuple(j for i in positions for j in i)

def _try_move(positions, direction, board):
	new_positions = []
	for position in positions:
		new_position = Util.directions.Move(position, direction)
		if Util.directions.Get(board, new_position) == '#':
			new_positions.append(position)
		else:
			new_positions.append(new_position)
	return new_positions

def _calculate_region_gold(region):
	start_positions = Util.directions.Find(region, '@')
	end_positions = Util.directions.Find(region, 'S')
	distance_board = _create_distance_board(region, end_positions)
	end_key = _create_visited_key(end_positions)
	visited = {}

	queue = Util.PriorityQueue.PriorityQueue()
	queue.append(_calculate_estimate(start_positions, distance_board), {'positions': start_positions, 'moves': 0})
	shortest_distance = math.inf
	while len(queue) > 0:
		current = queue.pop()
		positions_key = _create_visited_key(current['positions'])
		if positions_key == end_key:
			shortest_distance = current['moves']
			continue
		if positions_key in visited and current['moves'] >= visited[positions_key]:
			continue
		else:
			visited[positions_key] = current['moves']
		for direction in Util.directions.DirectionsTable:
			new_positions = _try_move(current['positions'], direction, region)
			if _best_possible_distance(new_positions, distance_board) + current['moves'] + 1 < shortest_distance:
				queue.append(_calculate_estimate(new_positions, distance_board) + current['moves'] + 1, {'positions': new_positions, 'moves': current['moves'] + 1})
	return shortest_distance

def gold(input_lines):
	regions = _parse(input_lines)
	total = 1
	for region in regions:
		total *= _calculate_region_gold(region)
	return total
