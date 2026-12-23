# AI Usage

This file discloses how AI tools were used during the take-home assignment.

## Tools used

- Codex was used for requirement extraction, PRD drafting, architecture discussion, project scaffolding, test planning, and documentation drafting.

## How AI output was verified

AI generated suggestions are reviewed against the assignment brief and the chosen Core scope. Code is tested locally and through Docker before submission. The final implementation must be understood and explainable line by line during the technical interview.

## Example of correction

The initial project plan included a health endpoint in the first scaffold milestone. I changed the initial scaffold to an empty FastAPI application because the first milestone should only establish the project structure, Docker runtime, test setup, and Git baseline. The health endpoint will be added later as part of the API Core milestone.

I also removed optional evaluation and Stretch implementation from the Core project so the submission stays within the assignment time-box. The Core will focus on ingestion, chunking, tokenization, inverted indexing, BM25 ranking, API behavior, tests, and required documentation.

## Ownership

I am responsible for the final code and documentation. I will review, test, and revise every AI assisted change and will not submit code that I cannot explain or modify during the interview.
