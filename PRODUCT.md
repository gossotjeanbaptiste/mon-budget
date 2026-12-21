# Product

## Platform

web (local)

## Stack
Python + Flask, openpyxl for the Excel workbook. Frontend: Jinja templates and a Tailwind stylesheet generated once into `static/app.css`, no build step at run time and no CDN, so the app works offline. Launched by `Lancer Mon budget.bat`.

## Users
The author: a student on Windows who tracks a personal yearly budget in an Excel workbook (one file per year) and wants to add and correct operations faster than in Excel.

## Product Purpose
Read and edit the yearly financial plan without opening Excel: see balances per account and per month, add an expense, income or transfer, fix or delete an operation. Success = an operation added in a few seconds, and the workbook still opens and computes correctly in Excel afterwards.

## Capabilities and Constraints
- Works on the user's own `Plan Financier Janvier decembre AAAA.xlsx`; by default the current year's plan, found next to the app or in its parent folder. Another file can be opened from the "Fichier" page.
- Accounts: Compte courant, Livret jeune, Livret A.
- Before every write, a copy goes to `sauvegardes/` (the last 20 kept). A write is refused if the operation changed since the page was loaded, or if the file is open in Excel.
- Local only: listens on 127.0.0.1, CSRF token on every form, no network traffic.

## Brand Commitments
Name: Mon budget (provisional). Interface language: French.

## Evidence on Hand
No users other than the author; do not invent any.

## Product Principles
1. Never lose data: back up before writing, refuse rather than overwrite.
2. Excel stays the source of truth: formulas and validations are kept intact.
3. Nothing leaves the machine.
