
grammar = [
    ("S'", ["E"]),
    ("E", ["E", "+", "T"]),
    ("E", ["T"]),
    ("T", ["T", "*", "F"]),
    ("T", ["F"]),
    ("F", ["(", "E", ")"]),
    ("F", ["id"])
]

nonterms = {lhs for lhs, rhs in grammar}
terms = {sym for lhs, rhs in grammar for sym in rhs if sym not in nonterms}
terms.add('$')

def closure(items):
    result = set(items)
    changed = True
    while changed:
        changed = False
        for p, dot in list(result):
            lhs, rhs = grammar[p]
            if dot < len(rhs) and rhs[dot] in nonterms:
                symbol = rhs[dot]
                for i, (a, b) in enumerate(grammar):
                    if a == symbol and (i, 0) not in result:
                        result.add((i, 0))
                        changed = True
    return frozenset(result)

def goto(items, symbol):
    moved = {(p, dot + 1) for p, dot in items
             if dot < len(grammar[p][1]) and grammar[p][1][dot] == symbol}
    return closure(moved) if moved else frozenset()

first = {t: {t} for t in terms}
for n in nonterms:
    first[n] = set()

changed = True
while changed:
    changed = False
    for lhs, rhs in grammar:
        before = len(first[lhs])
        first[lhs] |= first[rhs[0]]
        changed |= len(first[lhs]) != before

follow = {n: set() for n in nonterms}
follow["S'"].add('$')

changed = True
while changed:
    changed = False
    for lhs, rhs in grammar:
        for i, symbol in enumerate(rhs):
            if symbol in nonterms:
                before = len(follow[symbol])
                if i + 1 < len(rhs):
                    next_symbol = rhs[i + 1]
                    follow[symbol] |= first[next_symbol]
                else:
                    follow[symbol] |= follow[lhs]
                changed |= len(follow[symbol]) != before

states = [closure({(0, 0)})]
transitions = {}
symbols = sorted(nonterms | terms)
i = 0
while i < len(states):
    for symbol in symbols:
        target = goto(states[i], symbol)
        if target:
            if target not in states:
                states.append(target)
            transitions[(i, symbol)] = states.index(target)
    i += 1

action = {}
gotos = {}
conflict = False

def put_action(key, value):
    global conflict
    if key in action and action[key] != value:
        conflict = True
    action[key] = value

for i, state in enumerate(states):
    for p, dot in state:
        lhs, rhs = grammar[p]
        if dot < len(rhs):
            symbol = rhs[dot]
            target = transitions[(i, symbol)]
            if symbol in terms:
                put_action((i, symbol), ("shift", target))
            else:
                gotos[(i, symbol)] = target
        elif lhs == "S'":
            put_action((i, '$'), ("accept",))
        else:
            for symbol in follow[lhs]:
                put_action((i, symbol), ("reduce", p))

def main():
    if conflict:
        print("Grammar is not SLR(1): parsing table conflict")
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
