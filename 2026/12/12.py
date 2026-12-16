import Util.input
import Util.directions
import math
from collections import deque

UP = 1
RIGHT = 2
DOWN = 4
LEFT = 8
UP_DOWN = UP + DOWN
LEFT_RIGHT = LEFT + RIGHT
UP_LEFT = UP + LEFT
DOWN_LEFT = DOWN + LEFT
DOWN_RIGHT = DOWN + RIGHT
UP_RIGHT = UP + RIGHT

DirectionNumberMap = {
	'U': UP,
	'R': RIGHT,
	'D': DOWN,
	'L': LEFT
}

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _parse(input_lines):
	blocks = []
	block = []
	for line in input_lines:
		if line != '':
			block.append(line)
		else:
			blocks.append(block)
			block = []
	blocks.append(block)
	rooms = {}
	for i in range(0, len(blocks), 4):
		rooms[blocks[i][0][6]] = {'recursive': blocks[i + 1], 'mundane': blocks[i + 2]}
	return rooms

def _find_edge_cells(board):
	edge_cells = {}
	for i in range(len(board[0])):
		if board[0][i] == '.':
			edge_cells[UP] = (0, i)
		if board[i][0] == '.':
			edge_cells[LEFT] = (i, 0)
		if board[len(board) - 1][i] == '.':
			edge_cells[DOWN] = (len(board) - 1, i)
		if board[i][len(board) - 1] == '.':
			edge_cells[RIGHT] = (i, len(board) - 1)
	return edge_cells

def _create_mundane_distance_board(board, start_position):
	distance_board = Util.directions.Convert(board, {'#': -1, '.': math.inf})
	queue = deque()
	queue.append((start_position, 0))
	while len(queue) > 0:
		current, distance = queue.popleft()
		if distance < Util.directions.Get(distance_board, current):
			Util.directions.Set(distance_board, current, distance)
			for direction in Util.directions.DirectionsTable:
				new_location = Util.directions.Move(current, direction)
				if not Util.directions.IsOutOfBounds(distance_board, new_location) and Util.directions.Get(distance_board, current) != -1:
					queue.append((new_location, distance + 1))
	return distance_board

def _caluculate_mundane_distances(room):
	edge_cells = _find_edge_cells(room['mundane'])
	traversal_map = {}
	distance_board_left = _create_mundane_distance_board(room['mundane'], edge_cells[LEFT])
	traversal_map[UP_LEFT] = Util.directions.Get(distance_board_left, edge_cells[UP]) + 1
	traversal_map[LEFT_RIGHT] = Util.directions.Get(distance_board_left, edge_cells[RIGHT]) + 1
	traversal_map[DOWN_LEFT] = Util.directions.Get(distance_board_left, edge_cells[DOWN]) + 1
	distance_board_up = _create_mundane_distance_board(room['mundane'], edge_cells[UP])
	traversal_map[UP_RIGHT] = Util.directions.Get(distance_board_up, edge_cells[RIGHT]) + 1
	traversal_map[UP_DOWN] = Util.directions.Get(distance_board_up, edge_cells[DOWN]) + 1
	distance_board_down = _create_mundane_distance_board(room['mundane'], edge_cells[DOWN])
	traversal_map[DOWN_RIGHT] = Util.directions.Get(distance_board_down, edge_cells[RIGHT]) + 1
	return traversal_map

def _create_recursive_distance_board(room, distances, start_position, start_direction):
	distance_board = [[{'U': math.inf, 'R': math.inf, 'D': math.inf, 'L': math.inf} for i in range(len(room['recursive'][0]))] for j in range(len(room['recursive']))]
	queue = deque()
	queue.append((start_position, 0, start_direction))
	while len(queue) > 0:
		current, distance, last_direction = queue.popleft()
		if Util.directions.IsOutOfBounds(distance_board, current):
			continue
		if distance < distance_board[current[0]][current[1]][Util.directions.Inverse(last_direction)]:
			distance_board[current[0]][current[1]][Util.directions.Inverse(last_direction)] = distance + 1
			current_distances = distances[Util.directions.Get(room['recursive'], current)]
			for direction in Util.directions.DirectionsTable:
				if direction == Util.directions.Inverse(last_direction):
					continue
				new_location = Util.directions.Move(current, direction)
				cell_traversal_distance = current_distances[DirectionNumberMap[Util.directions.Inverse(last_direction)] + DirectionNumberMap[direction]]
				if cell_traversal_distance == math.inf:
					continue
				distance_board[current[0]][current[1]][direction] = distance + cell_traversal_distance
				queue.append((new_location, distance + cell_traversal_distance, direction))
	return distance_board

