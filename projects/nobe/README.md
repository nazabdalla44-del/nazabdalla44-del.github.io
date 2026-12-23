# 📅 Nobe: smart booking for salons and clinics

**Live demo:** https://nazabdalla44-del.github.io/projects/nobe/

Customers write what they want in plain Kurdish or English, like "nails and lashes on Thursday after 4" or «مانیکیۆر و پێدیکیۆر شەممە», and Nobe finds the best free times.

## What it does
- **Understands requests** in English and Sorani Kurdish: services, day (today, tomorrow, weekdays), and time (after 4, before 2, at 5, morning, afternoon, evening).
- **Real scheduling:** several services are booked back to back, each with a staff member who can do it, inside opening hours (Friday opens later) and without clashing with other bookings.
- **Book by hand:** pick services, a day and a free time slot.
- **Salon dashboard:** a timeline of each staff member's day, appointment list with "Arrived", "Cancel" and a WhatsApp reminder button, daily totals, and settings (salon name, WhatsApp number, sample appointments on/off).
- Bookings can be sent straight to the salon's WhatsApp.

## When someone doesn't come (no-shows)
- **No-show button** in the dashboard. The customer's number is then flagged ⚠️ on their future bookings ("missed 1 before").
- **Confirm before they come:** the WhatsApp reminder asks the customer to reply 1 to confirm or 2 to cancel, and the salon marks them ✅ Confirmed.
- **Customers cancel themselves:** they send Nobe "cancel" + their booking code, and the time is free again right away.
- **Waiting list:** when a day is full, customers can join its waiting list. When someone cancels or doesn't come, the dashboard shows who's waiting, with a one-tap WhatsApp "a spot opened" message.
- **Cancellation policy:** the salon writes it once (for example "cancel 3 hours before, after 2 missed appointments we may ask for a deposit"), and every customer sees it before confirming.

## Customer reviews and feedback
- **Ask for a review:** after the customer is marked "Arrived", one tap sends them a WhatsApp message with their own review link.
- **Only real visitors can review:** the review link uses their booking code.
- **Stars for the visit and for each staff member**, quick tags ("😊 Friendly", "⏳ Waited long"…) and a comment.
- **Reviews tab:** average rating, star breakdown, what customers mention most, and each staff member's rating. Ratings also show next to the times Nobe offers.
- **Feedback inbox for the salon:** 3 stars or less is flagged "Needs attention", with a one-tap WhatsApp apology, a "Handled" button and a public reply.
- Sample reviews are clearly marked "sample" and can be turned off in settings.

In this demo everything is saved in the browser. A real version would use a small online database. The salon, staff and prices are made up.

---
Made by **Naz Diyari** 💖 — [back to portfolio](../../README.md)
