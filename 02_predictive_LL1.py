
def E():
    T()
    E1()

def E1():
    if pos[0] < len(tokens) and tokens[pos[0]] == '+':
        pos[0] += 1
        T()
        E1()

def T():
    if pos[0] < len(tokens) and tokens[pos[0]] == 'id':
        pos[0] += 1
    else:
        raise ValueError("Invalid expression")

tokens = input("Enter expression (example: id + id): ").split()
pos = [0]

try:
    E()
    print("String Accepted" if pos[0] == len(tokens) else "String Rejected")
except ValueError:
    print("String Rejected")
