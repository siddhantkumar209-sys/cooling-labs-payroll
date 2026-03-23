# WhatsApp Attendance Integration Guide

## Overview
Supervisors can mark attendance, OT, and advances via WhatsApp using simple text commands.

## Message Formats

### 1. Attendance
```
ATT <EmpID> <Status> <SiteCode> [Date]
```

**Status Options:** Present, HalfDay, Leave, Absent, WO, Holiday

**Examples:**
- `ATT EMP001 Present SITE1` - Mark present today
- `ATT EMP001 HalfDay SITE1` - Mark half day today
- `ATT EMP001 Leave SITE1 2026-03-23` - Mark leave for specific date

### 2. Overtime (OT)
```
OT <EmpID> <Hours> <SiteCode> [Date]
```

**Examples:**
- `OT EMP001 4.5 SITE1` - Record 4.5 hours OT today
- `OT EMP001 8 SITE1 2026-03-23` - Record 8 hours OT for specific date

### 3. Advance Payment
```
ADV <EmpID> <Amount> <SiteCode> [Date]
```

**Examples:**
- `ADV EMP001 500 SITE1` - Record ₹500 advance today
- `ADV EMP001 1000 SITE1 2026-03-23` - Record ₹1000 advance for specific date

## Response Messages

### Success
- ✅ Attendance marked: John Doe - Present, Site: Mumbai Site, Date: 2026-03-23
- ✅ OT recorded: Employee: EMP001, Hours: 4.5, Site: Mumbai Site
- ✅ Advance recorded: Employee: EMP001, Amount: ₹500, Site: Mumbai Site

### Errors
- ❌ Invalid format. Use: ATT <EmpID> <Status> <Site>
- ❌ Site 'SITE1' not found
- ❌ Employee 'EMP001' not found
- ❌ No supervisor account found

## Setup Requirements

### 1. Twilio WhatsApp Configuration
Set environment variables:
```bash
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
```

### 2. Webhook URL
Configure in Twilio Console:
```
https://your-domain.com/api/whatsapp/webhook
```

### 3. Supervisor Registration
- Supervisor must have an account with role="Supervisor"
- Phone number validation (future enhancement)

## Features

### Data Validation
- ✅ Checks if employee exists in company
- ✅ Validates site code
- ✅ Prevents duplicate attendance entries
- ✅ Validates supervisor permissions
- ✅ Company-level data isolation

### Audit Trail
- All WhatsApp entries are tracked with:
  - Supervisor who made the entry
  - Timestamp of entry
  - Source identifier (WhatsApp)

### Integration with Existing System
- WhatsApp attendance flows into same database tables
- No changes to payroll calculation
- Works alongside web-based attendance entry
- Supervisor can use both web and WhatsApp

## Benefits

1. **Mobile Convenience** - Supervisors at construction sites don't need laptops
2. **Quick Entry** - Mark attendance for entire team in seconds
3. **No App Required** - Works with regular WhatsApp
4. **Instant Confirmation** - Get success/error feedback immediately
5. **Works Offline** - Messages queue when offline, process when online

## Limitations

1. No bulk attendance in single message (future enhancement)
2. Supervisor identification by phone number not yet implemented
3. Cannot edit/delete entries via WhatsApp (must use web)
4. Date format must be YYYY-MM-DD

## Future Enhancements

1. Bulk attendance: `BULK Present SITE1 EMP001,EMP002,EMP003`
2. Supervisor authentication via phone number
3. Query commands: `STATUS EMP001` to check attendance
4. Daily summary: `SUMMARY SITE1 2026-03-23`
5. Edit/delete via WhatsApp
