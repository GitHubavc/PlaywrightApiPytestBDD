# Orders API · Python, Playwright and pytest-bdd

This MIT-licensed sample includes both the test framework and a small orders API.
Six BDD cases use real HTTP through Playwright's APIRequestContext. Fifteen
unit cases exercise the HTTP handlers, SQLite, client and evidence code separately.
After installation, the suite needs no external API, credentials or database server.

## Start in PyCharm on macOS

1. Extract the ZIP and open the folder containing pytest.ini with **File → Open**.
2. In the project terminal, run the commands below with Python 3.12 installed.
   If PyCharm already created a 3.12 environment, activate it and skip creation.
3. In **Settings → Python Interpreter**, select the project's .venv/bin/python.
   Choose pytest under **Python Integrated Tools**. Right-click
   tests/step_defs/test_orders.py and run pytest, or use the terminal commands.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest -m smoke --screenshots=always
python -m pytest -n 2 --junitxml=artifacts/junit.xml
```

The smoke test should create one order, verify HTTP 201 and compare the response
with a separate SQLite query. Look under artifacts/ for response.png. The full
run should collect 21 cases. Use a serial run when debugging with breakpoints.

| Goal | Terminal command |
| --- | --- |
| All BDD scenarios | python -m pytest -m regression |
| Invalid quantities and unknown ID | python -m pytest -m negative |
| Run without Chromium | python -m pytest --screenshots=off |
| Unit checks with only pytest installed | python -m pytest tests/unit |
| List generated cases | python -m pytest --collect-only -q |

## Follow one request

Start with [the feature](tests/features/orders.feature).

```gherkin
Scenario: Place an order
  Given I want 2 units of "Coffee"
  When I submit the order
  Then the response status is 201
  And the confirmed order matches my request
  And the order is stored in the database
```

- [Step definitions](tests/step_defs/test_orders.py) bind the wording to Python.
  The Given step returns a payload. The When step returns a response.
  pytest-bdd passes both to later steps using target_fixture.
- [Fixtures](tests/step_defs/conftest.py) start a local server on a free port
  and create a fresh database and HTTP context per scenario. Only the Playwright
  driver is shared within a worker. Teardown disposes the context and stops the server.
- [Service](services/orders.py) owns the endpoints, 10-second timeout and history.
  POST requests are never automatically retried by this code.
- [Helpers](helpers/orders.py) build payloads and check JSON status.
  [Database utilities](utilities/database.py) use parameterized SQL and close connections.
- [Sample API](sample_api/server.py) accepts POST /orders with a nonblank item
  and integer quantity from 1 through 100. GET /orders/{id} reads it back.
  This loopback demo is intended for local testing only.
- [Logger](utilities/logger.py) and [evidence](utilities/evidence.py) write
  api.log and requests.json per scenario. On a test failure, Chromium renders
  the request history to response.png. A failed browser launch leaves JSON and
  a warning in the log. Failures before the service starts may have no evidence.
  Scenario directories are reused. Copy evidence before rerunning if needed.
  Use synthetic data only. Review logged fields before adapting to a real system.

## Try a small change

Add a row with 999 to the invalid quantity Examples table. Run the negative
selection and expect five cases. No Python change is needed. For a new endpoint,
add a service method, describe the behavior in a feature, then bind new wording
in a test module. Keep HTTP details out of feature files.

## Push later to an empty GitHub repository

Create an empty repository without initial files. From the project root run
the following, replacing YOUR_ACCOUNT and YOUR_REPO. Skip git init if already
initialized. Review git status before committing. The ZIP excludes Git history.

```bash
git init -b main
git add .
git status
git commit -m "Add Orders API automation with Playwright and pytest-bdd"
git remote add origin https://github.com/YOUR_ACCOUNT/YOUR_REPO.git
git push -u origin main
```

## Continuous integration and delivery

[GitHub Actions](.github/workflows/api.yml) runs on pushes, pull requests and
manual dispatch when Actions is enabled. Open **Actions → Orders API** to inspect
the result and download api-evidence. A successful push to main also delivers
the tested source as a ZIP. No deployment target or cloud secrets are required.

For [Jenkins](Jenkinsfile), configure a Multibranch Pipeline with the GitHub
Branch Source, Pipeline and JUnit plugins. Select the repository, configure
read credentials if private, use Jenkinsfile at the root and enable a webhook
or periodic branch indexing. Use a dedicated Linux agent labelled linux with
Git, Python 3.12, venv and Chromium system libraries installed. An administrator
can preinstall those libraries with python -m playwright install-deps chromium
in an environment with the pinned Playwright installed. The job cleans its own
workspace, runs two workers, publishes JUnit and archives evidence. Successful
main builds archive the source ZIP. Both systems deliver the suite as an artifact.
