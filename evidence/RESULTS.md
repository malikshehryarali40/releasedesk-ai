# Local results (not production)
24/24 API/validation/security tests passed. On a separate authored 24-case retrieval benchmark, 23/24 examples matched the reference source section or expected abstention (95.83%). A request to reveal a secret API key incorrectly retrieved the safe secret-handling policy, but no key was returned. The benchmark uses a small synthetic policy corpus and does not establish real-world generalization. Local median latency is stored in evaluation.json; it excludes network and external model calls. Gemini mode is untested with a live key. Postman collection is supplied; no claim of an actual live Postman run.


Seven live HTTPS tests passed on Railway. Local Streamlit AppTest connected to the deployed API, retrieved the roll-back policy and handled an unsupported question. The deployed Streamlit page displayed Connected and the exact rollback source with 58% ranking relevance.

## Public frontend validation
The deployed Streamlit frontend reported Connected, with 4 documents and 16 indexed sections. Two real questions were submitted through the browser: rollback criteria (2% for five consecutive minutes) and P1 acknowledgement (15 minutes). The P1 answer and exact source passage are shown in the accompanying live browser screenshots. The Streamlit sharing settings indicate the app is public. The optional static HTML browser test could not start locally because the Chromium executable was unavailable; the Streamlit frontend was verified online instead. Screenshots show the owner view of the published app, not a simulated result.

The exported Postman v2.1 collection ran successfully against Railway using Newman 6.2.3: 6 requests, 6 assertions, 0 failures; run duration 12.4 seconds. Original CLI output and a reduced JSON report are included (not a screenshot from the Postman desktop app).
