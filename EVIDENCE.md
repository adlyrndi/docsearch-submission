# Evidence

This file records reproducible verification for the DocSearch Lite submission.

## Test run

Command:

~~~text
python -m pytest -ra
~~~

Local output:

~~~text
48 passed, 1 warning in 0.25s
~~~

The warning is a Starlette deprecation warning from the test client. The test command exits successfully.

## Docker Compose validation

Command:

~~~text
docker compose config
~~~

Result:

~~~text
Valid Docker Compose configuration.
~~~

## Endpoint evidence

Run the service with `make run`, then capture real output for each endpoint.

### POST /ingest

~~~bash
curl -X POST http://localhost:8000/ingest \
  -H 'Content-Type: application/json' \
  -d '{"path":"."}'
~~~

Expected response shape:

~~~json
{
  "documents_indexed": 5,
  "chunks_indexed": 15,
  "skipped": []
}
~~~

Captured local response:

~~~json
{"documents_indexed":5,"chunks_indexed":15,"skipped":[]}
~~~

### GET /search

~~~bash
curl 'http://localhost:8000/search?q=offline%20search&k=5'
~~~

Captured local response:

~~~json
{
  "query": "offline search",
  "results": [
    {
      "chunk_id": "67ff5c8f7310c5e8223c81eeda9048ee87c726a272f731ea474a81b473d914be:0000",
      "document_id": "67ff5c8f7310c5e8223c81eeda9048ee87c726a272f731ea474a81b473d914be",
      "file_name": "offline-first.txt",
      "snippet": "# Offline First Search",
      "score": 5.87260297,
      "char_start": 0,
      "char_end": 22
    }
  ]
}
~~~

### GET /documents/{id}

Captured local response using the `document_id` returned by `/search`:

~~~json
{
  "id": "67ff5c8f7310c5e8223c81eeda9048ee87c726a272f731ea474a81b473d914be",
  "file_name": "offline-first.txt",
  "size_bytes": 301,
  "char_count": 301,
  "chunk_count": 3
}
~~~

### GET /health

~~~bash
curl http://localhost:8000/health
~~~

Captured local response:

~~~json
{"status":"ok","documents":5,"chunks":15}
~~~

### Error response

~~~bash
curl -i 'http://localhost:8000/search?q=!!!'
~~~

Captured local response:

~~~json
{"error":{"code":"EMPTY_QUERY","message":"Query must contain at least one searchable token."}}
~~~

## Screenshot evidence

Capture these screenshots locally after starting the Docker service:

- `evidence/01-tests-passed.png` — terminal showing the test result.
- `evidence/02-swagger-docs.png` — Swagger UI at `/docs`.
- `evidence/03-search-result.png` — successful ingest/search response.

Screenshots are supporting evidence; the commands and outputs above remain the reproducible source of truth.

## Offline evidence

Docker runtime evidence should be captured locally before submission with the Docker daemon running. Dependency installation during image build is allowed by the assignment; application runtime must not call external services.

## Final review

- [ ] Output is rerun from the final commit.
- [ ] Test output is real and reproducible.
- [ ] Every required endpoint has an example request and response.
- [ ] At least one error response is included.
- [ ] No secrets or personal data appear in the evidence.
