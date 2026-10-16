#variant 1
'''
kaal = float(input('Sisesta oma kaal kilogrammides: '))
pikkus = float(input('Sisesta oma pikkus sentimeetrites: '))
print('Sinu kehamassiindeks on:', round(kaal / (pikkus / 100) ** 2, 2))''
'''
#variant 2
'''
print('Sinu kehamassiindeks on:' + str(round(float(input('Sisesta oma kaal kilogrammides: ')) / (float(input('Sisesta oma pikkus sentimeetrites: ')) / 100) ** 2, 2)))
'''
#variant 3
print('Sinu kehamassiindeks on ' + str(round(float(input('Sisesta oma kaal (kg): ')) /(float(input('Sisesta oma pikkus (cm): ')) / 100) ** 2, 1)))