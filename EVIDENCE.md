# Evidence

This file records reproducible verification for the DocSearch Lite submission.

Evidence must contain real command output captured from the final repository. Do not replace pending sections with claims before the corresponding feature is implemented and tested.


## Repository and compose validation

Command:

~~~text
docker compose config
~~~

Result:

~~~text
Valid Docker Compose configuration.
~~~

## Test run

Command:

~~~text
make test
~~~

Output:

~~~text
Pending: paste the real output after running the test suite in the final project state.
~~~

## Offline evidence

Add the command and output showing that the service and tests work without runtime internet access. Dependency installation during image build is allowed by the assignment; application runtime must not call external services.

