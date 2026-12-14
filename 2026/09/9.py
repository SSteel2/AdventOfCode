import Util.input
import Util.directions
from collections import deque

EMPTY = 0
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
WALL = 16

OBJECT = 100
DENIED_POSITIONS = 200
FORCED_POSITIONS = 300
DIRECTIONS = 400

DirectionNumberMap = {
	'U': UP,
	'R': RIGHT,
	'D': DOWN,
	'L': LEFT
}

OppositesMap = {
	UP_DOWN: LEFT_RIGHT,
	LEFT_RIGHT: UP_DOWN,
	UP_LEFT: DOWN_RIGHT,
	DOWN_LEFT: UP_RIGHT,
	DOWN_RIGHT: UP_LEFT,
	UP_RIGHT: DOWN_LEFT
}

NumberSymbolMap = {
	EMPTY:      '.',
	UP_DOWN:    '|',
	LEFT_RIGHT: '-',
	UP_LEFT:    'J',
	DOWN_LEFT:  '7',
	DOWN_RIGHT: 'F',
	UP_RIGHT:   'L',
	WALL:       '#'
}

SymbolDirectionMap = {
	'|': ['U', 'D'],
	'-': ['L', 'R'],
	'L': ['U', 'R'],
	'J': ['U', 'L'],
	'F': ['D', 'R'],
	'7': ['D', 'L']
}

NumberDirectionMap = {
	UP_DOWN: ['U', 'D'],
	LEFT_RIGHT: ['L', 'R'],
	UP_RIGHT: ['U', 'R'],
	UP_LEFT: ['U', 'L'],
	DOWN_RIGHT: ['D', 'R'],
	DOWN_LEFT: ['D', 'L']
}

PrintTimes = {
	UP_DOWN:    2,
	LEFT_RIGHT: 3,
	UP_LEFT:    13,
	DOWN_LEFT:  7,
	DOWN_RIGHT: 5,
	UP_RIGHT:   11
}

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _initialize_table(input_lines):
	padded_table = Util.directions.PadTable(input_lines, 1, '#')
	board = [[None for i in range(len(padded_table[0]))] for j in range(len(padded_table))]
	# redo with convert from Util.directions
	for i, line in enumerate(padded_table):
		for j, col in enumerate(line):
			if col == '#':
				board[i][j] = {OBJECT: WALL}
			elif col == '.':
				board[i][j] = {OBJECT: EMPTY, DIRECTIONS: [], DENIED_POSITIONS: [], FORCED_POSITIONS: []}
			elif col == '|':
				board[i][j] = {OBJECT: UP_DOWN, DIRECTIONS: ['U', 'D']}
			elif col == '-':
				board[i][j] = {OBJECT: LEFT_RIGHT, DIRECTIONS: ['L', 'R']}
			elif col == 'L':
				board[i][j] = {OBJECT: UP_RIGHT, DIRECTIONS: ['U', 'R']}
			elif col == 'J':
				board[i][j] = {OBJECT: UP_LEFT, DIRECTIONS: ['U', 'L']}
			elif col == 'F':
				board[i][j] = {OBJECT: DOWN_RIGHT, DIRECTIONS: ['D', 'R']}
			elif col == '7':
				board[i][j] = {OBJECT: DOWN_LEFT, DIRECTIONS: ['D', 'L']}
	return board

def _fill_cell_inner(board, cell, position_i, position_j):
	for direction in Util.directions.DirectionsTable:
		neighbour_location = Util.directions.Move((position_i, position_j), direction)
		neighbour = Util.directions.Get(board, neighbour_location)
		if neighbour[OBJECT] == WALL:
			if direction not in cell[DENIED_POSITIONS]:
				cell[DENIED_POSITIONS].append(direction)
		elif neighbour[OBJECT] == EMPTY:
			continue
		else:
			inverse_direction = Util.directions.Inverse(direction)
			if inverse_direction in neighbour[DIRECTIONS]:
				if direction not in cell[FORCED_POSITIONS]:
					cell[FORCED_POSITIONS].append(direction)
			else:
				if direction not in cell[DENIED_POSITIONS]:
					cell[DENIED_POSITIONS].append(direction)
	if len(cell[FORCED_POSITIONS]) == 2:
		return DirectionNumberMap[cell[FORCED_POSITIONS][0]] + DirectionNumberMap[cell[FORCED_POSITIONS][1]]
	elif len(cell[DENIED_POSITIONS]) == 2:
		return OppositesMap[DirectionNumberMap[cell[DENIED_POSITIONS][0]] + DirectionNumberMap[cell[DENIED_POSITIONS][1]]]
	return None

