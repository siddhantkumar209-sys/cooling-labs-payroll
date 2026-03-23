# Payroll & Labour Management SaaS PRD

## Original Problem Statement
Build a production-ready internal Payroll & Labour Management System for an HVAC/MEP construction company. The product later evolved into a multi-tenant SaaS platform with company onboarding, isolated company data, subscription billing, and supervisor-facing WhatsApp attendance intake.

## Current Product Scope
- Multi-tenant SaaS payroll platform
- Company signup and admin login
- Company dashboard with subscription/trial visibility
- Employee, site, attendance, OT/advance, salary structure, payroll, and reports modules
- WhatsApp attendance operations UI
- Billing UI present, but live Razorpay checkout depends on user-provided credentials

## Architecture
- Frontend: React + Tailwind + Shadcn UI
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL
- Auth: JWT
- Integrations: Razorpay (billing), Twilio/WhatsApp (attendance webhook)

## Implemented So Far

### Core Product
- Employee master, attendance, sites, OT/advance, salary structure, and payroll flows
- Payroll calculation improvements including HalfDay, Leave, PF, and ESI logic
- Multi-tenant company model with SaaS onboarding

### SaaS UX and Auth
- Company signup creates company + admin and returns authenticated session
- Login redirects to `/company-dashboard`
- Company dashboard now shows:
  - company name
  - current plan
  - subscription status
  - trial banner / expiry state
  - employee usage vs limit
  - renewal/billing summary

### WhatsApp Attendance UI
- Dedicated WhatsApp page with:
  - integration status card
  - webhook URL copy action
  - supervisor mapping / rollout section
  - recent activity / DUMMY preview logs
  - message format examples
  - parser test panel
  - command reference

### Reports & Excel Export
- Reports page now supports three live Excel exports:
  - Employee Master Report
  - Attendance Report
  - Payroll Summary
- Exports now download real `.xlsx` files from backend APIs using live database data
- Attendance and Payroll reports use selected month/year from the Reports page
- Frontend export flow now includes loading states, blob download handling, and success/error toasts
- Sidebar identity card now shows actual logged-in user full name, email, company name, and role for clearer company context

### Multi-Tenant Isolation Fixes
- Fixed signup blocker caused by legacy global unique trade-name index
- Added company-aware filtering for key APIs used in dashboard and payroll flows
- Added company validation for employee, attendance, OT/advance, salary structure, payroll access paths
- Verified isolation across dashboard stats, employees, sites, attendance, OT/advance, and payroll

## Verified Status (Current Fork)
- Signup: WORKING
- Login redirect to `/company-dashboard`: WORKING
- Company dashboard UI + isolated stats: WORKING
- WhatsApp Attendance UI: WORKING
- Payroll page + company-isolated payroll data: WORKING
- Reports page + Excel exports: WORKING
- Razorpay checkout: NOT LIVE IN PREVIEW (credentials not configured; user asked to skip for now)
- Twilio/WhatsApp live messaging: NOT LIVE IN PREVIEW (UI available; preview logs are DUMMY / operator-facing)

## Testing Completed
- Self-tested with curl for signup, login, subscription status, dashboard stats, payroll isolation
- Preview smoke-tested with browser screenshots for company dashboard and WhatsApp page
- Testing agent report: `/app/test_reports/iteration_3.json`
- Testing agent report: `/app/test_reports/iteration_4.json`
- Result: auth, dashboard, WhatsApp UI, payroll, and tenant isolation passed
- Result: reports/export flow passed with real downloads, valid workbook structure, and identity label verification

## Prioritized Backlog

### P0
- Add real Razorpay credentials and enable live billing checkout in preview

### P1
- Add plan upgrade prompts when employee limits are reached
- Improve payroll workflow UX for empty-state onboarding inside fresh tenants

### P2
- Add automated WhatsApp/SMS attendance reminders to supervisors
- Refactor `backend/server.py` into modular routers

## Notes for Next Agent
- User explicitly asked to skip Razorpay for now; do not block general usability on payments
- WhatsApp page currently uses DUMMY / preview logs in UI only
- Keep company isolation as a strict P0 rule for all future endpoints