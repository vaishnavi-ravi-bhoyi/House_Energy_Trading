# Four-House Energy Exchange
React dashboard and FastAPI service for four household energy readings. The service uses canonical JSON and SHA-256, AES-256-GCM encryption, RSA-OAEP/SHA-256 data-key wrapping, RSA-PSS/SHA-256 response signatures verified by the browser, and deterministic surplus-to-deficit energy matching.

## Install (PowerShell)
Requires Python 3.10+, Node.js 18+, npm.
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m backend.scripts.generate_keys
npm install
```
The API creates keys automatically at startup if absent. Keep `.env` and `backend/keys/private_key.pem` out of version control.

## Run
Terminal 1: `uvicorn backend.app.main:app --reload`
Terminal 2: `npm run dev`, then open http://localhost:5173
Tests: `pytest -q` and `npm test`; frontend production build: `npm run build`.

## HTTPS
Local Vite and Uvicorn use HTTP by default; localhost HTTP is not HTTPS. For local TLS, install and trust a development certificate (for example, with `mkcert localhost 127.0.0.1 ::1`), then set `$env:LOCAL_TLS_KEY` and `$env:LOCAL_TLS_CERT` to its key and certificate paths before `npm run dev`. Start the API with `uvicorn backend.app.main:app --ssl-keyfile <key-path> --ssl-certfile <cert-path>`. Open the HTTPS Vite URL shown in its output. When the page is HTTPS, the frontend defaults to the same HTTPS origin; set `VITE_API_URL` to a different HTTPS API origin if needed. In production, terminate TLS at trusted ingress, serve both UI and API over HTTPS, and set `VITE_API_URL` to the HTTPS API URL at build time. TLS protects data in transit only when actually configured.

## API
- `GET /api/health`: health status.
- `GET /api/public-key`: public signature verification key.
- `POST /api/submissions`: JSON `{"houses":{"A":{"used":10,"generated":12},"B":...,"C":...,"D":...}}`. Exactly A-D and finite, non-negative values are required. Response includes each house, totals, proposed transfers, remaining balances, trading summary, SHA-256 digest and signature. Interactive docs: `/docs`.

Example A(10,12), B(8,4), C(5,5), D(7,9): totals 30 used, 30 generated, net 0 kWh; house nets +2, -4, 0, +2 kWh.

Trading matches sellers and buyers in A-to-D house order, transferring the smaller of the seller's remaining surplus and buyer's remaining deficit until one side is exhausted. The response includes every transfer, each house's remaining balance, total surplus and deficit, matched energy, and any unmatched amounts.

## Security workflow and limits
Sorted compact JSON makes the SHA-256 digest deterministic; hashing is not encryption. Each submission gets a fresh random 256-bit AES key and 96-bit nonce. AES-GCM authenticates its ciphertext; RSA-OAEP wraps that key. The backend stores the encrypted submission in an interface-backed in-memory repository, decrypts and rehashes it before calculation. RSA-PSS signs canonical response JSON, which the browser verifies with the public key. Private keys stay on the backend. The in-memory repository loses data on restart. Production requires durable protected storage and managed secrets. Since the browser obtains the verification key from the API, pin or securely distribute the trusted public key in production to prevent key substitution.