def _fill_cell(board, cell, position_i, position_j):
	selected_object = _fill_cell_inner(board, cell, position_i, position_j)
	if selected_object != None:
		cell[OBJECT] = selected_object
		cell[DIRECTIONS] = NumberDirectionMap[cell[OBJECT]]
		return True
	return False

def _get_cell(board, alternatives, location):
	if location in alternatives:
		return alternatives[location]
	else:
		return Util.directions.Get(board, location)

def _fill_cell_alternatives(board, alternatives, cell, location):
	for direction in Util.directions.DirectionsTable:
		neighbour_location = Util.directions.Move(location, direction)
		neighbour = _get_cell(board, alternatives, neighbour_location)
		if neighbour[OBJECT] == WALL:
			if direction not in cell[DENIED_POSITIONS]:
				cell[DENIED_POSITIONS].append(direction)
		elif neighbour[OBJECT] == EMPTY:
			continue
		else:
			inverse_direction = Util.directions.Inverse(direction)
			if inverse_direction in neighbour[DIRECTIONS]:
				if direction not in cell[FORCED_POSITIONS]:
					cell[FORCED_POSITIONS].append(direction)
			else:
				if direction not in cell[DENIED_POSITIONS]:
					cell[DENIED_POSITIONS].append(direction)
	if any(i in cell[DENIED_POSITIONS] for i in cell[FORCED_POSITIONS]) or len(cell[FORCED_POSITIONS]) >= 3 or len(cell[DENIED_POSITIONS]) >= 3:
		return False
	object_value = None
	if len(cell[FORCED_POSITIONS]) == 2:
		object_value = DirectionNumberMap[cell[FORCED_POSITIONS][0]] + DirectionNumberMap[cell[FORCED_POSITIONS][1]]
	elif len(cell[DENIED_POSITIONS]) == 2:
		object_value = OppositesMap[DirectionNumberMap[cell[DENIED_POSITIONS][0]] + DirectionNumberMap[cell[DENIED_POSITIONS][1]]]
	if object_value != None:
		cell[OBJECT] = object_value
		cell[DIRECTIONS] = NumberDirectionMap[cell[OBJECT]]
		alternatives[location] = cell
	return True

def _contains_partial_loop(board, alternatives, location):
	cell = _get_cell(board, alternatives, location)
	neighbours = [_get_cell(board, alternatives, Util.directions.Move(location, direction)) for direction in cell[DIRECTIONS]]
	if any(i[OBJECT] == EMPTY for i in neighbours):
		return False
	next_direction = cell[DIRECTIONS][0]
	next_location = location
	path_length = 1
	while True:
		next_location = Util.directions.Move(next_location, next_direction)
		current_cell = _get_cell(board, alternatives, next_location)
		if current_cell[OBJECT] == EMPTY:
			return False
		if location == next_location:
			return Util.directions.CountAccessor(board, WALL, lambda x: x[OBJECT]) + path_length != len(board) * len(board[0])
		next_directions = [direction for direction in current_cell[DIRECTIONS] if direction != Util.directions.Inverse(next_direction)]
		if len(next_directions) != 1:
			print('Something went wrong in _contains_partial_loop, not exactly 1 direction to follow')
		next_direction = next_directions[0]

		path_length += 1
		if path_length > 1000000:
			print('Something went wrong in _contains_partial_loop, infinite loop')
			break
	return False

