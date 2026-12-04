sihtkoht = input("Kuhu sa minna soovid? (töö, trenn, pood): ").lower()
transport = input("Millega lähed? (ratas, buss, auto): ").lower()
ajad = {
    "töö": 40,
    "trenn": 30,
    "pood": 20
}
if sihtkoht not in ajad:
    print("Sellist sihtkohta ei ole!")
elif transport not in ["ratas", "buss", "auto"]:
    print("Sellist transpordivahendit ei ole!")
else:
    aeg = ajad[sihtkoht]
    if transport == "buss":
        aeg = aeg * 1.5
    elif transport == "ratas":
        aeg = aeg * 2.5
print("Sa jõuad kohale", aeg, "minutiga.")
