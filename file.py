file = open('visit.csv', encoding='UTF-8')

for row in file:
    print(row)

file.closed()
