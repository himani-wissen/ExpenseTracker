# Implementation Todo

## 1. Exceptions
- [x] Add `InvalidAmountException` and `InvalidDateRangeException` to `app/exceptions/__init__.py`

## 2. Config
- [x] Add scheduler/email config settings to `app/core/config.py`

## 3. Report service
- [x] Add date-range/category filtering and monthly period support to `app/services/report_service.py`

## 4. Scheduler service
- [x] Harden `app/services/scheduler_service.py` (period support, logging, bounding options)

## 5. Report router
- [x] Create `app/api/routers/report.py` (summary, csv, email, schedule endpoints)

## 6. App lifecycle
- [x] Wire scheduler startup/shutdown in `app/main.py` lifespan + register report router

## 7. Tests
- [x] Add tests for report API, invalid amount/date exceptions, scheduler

## 8. Docs
- [x] Update README with new endpoints and scheduler config

## 9. Email error handling
- [x] Add `EmailSendingException` (502) and wrap SMTP failures gracefully
- [x] UI: uniform report buttons + clean report panel styling

## 10. Frontend backend sync (final delivery)
- [x] Rewrite `app/static/app.js` to persist categories & transactions via the backend API
- [x] `loadCategories()` fetches `/categories` and seeds default categories via POST
- [x] `loadData()` fetches `/transactions?limit=500` and maps API responses to the UI
- [x] Transaction form submit → `POST /transactions` (category_uuid, amount, transaction_date, description)
- [x] Delete transaction → `DELETE /transactions/{uuid}`
- [x] Add category → `POST /categories`; delete category → `DELETE /categories/{uuid}`
- [x] Category <select> uses backend `uuid`; report summary/csv/email/schedule call `/reports/*`
- [x] Proper async initialization on login and page load
