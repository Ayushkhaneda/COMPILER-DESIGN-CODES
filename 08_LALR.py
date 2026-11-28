
grammar = [
    ("S'", ["E"]),
    ("E", ["E", "+", "T"]),
    ("E", ["T"]),
    ("T", ["T", "*", "F"]),
    ("T", ["F"]),
    ("F", ["(", "E", ")"]),
    ("F", ["id"])
]

N = {lhs for lhs, rhs in grammar}
T = {x for lhs, rhs in grammar for x in rhs if x not in N}
T.add('$')

first = {x: {x} for x in T}
for x in N:
    first[x] = set()

changed = True
while changed:
    changed = False
    for lhs, rhs in grammar:
        before = len(first[lhs])
        first[lhs] |= first[rhs[0]]
        changed |= len(first[lhs]) != before

def first_sequence(sequence):
    if not sequence:
        return set()
    return first[sequence[0]]

def closure(items):
    items = set(items)
    changed = True
    while changed:
        changed = False
        for p, dot, lookahead in list(items):
            lhs, rhs = grammar[p]
            if dot < len(rhs):
                symbol = rhs[dot]
                if symbol in N:
                    lookaheads = first_sequence(rhs[dot + 1:] + [lookahead])
                    for i, (a, b) in enumerate(grammar):
                        if a == symbol:
                            for la in lookaheads:
                                item = (i, 0, la)
                                if item not in items:
                                    items.add(item)
                                    changed = True
    return frozenset(items)

def goto(items, symbol):
    moved = {
        (p, dot + 1, la)
        for p, dot, la in items
        if dot < len(grammar[p][1]) and grammar[p][1][dot] == symbol
    }
    return closure(moved) if moved else frozenset()

states = [closure({(0, 0, '$')})]
transitions = {}
symbols = sorted(N | T)
i = 0
while i < len(states):
    for symbol in symbols:
        target = goto(states[i], symbol)
        if target:
            if target not in states:
                states.append(target)
            transitions[(i, symbol)] = states.index(target)
    i += 1

if "LALR" == "LALR":
    cores = []
    for state in states:
        core = frozenset((p, dot) for p, dot, la in state)
        if core not in cores:
            cores.append(core)

    old_to_new = []
    merged_states = []
    for core in cores:
        merged = set()
        for state in states:
            if frozenset((p, dot) for p, dot, la in state) == core:
                merged.update(state)
        merged_states.append(frozenset(merged))

    for state in states:
        core = frozenset((p, dot) for p, dot, la in state)
        old_to_new.append(cores.index(core))

    merged_transitions = {}
    for (old_state, symbol), old_target in transitions.items():
        key = (old_to_new[old_state], symbol)
        target = old_to_new[old_target]
        if key in merged_transitions and merged_transitions[key] != target:
            raise RuntimeError("Inconsistent LALR transition")
        merged_transitions[key] = target

    states = merged_states
    transitions = merged_transitions

action = {}
gotos = {}
conflict = False

def put_action(key, value):
    global conflict
    if key in action and action[key] != value:
        conflict = True
    action[key] = value

for i, state in enumerate(states):
    for p, dot, lookahead in state:
        lhs, rhs = grammar[p]
        if dot < len(rhs):
            symbol = rhs[dot]
            target = transitions[(i, symbol)]
            if symbol in T:
                put_action((i, symbol), ("shift", target))
            else:
                gotos[(i, symbol)] = target
        elif lhs == "S'":
            put_action((i, '$'), ("accept",))
        else:
            put_action((i, lookahead), ("reduce", p))

def main():
    if conflict:
        print("Parsing table conflict: grammar is not LALR(1)")
        return

    tokens = input("Enter expression (example: id + id * id): ").split() + ['$']
    stack = [0]
    position = 0

    while True:
        state = stack[-1]
        token = tokens[position]
        move = action.get((state, token))

        if move is None:
            print("String Rejected")
            return

        if move[0] == "shift":
            stack.extend([token, move[1]])
            position += 1
        elif move[0] == "reduce":
            p = move[1]
            lhs, rhs = grammar[p]
            if rhs:
                del stack[-2 * len(rhs):]
            target = gotos.get((stack[-1], lhs))
            if target is None:
                print("String Rejected")
                return
            stack.extend([lhs, target])
        else:
            print("String Accepted")
            return

if __name__ == "__main__":
    main()