def _is_option_possible(board, position_i, position_j, possibility):
	alternatives = {}
	queue = deque()
	queue.append((position_i, position_j))
	while len(queue) > 0:
		current_location = queue.popleft()
		if current_location in alternatives:
			continue
		is_location_filled = False
		if current_location == (position_i, position_j):
			alternatives[current_location] = {OBJECT: possibility, DIRECTIONS: NumberDirectionMap[possibility]}
			is_location_filled = True
		else:
			if _fill_cell_alternatives(board, alternatives, {OBJECT: EMPTY, DIRECTIONS: [], DENIED_POSITIONS: [], FORCED_POSITIONS: []}, current_location):
				if current_location in alternatives:
					is_location_filled = True
			else:
				return False
		if is_location_filled:
			if _contains_partial_loop(board, alternatives, current_location):
				return False
			for direction in Util.directions.DirectionsTable:
				neighbour_location = Util.directions.Move(current_location, direction)
				cell = Util.directions.Get(board, neighbour_location)
				if cell[OBJECT] == EMPTY:
					queue.append(neighbour_location)
	return True

def _explore_cell(board, cell, position_i, position_j):
	possibilities = []
	# cell FORCED and DENIED directions should consist of single element in here
	for direction in NumberDirectionMap:
		if all(i in NumberDirectionMap[direction] for i in cell[FORCED_POSITIONS]) and all(i not in NumberDirectionMap[direction] for i in cell[DENIED_POSITIONS]):
			possibilities.append(direction)
	checked_possibilities = []
	for possibility in possibilities:
		if _is_option_possible(board, position_i, position_j, possibility):
			checked_possibilities.append(possibility)
	if len(checked_possibilities) == 0:
		print('Something went wrong in _explore_cell')
	elif len(checked_possibilities) == 1:
		cell[OBJECT] = checked_possibilities[0]
		cell[DIRECTIONS] = NumberDirectionMap[checked_possibilities[0]]
		return True
	return False

def _bfs_fill(board, start_i, start_j):
	# visited = set()
	# visited.add((start_i, start_j))
	queue = deque()
	for direction in Util.directions.DirectionsTable:
		neighbour_location = Util.directions.Move((start_i, start_j), direction)
		if Util.directions.Get(board, neighbour_location)[OBJECT] == EMPTY:
			queue.append(neighbour_location)
	solved_locations = 0
	while len(queue) > 0:
		current_location = queue.popleft()
		current_cell = Util.directions.Get(board, current_location)
		if current_cell[OBJECT] != EMPTY:
			continue
		if _fill_cell(board, current_cell, current_location[0], current_location[1]):
			solved_locations += 1
			for direction in Util.directions.DirectionsTable:
				neighbour_location = Util.directions.Move(current_location, direction)
				if Util.directions.Get(board, neighbour_location)[OBJECT] == EMPTY:
					queue.append(neighbour_location)
	return solved_locations

def _calculate_result(board):
	total = 0
	for i, line in enumerate(board):
		for j, col in enumerate(line):
			if col[OBJECT] != WALL and col[OBJECT] != EMPTY:
				total += (i + (j - 1) * 1000) * PrintTimes[col[OBJECT]]
	return total

def silver(input_lines):
	board = _initialize_table(input_lines)
	while True:
		solved_locations = 0
		for i, line in enumerate(board):
			for j, col in enumerate(line):
				if col[OBJECT] == EMPTY and _fill_cell(board, col, i, j):
					solved_locations += 1
		if solved_locations == 0:
			break
	# for i, line in enumerate(board):
	# 	for j, col in enumerate(line):
	# 		if col[OBJECT] == EMPTY:
	# 			_bfs_fill(board, i, j)

	return _calculate_result(board)

def gold(input_lines):
	board = _initialize_table(input_lines)
	while True:
		solved_locations = 0
		for i, line in enumerate(board):
			for j, col in enumerate(line):
				if col[OBJECT] == EMPTY and _fill_cell(board, col, i, j):
					solved_locations += 1
		if solved_locations == 0:
			break

	while True:
		solved_locations = 0
		for i, line in enumerate(board):
			for j, col in enumerate(line):
				if col[OBJECT] == EMPTY and len(col[FORCED_POSITIONS]) + len(col[DENIED_POSITIONS]) >= 2 and _explore_cell(board, col, i, j):
					solved_locations += 1
					_bfs_fill(board, i, j)
		if solved_locations == 0:
			break

	return _calculate_result(board)
