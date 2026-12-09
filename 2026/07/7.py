import Util.input
import Util.directions

def getInput(filename):
	return Util.input.LoadInput(Util.input.GetInputFile(__file__, filename))

def _parse(input_lines):
	instructions = []
	for line in input_lines:
		parts = line.split(' ')
		if parts[2] == 'between':
			instructions.append({'node': parts[0], 'operation': 'between', 'A': parts[3], 'B': parts[5]})
		elif parts[2] == 'at':
			instructions.append({'node': parts[0], 'operation': 'at', 'location': tuple(int(i) for i in parts[3].split(','))})
		else:
			instructions.append({'node': parts[0], 'operation': 'from', 'position': tuple(int(i) for i in parts[2].split(',')), 'dependency': parts[4]})
	return instructions

def _straightforward_cases(instruction, locations):
	if instruction['operation'] == 'at':
		locations[instruction['node']] = instruction['location']
	elif instruction['operation'] == 'from' and instruction['dependency'] in locations:
		locations[instruction['node']] = Util.directions.MoveCustom(locations[instruction['dependency']], instruction['position'])
	elif instruction['operation'] == 'between' and instruction['A'] in locations and instruction['B'] in locations:
		locations[instruction['node']] = ((locations[instruction['A']][0] + locations[instruction['B']][0]) // 2, (locations[instruction['A']][1] + locations[instruction['B']][1]) // 2)
	else:
		return False
	return True

def _solve_locations(instructions):
	locations = {}
	while True:
		locations_found = 0
		for instruction in instructions:
			if instruction['node'] in locations:
				continue
			if _straightforward_cases(instruction, locations):
				locations_found += 1
		if locations_found == 0:
			break
	return locations

def _solve_locations_gold(instructions, locations):
	while True:
		locations_found = 0
		for instruction in instructions:
			# iteruoju per kruva nodes, kur jau nebereikia... optimize
			if instruction['node'] not in locations:
				if _straightforward_cases(instruction, locations):
					locations_found += 1
				elif instruction['operation'] == 'between':
					if instruction['A'] in locations and instruction['B'] not in locations:
						relatedNode = _get_relevant_instructions(instructions, instruction['node'])
						for i in relatedNode:
							if i['operation'] == 'between' and i != instruction:
								if i['node'] == instruction['node'] and i['B'] == instruction['B'] and i['A'] not in locations:
									locations[i['A']] = locations[instruction['A']]
									locations_found += 1
								if i['node'] == instruction['node'] and i['A'] == instruction['B'] and i['B'] not in locations:
									locations[i['B']] = locations[instruction['A']]
									locations_found += 1
					elif instruction['A'] not in locations and instruction['B'] in locations:
						relatedNode = _get_relevant_instructions(instructions, instruction['node'])
						for i in relatedNode:
							if i['operation'] == 'between' and i != instruction:
								if i['node'] == instruction['node'] and i['A'] == instruction['A'] and i['B'] not in locations:
									locations[i['B']] = locations[instruction['B']]
									locations_found += 1
								if i['node'] == instruction['node'] and i['B'] == instruction['A'] and i['A'] not in locations:
									locations[i['A']] = locations[instruction['B']]
									locations_found += 1
			else:
				if instruction['operation'] == 'from' and instruction['dependency'] not in locations:
					locations[instruction['dependency']] = Util.directions.MoveMultipleCustom(locations[instruction['node']], instruction['position'], -1)
					locations_found += 1
				elif instruction['operation'] == 'between':
					if instruction['A'] not in locations and instruction['B'] in locations:
						coordinate_X = locations[instruction['node']][0] * 2 - locations[instruction['B']][0]
						coordinate_Y = locations[instruction['node']][1] * 2 - locations[instruction['B']][1]
						locations[instruction['A']] = (coordinate_X, coordinate_Y)
						locations_found += 1
					elif instruction['A'] in locations and instruction['B'] not in locations:
						coordinate_X = locations[instruction['node']][0] * 2 - locations[instruction['A']][0]
						coordinate_Y = locations[instruction['node']][1] * 2 - locations[instruction['A']][1]
						locations[instruction['B']] = (coordinate_X, coordinate_Y)
						locations_found += 1
					elif instruction['A'] not in locations and instruction['B'] not in locations:
						relatedA = _get_relevant_instructions(instructions, instruction['A'])
						relatedB = _get_relevant_instructions(instructions, instruction['B'])
						for i in relatedA:
							if i['operation'] == 'between' and i != instruction:
								if i['A'] == instruction['A'] and i['B'] == instruction['B'] or i['A'] == instruction['B'] and i['B'] == instruction['A']:
									if i['node'] not in locations:
										locations[i['node']] = locations[instruction['node']]
										locations_found += 1
						for i in relatedA:
							if i['operation'] == 'from':
								distanceA = i['position']
								nodeI = i['node']
								if i['node'] == instruction['A']:
									distanceA = (-distanceA[0], -distanceA[1])
									nodeI = i['dependency']
								for j in relatedB:
									if j['operation'] == 'from':
										distanceB = j['position']
										nodeJ = j['node']
										if j['node'] == instruction['B']:
											distanceB = (-distanceB[0], -distanceB[1])
											nodeJ = j['dependency']
										if distanceA == distanceB:
											relatedI = _get_relevant_instructions(instructions, nodeI)
											for k in relatedI:
												if k['operation'] == 'between' and k['node'] not in locations:
													if (k['A'] == nodeI and k['B'] == nodeJ) or (k['A'] == nodeJ and k['B'] == nodeI):
														locations[k['node']] = Util.directions.MoveCustom(locations[instruction['node']], distanceA)
														locations_found += 1
		if locations_found == 0:
			break
	return locations

def silver(input_lines):
	instructions = _parse(input_lines)
	locations = _solve_locations(instructions)
	return f"{locations['SHOVEL'][0]},{locations['SHOVEL'][1]}"

def _get_relevant_instructions(instructions, node):
	relevant_instrcutions = []
	for instruction in instructions:
		if instruction['operation'] == 'from' and (instruction['node'] == node or instruction['dependency'] == node):
			relevant_instrcutions.append(instruction)
		if instruction['operation'] == 'between' and (instruction['node'] == node or instruction['A'] == node or instruction['B'] == node):
			relevant_instrcutions.append(instruction)
	return relevant_instrcutions

def gold(input_lines):
	instructions = _parse(input_lines)
	locations = _solve_locations_gold(instructions, {})
	return f"{locations['X'][0]},{locations['X'][1]}"