def _calculate_recursive_distance(room, distances):
	traversal_map = {UP_DOWN: math.inf, LEFT_RIGHT: math.inf, UP_LEFT: math.inf, DOWN_LEFT: math.inf, DOWN_RIGHT: math.inf, UP_RIGHT: math.inf}
	for i in range(len(room['recursive'])):
		# checking mid cells would be enough, but I am already commited
		distance_board_R = _create_recursive_distance_board(room, distances, (i, 0), 'R')
		distance_board_L = _create_recursive_distance_board(room, distances, (i, len(room['recursive']) - 1), 'L')
		distance_board_U = _create_recursive_distance_board(room, distances, (len(room['recursive']) - 1, i), 'U')
		distance_board_D = _create_recursive_distance_board(room, distances, (0, i), 'D')
		for j in range(len(room['recursive'])):
			distance = Util.directions.Get(distance_board_R, (0, j))['U']
			if distance < traversal_map[UP_LEFT]:
				traversal_map[UP_LEFT] = distance
			distance = Util.directions.Get(distance_board_R, (len(room['recursive']) - 1, j))['D']
			if distance < traversal_map[DOWN_LEFT]:
				traversal_map[DOWN_LEFT] = distance
			distance = Util.directions.Get(distance_board_R, (j, len(room['recursive']) - 1))['R']
			if distance < traversal_map[LEFT_RIGHT]:
				traversal_map[LEFT_RIGHT] = distance

			distance = Util.directions.Get(distance_board_L, (0, j))['U']
			if distance < traversal_map[UP_RIGHT]:
				traversal_map[UP_RIGHT] = distance
			distance = Util.directions.Get(distance_board_L, (len(room['recursive']) - 1, j))['D']
			if distance < traversal_map[DOWN_RIGHT]:
				traversal_map[DOWN_RIGHT] = distance
			distance = Util.directions.Get(distance_board_L, (j, 0))['L']
			if distance < traversal_map[LEFT_RIGHT]:
				traversal_map[LEFT_RIGHT] = distance

			distance = Util.directions.Get(distance_board_U, (0, j))['U']
			if distance < traversal_map[UP_DOWN]:
				traversal_map[UP_DOWN] = distance
			distance = Util.directions.Get(distance_board_U, (j, len(room['recursive']) - 1))['R']
			if distance < traversal_map[DOWN_RIGHT]:
				traversal_map[DOWN_RIGHT] = distance
			distance = Util.directions.Get(distance_board_U, (j, 0))['L']
			if distance < traversal_map[DOWN_LEFT]:
				traversal_map[DOWN_LEFT] = distance

			distance = Util.directions.Get(distance_board_D, (len(room['recursive']) - 1, j))['D']
			if distance < traversal_map[UP_DOWN]:
				traversal_map[UP_DOWN] = distance
			distance = Util.directions.Get(distance_board_D, (j, len(room['recursive']) - 1))['R']
			if distance < traversal_map[UP_RIGHT]:
				traversal_map[UP_RIGHT] = distance
			distance = Util.directions.Get(distance_board_D, (j, 0))['L']
			if distance < traversal_map[UP_LEFT]:
				traversal_map[UP_LEFT] = distance

	return traversal_map

def silver(input_lines):
	rooms = _parse(input_lines)
	max_level = 9
	distances = {i: {} for i in range(max_level + 1)}
	for name in rooms:
		distances[0][name] = _caluculate_mundane_distances(rooms[name])
	for level in range(max_level):
		for name in rooms:
			distances[level + 1][name] = _calculate_recursive_distance(rooms[name], distances[level])
	return distances[max_level]['T'][LEFT_RIGHT] - 1		

def gold(input_lines):
	pass
