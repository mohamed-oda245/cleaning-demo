# A messy orders file, cleaned

[![checks](https://github.com/mohamed-oda245/cleaning-demo/actions/workflows/checks.yml/badge.svg)](https://github.com/mohamed-oda245/cleaning-demo/actions/workflows/checks.yml)

One page, in Egyptian Arabic, that takes a deliberately broken orders file and shows the same file after cleaning. Every intermediate file is committed, so the before and after can be checked rather than taken on trust.

## What it does

- `data/orders_raw.csv` is the input: repeated customers, dates written several ways, orders with no date, and orders pointing at customer ids that are not in the customer list.
- `data/customers_raw.csv` is the customer list those ids should match.
- `data/orders_clean.csv` is the result.
- `data/ambiguous_dates.csv` lists the rows where a date could be read two ways, and which reading was used.
- `data/orphan_orders.csv` is every order whose customer is missing from the list. They are set aside, not deleted.
- `data/change_log.csv` is one line per change, so the page can show its own work.
- `index.html` walks through it.

## What is invented

All of the data. The customers, orders and dates were written for this demo. No client file and no real customer data is in this repo.

## What it is not

- A demo, not a product and not delivered work for anyone.
- There is no cleaning script here. The output files were produced once and committed, so this shows the result of a cleaning pass, not a tool that repeats it.
- No cleaning script means nothing here can be re-run. What is checked instead is that the files agree with each other: `tests/test_cleaning.py` (23 checks) recomputes the counts in `change_log.csv` from the data, checks the orphan and ambiguous lists against the raw file, and runs on every push in GitHub Actions.
- It does not accept a file you upload. It shows this one file only.

Live page: https://mohamed-oda245.github.io/cleaning-demo/
