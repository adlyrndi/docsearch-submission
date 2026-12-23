# DocSearch Lite

DocSearch Lite is a small offline HTTP service that ingests text documents, chunks them, builds a chunk-level inverted index, and returns BM25-ranked search results.

The project focuses on the required Core scope of the Aether AI Software Engineer take-home assignment. It supports English and Bahasa Indonesia with predictable case and punctuation normalization.

## Requirements

- Docker and Docker Compose
- Git

## Run

Start the service with:

~~~bash
make run
~~~

The service is available at `http://localhost:8000`.

Stop it with:

~~~bash
make stop
~~~

The Docker image includes five bilingual sample documents under `/app/samples`. The service reads `DATA_DIR` from the environment.

## Test

Run the test suite with:

~~~bash
make test
~~~

The tests cover chunking, tokenization, inverted indexing, BM25 ranking, document loading, validation, and the end-to-end API flow.

## API

### Ingest documents

~~~bash
curl -X POST http://localhost:8000/ingest \
  -H 'Content-Type: application/json' \
  -d '{"path":"."}'
~~~

The path is relative to `DATA_DIR`. Only `.txt` files are indexed. Unsupported extensions are reported in `skipped`.

### Search

~~~bash
curl 'http://localhost:8000/search?q=offline%20search&k=5'
~~~

Each result includes the chunk ID, document ID, file name, snippet, BM25 score, and exact source offsets. Offsets are zero-based, start-inclusive, and end-exclusive.

### Retrieve a document

Use a `document_id` returned by search:

~~~bash
curl http://localhost:8000/documents/DOCUMENT_ID
~~~

The response contains document metadata, chunk count, and full source text.

### Health

~~~bash
curl http://localhost:8000/health
~~~

## Design decisions

- **Chunking:** paragraph-aware, with sentence and whitespace fallbacks, an 800-character maximum, and approximately 150 characters of overlap for long paragraphs.
- **Tokenization:** Unicode NFKC normalization, case folding, and punctuation-aware tokenization.
- **Stopwords and stemming:** intentionally omitted from Core. BM25 already downweights common terms, while language-specific stemming would add complexity and correctness risk for bilingual text.
- **Indexing:** chunk-level inverted index mapping each token to chunk IDs and term frequencies.
- **Ranking:** local BM25 with `k1=1.5` and `b=0.75`.
- **Storage:** in-memory for a simple, explainable Core implementation. The index is rebuilt and atomically replaced after ingestion succeeds.
- **Offline behavior:** the application makes no external API, model, telemetry, or internet calls at runtime.

## Limitations

- The in-memory index is lost after restart.
- Only UTF-8 `.txt` documents are supported.
- Search is lexical, not semantic.
- There is no stemming for English or Bahasa Indonesia.
- Ingestion is non-recursive and single-process.

## Project structure

~~~text
app/       application and domain code
tests/     unit and API tests
samples/   bilingual sample documents
Dockerfile reproducible runtime image
Makefile   run and test commands
~~~

## Submission files

- `README.md` - setup and design decisions
- `EVIDENCE.md` - reproducible test and endpoint output
- `AI_USAGE.md` - AI usage disclosure
