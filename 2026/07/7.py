import Util.input
import Util.directions
from collections import deque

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

def _solve_locations(instructions):
	locations = {}
	while True:
		locations_found = 0
		for instruction in instructions:
			# iteruoju per kruva nodes, kur jau nebereikia... optimize
			if instruction['node'] in locations:
				continue
			elif instruction['operation'] == 'at':
				locations[instruction['node']] = instruction['location']
			elif instruction['operation'] == 'from' and instruction['dependency'] in locations:
				locations[instruction['node']] = Util.directions.MoveCustom(locations[instruction['dependency']], instruction['position'])
			elif instruction['operation'] == 'between' and instruction['A'] in locations and instruction['B'] in locations:
				locations[instruction['node']] = ((locations[instruction['A']][0] + locations[instruction['B']][0]) // 2, (locations[instruction['A']][1] + locations[instruction['B']][1]) // 2)
			else:
				continue
			locations_found += 1
		if locations_found == 0:
			break
	return locations

def _solve_locations_gold(instructions, locations):
	# locations = {}
	while True:
		locations_found = 0
		for instruction in instructions:
			# iteruoju per kruva nodes, kur jau nebereikia... optimize
			if instruction['node'] not in locations:
				if instruction['operation'] == 'at':
					locations[instruction['node']] = instruction['location']
					locations_found += 1		
				elif instruction['operation'] == 'from' and instruction['dependency'] in locations:
					locations[instruction['node']] = Util.directions.MoveCustom(locations[instruction['dependency']], instruction['position'])
					locations_found += 1
				elif instruction['operation'] == 'between' and instruction['A'] in locations and instruction['B'] in locations:
					locations[instruction['node']] = ((locations[instruction['A']][0] + locations[instruction['B']][0]) // 2, (locations[instruction['A']][1] + locations[instruction['B']][1]) // 2)
					locations_found += 1
			else:
				if instruction['operation'] == 'from' and instruction['dependency'] not in locations:
					locations[instruction['dependency']] = Util.directions.MoveMultipleCustom(locations[instruction['node']], instruction['position'], -1)
					locations_found += 1
				elif instruction['operation'] == 'between':
					if instruction['A'] not in locations and instruction['B'] in locations:
						coordinate_X = (locations[instruction['B']][0] - locations[instruction['node']][0]) * 2 + locations[instruction['B']][0]
						coordinate_Y = (locations[instruction['B']][1] - locations[instruction['node']][1]) * 2 + locations[instruction['B']][1]
						locations[instruction['A']] = (coordinate_X, coordinate_Y)
						locations_found += 1
					elif instruction['A'] in locations and instruction['B'] not in locations:
						coordinate_X = (locations[instruction['A']][0] - locations[instruction['node']][0]) * 2 + locations[instruction['A']][0]
						coordinate_Y = (locations[instruction['A']][1] - locations[instruction['node']][1]) * 2 + locations[instruction['A']][1]
						locations[instruction['B']] = (coordinate_X, coordinate_Y)
						locations_found += 1
					elif instruction['A'] not in locations and instruction['B'] not in locations:
						relatedA = _get_relevant_instructions(instructions, instruction['A'])
						relatedB = _get_relevant_instructions(instructions, instruction['B'])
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
		# print(locations_found)
		if locations_found == 0:
			break
	return locations

def silver(input_lines):
	instructions = _parse(input_lines)
	locations = _solve_locations(instructions)
	return f"{locations['SHOVEL'][0]},{locations['SHOVEL'][1]}"

def _apply_alias(instructions, locations, aliases):
	for instruction in instructions:
		if instruction['operation'] == 'from':
			if instruction['node'] in aliases:
				instruction['node'] = aliases[instruction['node']]
			if instruction['dependency'] in aliases:
				instruction['dependency'] = aliases[instruction['dependency']]
		elif instruction['operation'] == 'between':
			if instruction['node'] in aliases:
				instruction['node'] = aliases[instruction['node']]
			if instruction['A'] in aliases:
				instruction['A'] = aliases[instruction['A']]
			if instruction['B'] in aliases:
				instruction['B'] = aliases[instruction['B']]
	for location in list(locations.keys()):
		if location in aliases:
			locations[aliases[location]] = locations[location]

def _add_alias(aliases, nodeA, nodeB, alias_number):
	if nodeA not in aliases and nodeB not in aliases:
		aliases[nodeA] = f'A{alias_number}'
		aliases[nodeB] = f'A{alias_number}'
		return True
	elif nodeA not in aliases and nodeB in aliases:
		aliases[nodeA] = aliases[nodeB]
		return False
	elif nodeA in aliases and nodeB not in aliases:
		aliases[nodeB] = aliases[nodeA]
		return False
	elif aliases[nodeA] != aliases[nodeB]:
		old_alias = aliases[nodeB]
		new_alias = aliases[nodeA]
		for alias_name in aliases:
			if aliases[alias_name] == old_alias:
				aliases[alias_name] = new_alias
		aliases[old_alias] = new_alias

def _debug_print_node_instructions(node_instructions, locations, node):
	print('------------------- ', node, ' -------------------')
	for instruction in node_instructions[node]:
		print(instruction)
		if instruction['operation'] == 'from':
			if instruction['node'] in locations:
				print(instruction['node'], locations[instruction['node']])
			if instruction['dependency'] in locations:
				print(instruction['dependency'], locations[instruction['dependency']])
		elif instruction['operation'] == 'between':
			if instruction['node'] in locations:
				print(instruction['node'], locations[instruction['node']])
			if instruction['A'] in locations:
				print(instruction['A'], locations[instruction['A']])
			if instruction['B'] in locations:
				print(instruction['B'], locations[instruction['B']])

def _get_missing_nodes(instructions, locations):
	nodes = set()
	for instruction in instructions:
		if instruction['operation'] == 'at':
			nodes.add(instruction['node'])
		elif instruction['operation'] == 'from':
			nodes.add(instruction['node'])
			nodes.add(instruction['dependency'])
		elif instruction['operation'] == 'between':
			nodes.add(instruction['node'])
			nodes.add(instruction['A'])
			nodes.add(instruction['B'])
	return sorted(list(nodes.difference(locations.keys())))

def _get_related_nodes(instructions, target):
	related = []
	for instruction in instructions:
		if instruction['operation'] == 'from' and (instruction['node'] == target or instruction['dependency'] == target):
			related.append(instruction['node'])
			related.append(instruction['dependency'])
		elif instruction['operation'] == 'between' and (instruction['node'] == target or instruction['A'] == target or instruction['B'] == target):
			related.append(instruction['node'])
			related.append(instruction['A'])
			related.append(instruction['B'])
	return related

def _get_relevant_instructions(instructions, node):
	relevant_instrcutions = []
	for instruction in instructions:
		if instruction['operation'] == 'from' and (instruction['node'] == node or instruction['dependency'] == node):
			relevant_instrcutions.append(instruction)
		if instruction['operation'] == 'between' and (instruction['node'] == node or instruction['A'] == node or instruction['B'] == node):
			relevant_instrcutions.append(instruction)
	return relevant_instrcutions

def _alias_check_between(instructionA, instructionB):
	all_nodes = set()
	all_nodes.add(instructionA['node'])
	all_nodes.add(instructionA['A'])
	all_nodes.add(instructionA['B'])
	all_nodes.add(instructionB['node'])
	all_nodes.add(instructionB['A'])
	all_nodes.add(instructionB['B'])
	if len(all_nodes) >= 5:
		return None
	if instructionA['node'] == instructionB['node']:
		if instructionA['A'] == instructionB['A']:
			return (instructionA['B'], instructionB['B'])
		elif instructionA['A'] == instructionB['B']:
			return (instructionA['B'], instructionB['A'])
		elif instructionA['B'] == instructionB['A']:
			return (instructionA['A'], instructionB['B'])
		elif instructionA['B'] == instructionB['B']:
			return (instructionA['A'], instructionB['A'])
	else:
		if instructionA['A'] == instructionB['A'] and instructionA['B'] == instructionB['B'] or \
			instructionA['A'] == instructionB['B'] and instructionA['B'] == instructionB['A'] or \
			instructionA['B'] == instructionB['A'] and instructionA['A'] == instructionB['B'] or \
			instructionA['B'] == instructionB['B'] and instructionA['A'] == instructionB['A']:
			return (instructionA['node'], instructionB['node'])
	return None


def gold(input_lines):
	instructions = _parse(input_lines)
	locations = _solve_locations_gold(instructions, {})

	missing_nodes = _get_missing_nodes(instructions, locations)
	node_aliases = {}
	next_unique_number = 1
	for missing_node in missing_nodes:
		relevant_instrcutions = []
		for instruction in instructions:
			if instruction['operation'] == 'from' and (instruction['node'] == missing_node or instruction['dependency'] == missing_node):
				relevant_instrcutions.append(instruction)
		if len(relevant_instrcutions) >= 2:
			positions = set()
			for instruction in relevant_instrcutions:
				positions.add(instruction['position'])
			for position in positions:
				matching_position_instructions = [i for i in relevant_instrcutions if i['position'] == position]
				if len(matching_position_instructions) == 2:
					if matching_position_instructions[0]['node'] == missing_node and matching_position_instructions[1]['node'] == missing_node:
						if _add_alias(node_aliases, matching_position_instructions[0]['dependency'], matching_position_instructions[1]['dependency'], next_unique_number):
							next_unique_number += 1
					elif matching_position_instructions[0]['dependency'] == missing_node and matching_position_instructions[1]['dependency'] == missing_node:
						if _add_alias(node_aliases, matching_position_instructions[0]['node'], matching_position_instructions[1]['node'], next_unique_number):
							next_unique_number += 1

	for missing_node in missing_nodes:
		relevant_instrcutions = []
		for instruction in instructions:
			if instruction['operation'] == 'between' and (instruction['node'] == missing_node or instruction['A'] == missing_node or instruction['B'] == missing_node):
				relevant_instrcutions.append(instruction)
		if len(relevant_instrcutions) == 2:
			alias_nodes = _alias_check_between(relevant_instrcutions[0], relevant_instrcutions[1])
			if alias_nodes is not None:
				if _add_alias(node_aliases, alias_nodes[0], alias_nodes[1], next_unique_number):
					next_unique_number += 1
		elif len(relevant_instrcutions) == 3:
			alias_nodes = _alias_check_between(relevant_instrcutions[0], relevant_instrcutions[1])
			if alias_nodes is not None:
				if _add_alias(node_aliases, alias_nodes[0], alias_nodes[1], next_unique_number):
					next_unique_number += 1
			alias_nodes = _alias_check_between(relevant_instrcutions[0], relevant_instrcutions[2])
			if alias_nodes is not None:
				if _add_alias(node_aliases, alias_nodes[0], alias_nodes[1], next_unique_number):
					next_unique_number += 1
			alias_nodes = _alias_check_between(relevant_instrcutions[1], relevant_instrcutions[2])
			if alias_nodes is not None:
				if _add_alias(node_aliases, alias_nodes[0], alias_nodes[1], next_unique_number):
					next_unique_number += 1

	_apply_alias(instructions, locations, node_aliases)
	locations = _solve_locations_gold(instructions, locations)

	# invert aliases
	for node in node_aliases:
		locations[node] = locations[node_aliases[node]]
	# print(locations)
	# print(locations['X'])
	# print(locations['QDKDV'])
	# print(locations['CQR'])

	for instruction in instructions:
		if instruction['operation'] == 'from' and instruction['node'] in locations and instruction['dependency'] in locations:
			if locations[instruction['node']] != Util.directions.MoveCustom(locations[instruction['dependency']], instruction['position']):
				print('WRONG', instruction)
		elif instruction['operation'] == 'between' and instruction['A'] in locations and instruction['B'] in locations and instruction['node'] in locations:
			if locations[instruction['node']] != ((locations[instruction['A']][0] + locations[instruction['B']][0]) // 2, (locations[instruction['A']][1] + locations[instruction['B']][1]) // 2):
				print('WRONG', instruction)



	# missing_nodes = _get_missing_nodes(instructions, locations)

	# node_instructions = {}
	# for missing_node in missing_nodes:
	# 	relevant_instrcutions = []
	# 	for instruction in instructions:
	# 		if instruction['operation'] == 'from' and (instruction['node'] == missing_node or instruction['dependency'] == missing_node):
	# 			relevant_instrcutions.append(instruction)
	# 		if instruction['operation'] == 'between' and (instruction['node'] == missing_node or instruction['A'] == missing_node or instruction['B'] == missing_node):
	# 			relevant_instrcutions.append(instruction)
	# 	node_instructions[missing_node] = relevant_instrcutions

	# dependencies = {}
	# queue = deque()
	# queue.append(node_aliases['X'])
	# while len(queue) > 0:
	# 	current = queue.popleft()
	# 	if current in dependencies:
	# 		continue
	# 	related = _get_related_nodes(instructions, current)
	# 	dependencies[current] = []
	# 	for node in related:
	# 		if node == current or node in dependencies[current] or node in locations:
	# 			continue
	# 		dependencies[current].append(node)
	# 		queue.append(node)

	# for i in dependencies:
	# 	print(i, dependencies[i])
	# print(locations)

	# _debug_print_node_instructions(node_instructions, locations, 'A65')
	# _debug_print_node_instructions(node_instructions, locations, 'MTF')
	# _debug_print_node_instructions(node_instructions, locations, 'HKK')
	# _debug_print_node_instructions(node_instructions, locations, 'JHH')
	# _debug_print_node_instructions(node_instructions, locations, 'WQG')
	# _debug_print_node_instructions(node_instructions, locations, 'VGJHF')
	# _debug_print_node_instructions(node_instructions, locations, 'WVQVFB')
	# _debug_print_node_instructions(node_instructions, locations, 'SKQPS')
	# _debug_print_node_instructions(node_instructions, locations, 'KTP')

	# _debug_print_node_instructions(node_instructions, locations, 'QHJH')
	# _debug_print_node_instructions(node_instructions, locations, 'NPKDR')
	# _debug_print_node_instructions(node_instructions, locations, 'QDKDV')
	# _debug_print_node_instructions(node_instructions, locations, 'RHHJ')
	# _debug_print_node_instructions(node_instructions, locations, 'DBVQNV')
	# _debug_print_node_instructions(node_instructions, locations, 'RTHJSW')
	# _debug_print_node_instructions(node_instructions, locations, 'RTMWSW')


	# _debug_print_node_instructions(node_instructions, locations, 'A7')

	# for i in node_instructions:
	# 	_debug_print_node_instructions(node_instructions, locations, i)
	# print(locations['A7'])

	# print(len(missing_nodes))
	# print(missing_nodes)
	# print(node_aliases['X'])

	# for i in missing_nodes:
	# 	_debug_print_node_instructions(node_instructions, locations, i)	
	# for i in list(node_instructions.keys())[:10]:
	# 	_debug_print_node_instructions(node_instructions, i)
	# _debug_print_node_instructions(node_instructions, locations, 'X')
	# _debug_print_node_instructions(node_instructions, locations, 'JHH')
	# _debug_print_node_instructions(node_instructions, locations, 'WQG')
	# _debug_print_node_instructions(node_instructions, locations, 'HNJ')
	# _debug_print_node_instructions(node_instructions, locations, 'A20')
	# _debug_print_node_instructions(node_instructions, locations, 'DGJ')
	# _debug_print_node_instructions(node_instructions, locations, 'GWGS')
	# _debug_print_node_instructions(node_instructions, locations, 'A2')
	# _debug_print_node_instructions(node_instructions, locations, 'CDC')

	# print(missing_nodes)
	# print(locations['X'])
