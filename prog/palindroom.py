text = input(str('Sisesta lause:'))
print(text + ' on ' if text == text[::-1] else 'ei ole'+ 'palindroom')
