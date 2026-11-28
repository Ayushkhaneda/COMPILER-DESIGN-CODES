
def parse(s):
    if not s.startswith('a'):
        return False

    remaining = s[1:]

    if remaining == 'ab':
        return True

    if remaining == 'b':
        return True

    return False

string = input("Enter string (example: ab or aab): ")
print("String Accepted" if parse(string) else "String Rejected")
