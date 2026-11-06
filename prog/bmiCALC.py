#variant 1

kaal = float(input('Sisesta oma kaal kilogrammides: '))
pikkus = float(input('Sisesta oma pikkus sentimeetrites: '))
bmi = kaal / (pikkus / 100) ** 2
print('Sinu kehamassiindeks on:', round(bmi, 2))
if bmi < 16:
    print('Tõsine alakaal, söö kohe!')
elif bmi <= bmi < 19:
      print('Alakaal')
elif 19 <= bmi < 25:
    print('Normaalkaal')
elif 25 <= bmi < 30:
    print('Ülekaal')
elif 30 <= bmi < 35:
    print('Rasvumine')
elif 35 <= bmi < 40:
    print('Tugev rasvumine')
elif 40 <= bmi:
    print('Tervisele ohtlik rasvumine')
#variant 2
'''
print('Sinu kehamassiindeks on:' + str(round(float(input('Sisesta oma kaal kilogrammides: ')) / (float(input('Sisesta oma pikkus sentimeetrites: ')) / 100) ** 2, 2)))
'''
#variant 3
'''
print('Sinu kehamassiindeks on ' + str(round(float(input('Sisesta oma kaal (kg): ')) /(float(input('Sisesta oma pikkus (cm): ')) / 100) ** 2, 1)))
'''