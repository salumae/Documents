name = input('Sisesta toote nimi: ').lower()
product = ''
price = 0
if name == 'maasikas': product = name ; price = 5
elif name == 'vaarikas': product = name; price = 20
else: product = 'tundmatu'
print(product.capitalize() + ' maksab ' + str(price) + ' eurot' if product !='' else 'Toode on tundmatu' if product == 'tundmatu' else 'Meil ei ole seda toodet')
           