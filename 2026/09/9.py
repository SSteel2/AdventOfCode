import Util.input
import Util.directions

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

def _fill_cell(board, cell, position_i, position_j):
	# print(f'_fill_cell ({position_i}, {position_j})  <----------------------')
	for direction in Util.directions.DirectionsTable:
		neighbour_location = Util.directions.Move((position_i, position_j), direction)
		neighbour = Util.directions.Get(board, neighbour_location)
		# print(direction, neighbour)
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
	# print('self:', cell)
	if len(cell[FORCED_POSITIONS]) == 2:
		cell[OBJECT] = DirectionNumberMap[cell[FORCED_POSITIONS][0]] + DirectionNumberMap[cell[FORCED_POSITIONS][1]]
		cell[DIRECTIONS] = cell[FORCED_POSITIONS]
		# print('self filled:', cell)
		return True
	elif len(cell[DENIED_POSITIONS]) == 2:
		cell[OBJECT] = OppositesMap[DirectionNumberMap[cell[DENIED_POSITIONS][0]] + DirectionNumberMap[cell[DENIED_POSITIONS][1]]]
		if cell[OBJECT] == LEFT_RIGHT:
			cell[DIRECTIONS] = ['L', 'R']
		elif cell[OBJECT] == UP_DOWN:
			cell[DIRECTIONS] = ['U', 'D']
		else:
			cell[DIRECTIONS] = [Util.directions.Inverse(i) for i in cell[DENIED_POSITIONS]]
		# print('self filled:', cell)
		return True
	return False

def _calculate_result(board):
	total = 0
	for i, line in enumerate(board):
		for j, col in enumerate(line):
			if col[OBJECT] != WALL and col[OBJECT] != EMPTY:
				total += (i + (j - 1) * 1000) * PrintTimes[col[OBJECT]]
	return total

def silver(input_lines):
	board = _initialize_table(input_lines)
	# Util.directions.PrintTable(board, lambda x: NumberSymbolMap[x[OBJECT]])
	# print('+')
	while True:
		solved_locations = 0
		for i, line in enumerate(board):
			for j, col in enumerate(line):
				if col[OBJECT] == EMPTY and _fill_cell(board, col, i, j):
					solved_locations += 1
		print(solved_locations)
		# Util.directions.PrintTable(board, lambda x: NumberSymbolMap[x[OBJECT]])
		if solved_locations == 0:
			break

	Util.directions.PrintTable(board, lambda x: NumberSymbolMap[x[OBJECT]])
	# print("0, 1: ", board[1][2])
	return _calculate_result(board)

def gold(input_lines):
	pass
