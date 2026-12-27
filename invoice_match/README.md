# Which invoices explain a payment?

A club received 1,000 cents. Its unpaid invoices are 900, 700, 600, 400 and
300 cents. Taking the largest first leaves 100 cents with no match.
Which groups use the fewest invoices?

## Find all the shortest matches

Use a fresh copy of this folder and Python 3.12 or newer. From that folder
on macOS or Linux, run

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

HTTPX sends a POST to FastAPI's `/matches` inside the Python process.
No server or account is needed. Expect

```text
{'minimumInvoices': 2, 'groups': [[2, 5], [3, 4]]}
```

Rows 2 and 5 give 700 + 300. Rows 3 and 4 give 600 + 400.
Using row numbers lets us distinguish equal amounts. Try `[500, 500, 500]`
in a separate copy. How many ways can you make 1,000?

`combinations` tries one invoice, then pairs, and so on. After the first
size that works, every larger group uses more invoices. Even 12 rows can
mean trying 4,095 groups, so the route caps the input at 12.

## Optional exercise · Close the app before the calculation runs

What if you need only the minimum count and want to check it later?
Use the original sample. This exercise uses the SQLite worker in the
Primitive Systems FastAPI demo. It keeps a table of minimum counts for
each amount instead of listing every group. The small sample is quick.
Stopping between commands makes the restart easy to see.

**Already tried saving?** Return to the same folder and environment.
Run `python resume.py check`. Keep the original database and code. If the
report is missing or different, stop and check the folder. Never repeat
setup or the POST to find a receipt.

For a fresh trial, download and review the
[0.0.5 worker wheel](https://github.com/primitivesystemsdev/examples/releases/download/python-worker-fbc17a67/primitive_fastapi_forecast_demo-0.0.5-py3-none-any.whl).
Keep it here. Verify and install it in the same virtual environment.

```sh
wheel=primitive_fastapi_forecast_demo-0.0.5-py3-none-any.whl
printf '%s  %s\n' b98ca667c48d3000dc0000b0ea98b3fd9a1c6f4d82e5fd43765f811a21327ea4 "$wheel" |
  shasum -a 256 -c - &&
  python -m pip install "./$wheel"
```

After successful installation, create a new queue and submit once.

```sh
python -m first_worker.app_jobs init "$PWD/match.sqlite" &&
python resume.py save
```

Expect `202 pending`. The app has already exited. Close the terminal,
reopen this folder, and run

```sh
. .venv/bin/activate
python resume.py check
```

Only for `200 pending` with no other worker running, run the worker once.

```sh
python -m first_worker.app_jobs work "$PWD/match.sqlite"
```

Run `python resume.py check` again. It sends only GET to `/reports/trip`.
The same ID now returns `200 succeeded {'minimumInvoices': 2}`.
Compare that count with the first route. The worker doesn't return row numbers.

Keep this one-job database private. The worker can pick up other owners'
jobs on a shared queue. The example uses a fixed pretend owner for in-process
requests. Never expose it as a service.
