# ndb-eauction

Elektroninių aukcionų sistema, kuriama Nereliacinių duomenų bazių kursui.
Naudojamos duomenų bazės: MongoDB (pagrindiniai duomenys), Redis (sesijos, podėlis, užraktai), ClickHouse (analitika).

## Paleidimas

```bash
docker compose up -d              # paleidžia MongoDB, Redis ir ClickHouse

cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python seed.py                    # vieną kartą, sukuria kategorijas
python seed_demo.py               # nebūtina: ištrina duomenis ir sukuria demo duomenis raportams
uvicorn main:app --reload         # API dokumentacija: http://localhost:8000/docs

# klientinė dalis (React + Ant Design), kitame terminale
cd frontend
npm install                       # vieną kartą
npm run dev                       # http://localhost:5173
```

Po `seed_demo.py` galima prisijungti kaip `user1@demo.lt` ... `user25@demo.lt`, slaptažodis `demo123`.

Prisijungus gaunamas raktas (token). Swagger puslapyje paspauskite **Authorize** ir įklijuokite jį, kad galėtumėte kviesti endpointus, kuriems reikia prisijungimo.
