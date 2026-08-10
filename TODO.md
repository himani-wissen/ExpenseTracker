# Expense Tracker Project Checklist

## Budget Feature Completion

- [x] Config fix: SECRET_KEY default length >= 32 chars (app can start)
- [x] Backend: Add `send_email()` helper (plain email) to `email_service.py`
- [x] Backend: Add over-budget alert methods to `budget_service.py`
- [x] Backend: Add `schedule_budget_alert_job()` to `scheduler_service.py`
- [x] Backend: Register budget-alert job in app `lifespan` in `main.py`
- [ ] Frontend: Add "Budgets" panel to `index.html`
- [ ] Frontend: Add budget load/render/create logic to `app.js`
- [ ] Frontend: Add budget progress bar + warning styles to `styles.css`
- [ ] Tests: Add budget status + over-budget alert tests
- [ ] Verify: Run pytest and confirm green
