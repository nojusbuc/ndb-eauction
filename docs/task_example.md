Įgyvendinti didelės apimties projekta dviejų asmenų komandoje.

Užduotis

Įgyvendinkite didelės apimties sistemą (pavyzdys pateiktas gale).

Sistemai taikomi bendrieji reikalavimai:

Sistema sudaryta iš dviejų komponentų - serverio (angl. backend) ir klientinės (angl. frontend) dalių. Sistemos komponentai bendrauja per programuotojo sąsają (angl. API). Su projektu pateikiama ir API dokumentacija. Su klientine dalimi per daug persistengti nereikia.
Operacinė duomenų bazė - nereliacinė (MongoDB, Apache Cassandra, Neo4J, galima rinktis ir kitas kurse neaptartas reliacines duomenų bazes).
Duomenų modelis turi apimti didelį kiekį esybių, ryšių ir pan. T.y. projekto apimtis turi būti didelė "blogas su komentarais" ar "TODO aplikacija" nėra pakankama. Žiūrėti socialinio tinklo pavyzdį apačioje.
API prieigos taškai (angl. endpoints), kurie atlieka daug užklausų, sudėtingesnius skaičiavimus turi saugoti rezultatus spartinančioje atmintyje (angl. cache) naudojant Redis duomenų bazę.
Jei reikia laikinos saugyklos (tarkime prisijungusių vartotojų sesijoms, pirkinių krepšeliams ir t.t.) ar sinchronizacijos (užraktų ir pan.) patartina naudoti Redis.
Projekto pakeitimai turi būti valdomi Git repozitorijoje.
Sistema turi įgyvendinti bent vieną iš šių reikalavimų:
Kaupti analitinius duomenis, sistemos įvykius ar pan (peržiūras, paspaudimus, vizitus, įvažiavimus, išvažiavimus, pirkimus ir t.t.) ir pateikti pasirinktai sričiai prasmingus raportus. Naudoti galima ClickHouse ar kitą pasirinktą analitinę duomenų bazę.
Turėtį pilno teksto paiešką (ieškoti įrašų, produktų ir pan.). Rekomenduojama naudoti ElasticSearch, OpenSearch ar Apache Solr.
Pavyzdinė užduotis

Žemiau pateiktas pavyzdinis socialinio tinklo sistemos aprašymas. Socialinio tinklo srities rinktis negalima.

Sritis: socialinis tinklas, leidžiantis registruotiems vartotojams susijungti į draugus, grupes, rašyti straipnius tiek savo sienoje tiek grupėse.

Reikalavimai

FR1. Vartotojai gali prisiregistruoti sistemoje, pateikdami savo duomenis (vardą, pavardę, gimimo metus, el. pašto adresą).

FR2. Registruoti vartotojai gali rašyti įrašus.

FR3. Registruoti vartotojai gali "laikinti" įrašus, bet tik 1 kartą.

FR4. Vartotojai gali komentuoti įrašus, jei turi tam teisę. Įrašo autorius gali apriboti kam leidžiama komentuoti: visiems, draugams, draugų draugams, niekam.

FR5. Vartotojai gali kurti ir priklausyti grupėms (kaip nariai, moderatoriai arba savininkai). Grupės autorius gali pakviesti kitus narius. Grupės yra viešos (randamos paieškoje) arba uždaros (paieškoje nerandamos). Norėdamas prisijungti prie grupės vartotojas turi išsiųsti prisijungimo užklausą, grupės savininkas ar kiti paskirti moderatoriai gali prisijungimą patvirtinti. Savininkas gali ištrinti grupę. Moderatorius gali patvirtinti prisijungimo užklausas, pašalinti narius, pašalinti įrašus.

FR6. Sistemoje vartotojai gali tapti draugais, vienai pusei pakvietus, kitai pusei patvirtinus.

FR7. Vartotojai gali ieškoti kitų vartotojų, įrašų ir grupių.

FR8. Kiekvienas vartotojų veiksmas: įrašo skelbimas, komentaras, "palaikinimas", įrašo peržiūra, komentaro išskleidimas, prisijungimas yra kaupiami ir analizuojami siekiant pateikti raportus:

registruoti vartotojai per laikotarpį (dieną, savaitę, mėnesį);
paskelbti įrašai per laikotarpį;
vidutinis draugų kiekis;
vidutinis komentarų skaičius po įrašų sienoje, grupėje ar bendrai;
vidutinis "laikų" skaičiuos po įrašu sienoje, grupėje ar bendrai;
vartotojų aktyvumas (kiek laiko praleidžiama socialiniame tinkle per dieną) pagal požymius: amžių, ar linkęs rašyti įrašus, komentuoti.
FR9. Vartotojai gali atsisiųsti savo duomenų archyvą, jame: visi parašyti įrašai (grupėse ir sienoje), visi parašyti komentarai.

Užduoties atsiskaitymas

Užduotį atsiskaitant paruošti prezentaciją, joje:

Trumpai pristatyti sistemos architektūrą, komponentus, kaip komponentai bendraja tarpusavyje.
Pristatyti duomenų bazių modelis.
Pristatyti API.
Parodyti aplikacijos demo (pasiruošti testinius duomenis ir parodyti 3-4 minučių pagrindinio funckionalumo demonstraciją).
Prezentacija turėtų užtrukti iki 10 minučių, papildomai porą minučių skirsime klausimams.
