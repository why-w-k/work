a = 0
b = 1
i = 0
while i < 3000:
    next_val = a + b
    a = b
    b = next_val
    i += 1
print(b)