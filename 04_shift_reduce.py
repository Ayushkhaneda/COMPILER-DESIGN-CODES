
def reduce_stack(stack):
    changed = True
    while changed:
        changed = False

        if stack and stack[-1] == 'id':
            stack[-1] = 'E'
            print("Reduce E -> id")
            changed = True

        elif len(stack) >= 3 and stack[-3:] in (
            ['E', '+', 'E'], ['E', '*', 'E']
        ):
            operator = stack[-2]
            del stack[-3:]
            stack.append('E')
            print("Reduce E -> E", operator, "E")
            changed = True

def main():
    tokens = input("Enter expression (example: id + id): ").split()
    stack = []

    if not tokens:
        print("String Rejected")
        return

    for token in tokens:
        if token not in ('id', '+', '*'):
            print("String Rejected")
            return
        if token in ('+', '*') and (not stack or stack[-1] != 'E'):
            print("String Rejected")
            return
        if token == 'id' and stack and stack[-1] == 'E':
            print("String Rejected")
            return

        stack.append(token)
        print("Shift", token)
        reduce_stack(stack)

    print("String Accepted" if stack == ['E'] else "String Rejected")

if __name__ == "__main__":
    main()
