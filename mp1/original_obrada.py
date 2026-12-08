# ORIGINAL (sa slajda 17, lekcija 2) - čuva se samo radi poređenja, NE koristi se.
# Problem: jedna klasa radi 4 posla (čitanje, računanje, snimanje, slanje),
# direktno zavisi od datoteke i print-a, pa se ne može testirati bez diska.
class UpravljanjeRezervacijama:
    def __init__(self, putanja):
        self.putanja = putanja

    def ucitaj(self):
        return [l.strip().split(",") for l in open(self.putanja)]  # noqa: E741, SIM115

    def izracunaj_iznos(self, r):
        return int(r[1]) * float(r[2])

    def sacuvaj_izvjestaj(self, iznosi):
        open("izvjestaj.txt", "w").write(str(iznosi))  # noqa: SIM115

    def posalji_mail(self, iznosi):
        print("Poslato:", sum(iznosi))
