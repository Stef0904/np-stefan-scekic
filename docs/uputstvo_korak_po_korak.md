# Uputstvo korak po korak (Windows + VS Code)

## KORAK 1: Provjeri da imaš Python i Git
1. Otvori VS Code.
2. Gore u meniju klikni **Terminal → New Terminal**. Dolje se otvori crni prozor (terminal).
3. Ukucaj i pritisni Enter:
   ```
   python --version
   ```
   Treba da piše `Python 3.12.x` ili veće. Ako piše da komanda ne postoji, probaj `py --version`.
   Ako ni to ne radi, instaliraj Python sa python.org i na prvom ekranu instalacije
   **obavezno označi kvadratić "Add python.exe to PATH"**, pa zatvori i ponovo otvori VS Code.
4. Ukucaj:
   ```
   git --version
   ```
   Treba da piše `git version 2.x`. Ako ne radi, instaliraj Git sa git-scm.com (sve opcije ostavi
   kako jesu, samo klikći Next) i ponovo otvori VS Code.

## KORAK 2: Preuzmi i raspakuj zip
1. U poruci klikni na fajl **np-stefan-scekic.zip** i preuzmi ga. Ide u folder **Preuzimanja (Downloads)**.
2. Otvori Downloads, **desni klik na zip → Extract All... (Izdvoji sve...)**.
3. U polju za putanju obriši sve i upiši: `C:\Users\TVOJE_IME\Documents`
   (TVOJE_IME je ime tvog naloga na računaru) → klikni **Extract**.
4. Sad imaš folder `Documents\np-stefan-scekic`. Uđi u njega i provjeri da **direktno unutra**
   vidiš: `dz1`, `mp1`, `tests`, `data`, `README.md`, `pyproject.toml`.
   Ako vidiš samo još jedan folder `np-stefan-scekic`, onda koristi taj unutrašnji.

Ako si već ranije raspakovao stari zip: raspakuj novi na isto mjesto i kad Windows pita,
izaberi **Replace the files in the destination (Zamijeni fajlove)**.

## KORAK 3: Otvori projekat u VS Code
1. U VS Code: **File → Open Folder...**
2. Nađi `Documents\np-stefan-scekic`, klikni ga jednom i klikni **Select Folder**.
3. Ako iskoči pitanje "Do you trust the authors of the files in this folder?" klikni **Yes, I trust the authors**.
4. Lijevo treba da vidiš listu fajlova (dz1, mp1, tests...).
5. Otvori terminal: **Terminal → New Terminal**. Na kraju reda u terminalu treba da piše
   nešto kao `PS C:\Users\...\Documents\np-stefan-scekic>`. To znači da si u pravom folderu.

## KORAK 4: Napravi i uključi virtuelno okruženje (.venv)
Ovo radiš **samo prvi put**:
```
python -m venv .venv
```
(Ako `python` ne radi, piši `py -m venv .venv`.) Sačekaj par sekundi, lijevo se pojavi folder `.venv`.

Ovo radiš **svaki put kad otvoriš novi terminal**:
```
.venv\Scripts\activate
```
Uspjelo je ako red u terminalu sad počinje sa **(.venv)**.

Ako izađe crvena greška sa "running scripts is disabled on this system", ukucaj:
```
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```
ukucaj `Y` i Enter, pa ponovo `.venv\Scripts\activate`.

Dodatno (preporuka): pritisni **Ctrl+Shift+P**, ukucaj `Python: Select Interpreter`, Enter, i
izaberi onaj koji u imenu ima `.venv`. Tada VS Code zna koji Python koristiš.

## KORAK 5: Instaliraj alate (pytest, ruff, mypy)
Sa **(.venv)** na početku reda:
```
pip install -r requirements-dev.txt
```
Čeka se do minut. Na kraju treba da piše `Successfully installed ...`.

## KORAK 6: Pokreni testove i provjere
```
pytest
```
Na kraju mora pisati zelenim: **30 passed**.
```
ruff check .
```
Mora pisati: **All checks passed!**
```
mypy mp1 dz1
```
Mora pisati: **Success: no issues found**.

## KORAK 7: Pokreni programe
Domaći 1:
```
python dz1/prosjecna_cijena.py data/rezervacije.csv
```
Ispis: `Prosječna cijena noćenja: 72.00 EUR`

Mini projekat 1:
```
python -m mp1.main
```
Ispis:
```
Ana: 240.00 EUR
Marko: 325.00 EUR
Ivana: 240.00 EUR
UKUPNO: 805.00 EUR
Prosječna cijena noćenja: 80.50 EUR
Skupa noćenja: Ana, Marko, Ivana
```
Lijevo se pojavi i fajl `izvjestaj.txt` sa istim tekstom.

## KORAK 8: Napravi repozitorijum na GitHub-u (samo prvi put)
1. U pretraživaču otvori **github.com** i prijavi se (nalog Stef0904).
2. Gore desno klikni **+** → **New repository**.
3. **Repository name:** `np-stefan-scekic`
4. Izaberi **Public** (da profesor može da ga otvori).
5. **NE označavaj** "Add a README file", ni .gitignore, ni license.
6. Klikni zeleno dugme **Create repository**. Stranicu ostavi otvorenu.

## KORAK 9: Pošalji kod na GitHub (prvi put)
U VS Code terminalu, red po red:
```
git config --global user.name "Stefan Scekic"
git config --global user.email "EMAIL_SA_KOJIM_SI_NA_GITHUBU"
```
(ova dva reda samo jednom na ovom računaru)
```
git init
git add .
git commit -m "feat: dz1 i mini projekat 1"
git branch -M main
git remote add origin https://github.com/Stef0904/np-stefan-scekic.git
git push -u origin main
```
Kod `git push` prvi put iskoči prozor za prijavu: klikni **Sign in with your browser**,
u pretraživaču klikni **Authorize git-ecosystem / Authorize**. Vrati se u VS Code, push se završi.

Upozorenja tipa `LF will be replaced by CRLF` su normalna, ignoriši ih.

Provjera: osvježi stranicu repozitorijuma na GitHub-u (F5). Treba da vidiš fajlove i README.
Link `https://github.com/Stef0904/np-stefan-scekic` šalješ profesoru.

## KORAK 10: Kasnije, kad dodamo novi mini projekat
Raspakuješ novi zip preko starog (Replace), pa:
```
.venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
git add .
git commit -m "feat: mini projekat 2"
git push
```

## Česte greške
| Greška | Rješenje |
|---|---|
| `python is not recognized` | Koristi `py` umjesto `python`, ili reinstaliraj Python uz "Add to PATH" |
| `No module named pytest` / `ruff is not recognized` | Nisi aktivirao `.venv` (nema `(.venv)` na početku reda). Ukucaj `.venv\Scripts\activate` |
| `ModuleNotFoundError: No module named 'mp1'` | Nisi u glavnom folderu. Zatvori terminal, provjeri da si otvorio folder `np-stefan-scekic` u kojem su odmah `mp1` i `tests` |
| `remote origin already exists` | Već si povezao repo, preskoči taj red |
| `failed to push ... rejected` | Na GitHub-u si označio README pri kreiranju. Ukucaj `git pull origin main --allow-unrelated-histories --no-edit`, pa opet `git push` |
| `Author identity unknown` | Nisi uradio dva `git config` reda iz Koraka 9 |
