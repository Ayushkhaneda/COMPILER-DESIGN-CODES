
def precedence(operator):
    return {'+': 1, '*': 2}.get(operator, 0)

def parse(tokens):
    values = []
    operators = []
    expecting_operand = True

    for token in tokens:
        if token == 'id':
            if not expecting_operand:
                return False
            values.append('id')
            expecting_operand = False

        elif token in ('+', '*'):
            if expecting_operand:
                return False

            while operators and precedence(operators[-1]) >= precedence(token):
                if len(values) < 2:
                    return False
                operators.pop()
                values.pop()
                values.pop()
                values.append('id')

            operators.append(token)
            expecting_operand = True
        else:
            return False

    if expecting_operand:
        return False

    while operators:
        if len(values) < 2:
            return False
        operators.pop()
        values.pop()
        values.pop()
        values.append('id')

    return len(values) == 1

tokens = input("Enter expression (example: id + id * id): ").split()
print("String Accepted" if parse(tokens) else "String Rejected")
