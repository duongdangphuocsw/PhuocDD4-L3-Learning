# PRD: Internal Meeting Room Booking App

- **Project:** AI Factory Demo — Internal Workspace Tools
- **Version:** 1.0
- **Target Users:** Employees (Booker), Office Admin

## 1. Problem & Goal
Employees double-book meeting rooms via chat and forget to release unused rooms. Provide a lightweight internal web app to search, book, and cancel meeting rooms with clear booking rules.

## 2. Core Features

### Feature 1: Search & Book a Meeting Room
- Employees can search available rooms by date, start time, end time, and minimum seating capacity.
- Booking duration must be between **15 minutes** and **4 hours** (inclusive), in **15-minute increments**.
- Bookings cannot be created in the past or more than **30 days** in advance.
- Concurrent bookings for the same room and overlapping time slots must be rejected with a clear conflict error.

### Feature 2: Cancel & Auto-Release Bookings
- The booking owner or an Office Admin can cancel an upcoming booking before its start time.
- Employees cannot cancel another employee's booking (403 Forbidden).
- Completed or already-cancelled bookings cannot be cancelled again.

### Feature 3: Recurring Team Meetings (Admin / Team Lead)
- Users with role `TeamLead` or `Admin` can create weekly recurring bookings for up to **8 occurrences**.
- Standard `Employee` users cannot create recurring bookings.
- If any occurrence conflicts with an existing booking, the system must reject the entire recurring request and list the conflicting dates (no partial bookings).

## 3. Non-Functional & Constraints
- Timezone: All times are stored in UTC and displayed in the office local timezone (`Asia/Ho_Chi_Minh`).
- Capacity: A room's capacity is between 2 and 50 seats; searching with `min_capacity <= 0` returns a validation error.
- Audit: Every booking creation and cancellation records `actor_id` and `timestamp`.
