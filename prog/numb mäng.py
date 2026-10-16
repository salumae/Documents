number = input('Sisesta üks täis arv: ')
if number.isdigit():
    number = int(number)
    result = number + number + 1
    result = result + 9
    result = result / 2
    result = result - (number + number + 1)
    print(round(result))
else:
    print('ÄRA LOLLITA! Pane number tainas')
