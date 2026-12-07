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
uvicorn main:app --reload         # API dokumentacija: http://localhost:8000/docs

# klientinė dalis (React + Ant Design), kitame terminale
cd frontend
npm install                       # vieną kartą
npm run dev                       # http://localhost:5173
```

Prisijungus gaunamas raktas (token). Swagger puslapyje paspauskite **Authorize** ir įklijuokite jį, kad galėtumėte kviesti endpointus, kuriems reikia prisijungimo.
