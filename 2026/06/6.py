import Util.input
import Util.directions
import math

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _parse(input_lines):
	connections = {}
	for line in input_lines:
		left, right = line.split('-')
		start_node = int(left)
		end_nodes = [int(i) for i in right.split(',')]
		if start_node not in connections:
			connections[start_node] = []
		for node in end_nodes:
			if node not in connections[start_node]:
				connections[start_node].append(node)
			if node not in connections:
				connections[node] = []
			if start_node not in connections[node]:
				connections[node].append(start_node)
	return connections

def _fill_side(last_id, connections, used, board, edge_length, sides, accessor):
	for i in range(1, edge_length - 1):
		for neighbour in connections[last_id]:
			if neighbour not in used and neighbour in sides:
				Util.directions.Set(board, accessor(i), neighbour)
				used.add(neighbour)
				last_id = neighbour
				break

def _fill_corner(last_id, connections, used, board, edge_length, corners, position):
	for neighbour in connections[last_id]:
		if neighbour not in used and neighbour in corners:
			Util.directions.Set(board, position, neighbour)
			used.add(neighbour)
			last_id = neighbour
			break


def _fill_board(connections, edge_length):
	board = [[-1 for i in range(edge_length)] for j in range(edge_length)]
	corners = [k for k, v in connections.items() if len(v) == 2]
	sides = {k for k, v in connections.items() if len(v) == 3}
	used = set()

	# Pick corner at random
	board[0][0] = corners[0]
	used.add(board[0][0])
	_fill_side(board[0][0], connections, used, board, edge_length, sides, lambda i: (0, i))
	_fill_corner(board[0][edge_length - 2], connections, used, board, edge_length, corners, (0, edge_length - 1))
	_fill_side(board[0][0], connections, used, board, edge_length, sides, lambda i: (i, 0))
	_fill_corner(board[edge_length - 2][0], connections, used, board, edge_length, corners, (edge_length - 1, 0))
	_fill_side(board[edge_length - 1][0], connections, used, board, edge_length, sides, lambda i: (edge_length - 1, i))
	_fill_side(board[0][edge_length - 1], connections, used, board, edge_length, sides, lambda i: (i, edge_length - 1))
	_fill_corner(board[edge_length - 2][edge_length - 1], connections, used, board, edge_length, corners, (edge_length - 1, edge_length - 1))

	# Fill middle
	for i in range(1, edge_length - 1):
		for j in range(1, edge_length - 1):
			common_neighbours = set(connections[board[i - 1][j]]).intersection(set(connections[board[i][j - 1]]))
			for neighbour in common_neighbours:
				if neighbour not in used:
					used.add(neighbour)
					board[i][j] = neighbour
					break
	return board

def silver(input_lines):
	connections = _parse(input_lines)
	edge_length = int(math.sqrt(len(connections)))
	board = _fill_board(connections, edge_length)
	return board[edge_length // 2][edge_length // 2]

def _get_location(board, id):
	for i, line in enumerate(board):
		for j, col in enumerate(line):
			if col == id:
				return (i, j)
	return None

def gold(input_lines):
	connections = _parse(input_lines)
	edge_length = int(math.sqrt(len(connections)))
	board = _fill_board(connections, edge_length)

	target_1 = (47, 30)
	target_2 = (29, 59)
	target_3 = (56, 35)
	current_1 = _get_location(board, 1)
	current_2 = _get_location(board, 2)
	current_3 = _get_location(board, 3)
	target_vector_1_2 = (target_2[0] - target_1[0], target_2[1] - target_1[1])
	target_vector_1_3 = (target_3[0] - target_1[0], target_3[1] - target_1[1])
	current_vector_1_2 = (current_2[0] - current_1[0], current_2[1] - current_1[1])
	current_vector_1_3 = (current_3[0] - current_1[0], current_3[1] - current_1[1])
	ortagonal_rotations = [
		lambda x, y: (x, y),
		lambda x, y: (-y, x),
		lambda x, y: (-x, -y),
		lambda x, y: (y, -x)]
	correct_rotation_func = None
	for conversion in ortagonal_rotations:
		if conversion(*current_vector_1_2) == target_vector_1_2 and conversion(*current_vector_1_3) == target_vector_1_3:
			correct_rotation_func = conversion
			# lucky me, flipping wasn't required
			break
	current_2026 = _get_location(board, 2026)
	current_vector_1_2026 = (current_2026[0] - current_1[0], current_2026[1] - current_1[1])
	rotated_current_vector_1_2026 = correct_rotation_func(*current_vector_1_2026)
	translation = (target_1[0] - current_1[0], target_1[1] - current_1[1])
	target_2026 = (target_1[0] + rotated_current_vector_1_2026[0], target_1[1] + rotated_current_vector_1_2026[1])
	return f'{target_2026[0]},{target_2026[1]}'
