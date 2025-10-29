Address Book API 

Minimal API to store addresses with latitude/longitude and fetch addresses within a distance of a given coordinate.
Auto-docs available at /docs.


Project structure
Address_Book/
├─ main.py
├─ requirements.txt
├─ README.md
└─ .gitignore


Install & Run (exact commands)
1) Clone or download
# if you are cloning your own repo, it will look like:
git clone https://github.com/divyanayak1999/address-book-api.git
cd Address_Book 

2) Create virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# source .venv/bin/activate

3) Install deps
pip install -r requirements.txt

4) Start the server
uvicorn main:app --reload

Swagger UI: http://127.0.0.1:8000/docs


A SQLite database file addresses.db is created automatically.

API Quick Test (cURL)
1. Create:

curl -X POST http://127.0.0.1:8000/addresses \
  -H "Content-Type: application/json" \
  -d '{"name":"Home","city":"Bengaluru","latitude":12.9716,"longitude":77.5946}'

List:

curl http://127.0.0.1:8000/addresses

Get by id:

curl http://127.0.0.1:8000/addresses/1


2. Update:
curl -X PUT http://127.0.0.1:8000/addresses/1 \
  -H "Content-Type: application/json" \
  -d '{"city":"Bengaluru Urban"}'

3. Delete:
curl -X DELETE http://127.0.0.1:8000/addresses/1

Find near (within 5 km):
curl "http://127.0.0.1:8000/addresses/near?lat=12.9719&lon=77.5937&radius_km=5"

Notes
- Latitude validated to [-90, 90], longitude to [-180, 180].
- Haversine distance used for “nearby” search.
