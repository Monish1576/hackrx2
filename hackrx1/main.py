# main.py
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import hashlib
import json
import json.decoder

from extractor import extract_atomic_clauses
from quantum_store import QuantumStore
from decoder import decode_query
from rule_engine import RuleEngine
from proof_validator import ProofValidator

app = FastAPI()
document_cache = {}  # Note: Use Redis or database for persistent caching in production

@app.post("/hackrx/run")
async def process(
    request: str = Form(...),
    file: UploadFile = File(...)
):
    try:
        request_data = json.loads(request)
        questions = request_data["questions"]
    except json.decoder.JSONDecodeError:
        return JSONResponse(status_code=400, content={"error": "Invalid JSON in 'request' field."})

    file_bytes = await file.read()
    file_hash = hashlib.sha256(file_bytes).hexdigest()

    if file_hash not in document_cache:
        clauses = extract_atomic_clauses(file_bytes)
        document_cache[file_hash] = {
            "store": QuantumStore(clauses),
            "clauses": clauses
        }

    results = []
    for q in questions:
        params = decode_query(q)
        clauses = document_cache[file_hash]["store"].retrieve(q)
        decision = RuleEngine().execute(params, clauses)
        proof = ProofValidator().validate(decision, file_bytes)
        decision["proof"] = proof
        results.append(decision)

    return {"answers": results}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
