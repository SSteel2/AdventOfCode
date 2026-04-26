import math

class Matrix:
	'''Class for performing linear algebra calculations with matrixes. Matrix itself represents a system of linear equations.
	
	Indices are in order (line, column).
	Originally, this is intended for integer numbers, not floats.
	'''
	def __init__(self, line_count, column_count):
		self.matrix = [[0 for _ in range(column_count)] for _ in range(line_count)]
		self.line_count = line_count
		self.column_count = column_count

	def __getitem__(self, key):
		'''Gets element from the matrix, key must be a 2 value (line, column) int tuple.'''
		return self.matrix[key[0]][key[1]]

	def __setitem__(self, key, value):
		'''Sets element to the matrix, key must be a 2 value (line, column) int tuple.'''
		self.matrix[key[0]][key[1]] = value

	def Subtract(self, minuend_line_index, subtrahend_line_index, subtrahend_line_multiplier):
		'''Subtracts subtrahend line time multiplier from minuend line.

		First and second parameters are swapped during refactoring
		'''
		for i in range(self.column_count):
			self.matrix[minuend_line_index][i] -= self.matrix[subtrahend_line_index][i] * subtrahend_line_multiplier

	def Multiply(self, line_index, multiplier):
		'''Multiplies given line by multiplier.'''
		for i in range(self.column_count):
			self.matrix[line_index][i] *= multiplier

	def Divide(self, line_index, divisor):
		'''Divides given line by divisor.

		Note that integers are expected.'''
		for i in range(len(self.matrix[line_index])):
			self.matrix[line_index][i] //= divisor

	def MakeZero(self, subtrahend_line_index, target_line, target_column):
		'''Performs necessary subtraction to get 0 in specified cell.

		All operations are integer based.'''
		if self.matrix[target_line][target_column] % self.matrix[subtrahend_line_index][target_column] == 0:
			self.Subtract(target_line, subtrahend_line_index, self.matrix[target_line][target_column] // self.matrix[subtrahend_line_index][target_column])
		else:
			least_common_multiplier = math.lcm(abs(self.matrix[target_line][target_column]), abs(self.matrix[subtrahend_line_index][target_column]))
			multiplier_target = least_common_multiplier // self.matrix[target_line][target_column]
			multiplier_subtrahend = least_common_multiplier // self.matrix[subtrahend_line_index][target_column]
			self.Multiply(target_line, multiplier_target)
			self.Multiply(subtrahend_line_index, multiplier_subtrahend)
			self.Subtract(target_line, subtrahend_line_index, self.matrix[target_line][target_column] // self.matrix[subtrahend_line_index][target_column])
			self.Divide(subtrahend_line_index, multiplier_subtrahend)

	def SimplifyLine(self, line, divisor):
		'''Divides all columns in line by divisor if result is an integer.'''
		if all(cell % divisor == 0 for cell in self.matrix[line]):
			self.Divide(line, divisor)

	def Simplify(self):
		'''Simplifies matrix by finding gcd in each line and using it as a divisor.'''
		for line in range(self.line_count):
			divisor = 1
			non_zero_elements = [i for i in self.matrix[line] if i != 0]
			if all(i < 0 for i in non_zero_elements):
				divisor = -1
			if len(non_zero_elements) > 0:
				current_gcd = abs(non_zero_elements[0])
				for element in non_zero_elements[1:]:
					current_gcd = math.gcd(current_gcd, abs(element))
					if current_gcd == 1:
						break
				divisor *= current_gcd
			self.Divide(line, divisor)

	def IsSolved(self):
		'''Checks if the matrix[][:-1] contains only a single "1" per line/column.'''
		lines = [0 for _ in range(self.line_count)]
		columns = [0 for _ in range(self.column_count - 1)]
		for i, line in enumerate(self.matrix):
			for j, col in enumerate(line[:-1]):
				if col == 1:
					lines[i] += 1
					columns[j] += 1
				elif col != 0:
					return False
		return all(i in [0, 1] for i in lines) and all(i in [0, 1] for i in columns)


if __name__ == '__main__':
	matrix = Matrix(2, 3)
	print('Initialize test:', matrix[0, 1] == 0)
	matrix[0, 0] = 10
	matrix[0, 1] = 0
	matrix[0, 2] = 30
	matrix[1, 0] = 0
	matrix[1, 1] = 20
	matrix[1, 2] = 20
	print('__setitem__ test:', matrix[1, 2] == 20)
	print('__getitem__ negative index test:', matrix[0, -1] == 30)
	matrix.Subtract(0, 1, 2)
	print('Subtract test:', matrix[0, 0] == 10, matrix[0, 1] == -40, matrix[0, 2] == -10, matrix[1, 0] == 0, matrix[1, 1] == 20, matrix[1, 2] == 20)
	matrix.Multiply(1, 3)
	print('Multiply test:', matrix[0, 0] == 10, matrix[0, 1] == -40, matrix[0, 2] == -10, matrix[1, 0] == 0, matrix[1, 1] == 60, matrix[1, 2] == 60)
	matrix.Divide(1, 2)
	print('Multiply test:', matrix[0, 0] == 10, matrix[0, 1] == -40, matrix[0, 2] == -10, matrix[1, 0] == 0, matrix[1, 1] == 30, matrix[1, 2] == 30)
	matrix.SimplifyLine(1, 10)
	print('SimplifyLine test:', matrix[0, 0] == 10, matrix[0, 1] == -40, matrix[0, 2] == -10, matrix[1, 0] == 0, matrix[1, 1] == 3, matrix[1, 2] == 3)
	matrix.SimplifyLine(1, 10)
	print('SimplifyLine (no operation) test:', matrix[0, 0] == 10, matrix[0, 1] == -40, matrix[0, 2] == -10, matrix[1, 0] == 0, matrix[1, 1] == 3, matrix[1, 2] == 3)
	matrix.Simplify()
	print('Simplify test:', matrix[0, 0] == 1, matrix[0, 1] == -4, matrix[0, 2] == -1, matrix[1, 0] == 0, matrix[1, 1] == 1, matrix[1, 2] == 1)

	matrix2 = Matrix(2, 3)
	matrix2[0, 0] = 2
	matrix2[0, 1] = 10
	matrix2[0, 2] = 30
	matrix2[1, 0] = 3
	matrix2[1, 1] = 20
	matrix2[1, 2] = 20
	print('IsSolved (negative) test:', matrix2.IsSolved() == False)
	matrix2.MakeZero(0, 1, 0)
	print('MakeZero (1, 0) test:', matrix2[0, 0] == 2, matrix2[0, 1] == 10, matrix2[0, 2] == 30, matrix2[1, 0] == 0, matrix2[1, 1] == 10, matrix2[1, 2] == -50)
	matrix2.MakeZero(1, 0, 1)
	print('MakeZero (0, 1) test:', matrix2[0, 0] == 2, matrix2[0, 1] == 0, matrix2[0, 2] == 80, matrix2[1, 0] == 0, matrix2[1, 1] == 10, matrix2[1, 2] == -50)
	print('IsSolved test:', matrix2.IsSolved() == True)
