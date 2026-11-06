
ruum = input("Mis tüüpi ruumiga on tegemist (toitlustus, kaubandus, teenindus, sport, üritus)? ").strip().lower()
suurus = float(input("Kui suur ruum on (m2)? "))
teenindajatearv = int(input("Mitu teenindajat ruumis on? "))

maks_lubatud = 0

if ruum not in ('toitlustus', 'kaubandus', 'teenindus', 'sport', 'üritus'):
    print('Tundmatu ruum.') 
if suurus < 0:
     print('Ruumi suurus ei saa olla negatiivne.')
if teenindajatearv < 0:
    print('Teenindajate arv ei saa olla negatiivne.')


if ruum == "toitlustus":
   
    maks_lubatud = (suurus * 0.5) / 4
elif ruum == "kaubandus":
    maks_lubatud = (suurus * 0.5) / 4
elif ruum == "teenindus":
    
    maks_lubatud = (suurus * 0.25) / 4
elif ruum == "sport":
    maks_lubatud = (suurus * 0.25) / 4
    
    if maks_lubatud > 100:
        maks_lubatud = 100
elif ruum == "üritus":
    maks_lubatud = (suurus * 0.5) / 4

    if maks_lubatud > 200:
        maks_lubatud = 200

print(f"{int(suurus)} m2 ruumi on lubatud maksimaalselt {maks_lubatud - teenindajatearv} inimest juhul kui ruumis on {teenindajatearv} teenindajat.")

