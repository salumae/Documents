
file = open('visits.csv', encoding='UTF-8')

visits ={}
for row in file:
    pair = row.strip('\ufeff').split(';')
    visits[pair[0].strip()] = int(pair[1].strip())


file.close()

print(visits)