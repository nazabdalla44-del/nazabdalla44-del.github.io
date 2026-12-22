# 🪑 Mez — pick your exact table (demo)

**Mez** (مێز, "table") lets restaurant guests see the restaurant's floors and seating chart, choose the **exact table and view** they want, and reserve it, in **Kurdish (Sorani) or English**.

> Sarw Lounge is a made-up restaurant for this demo.

## How it works for guests
1. Pick the **day, time and number of guests**
2. Choose an **area**: ground floor, VIP first floor (inside), rooftop terrace or garden (outside). Each area shows how many tables are free.
3. Filter by **seating type**: sofa, chairs, booth, high table, private room, swing sofa
4. Tap a table on the **live floor plan**: green is free, grey is taken, beige is too small for your group
5. See the **view from that table** (mountain view, city lights, by the fireplace, by the fountain...) and its features
6. Reserve with a name and phone, plus an occasion (birthday, anniversary, business) and special requests
7. Get a **booking code** and a ready WhatsApp confirmation, and the table is set and waiting when they arrive

## For restaurants (next steps)
- Owners upload a real photo of the view from each table
- A dashboard of tonight's bookings, to mark tables as taken
- WhatsApp or SMS confirmations sent automatically

## How it's built
One HTML file with plain JavaScript and SVG floor plans. Availability changes by day and time. It runs on any phone.

Built by **Naz Diyari** 💖

## Restaurant dashboard (new)
Open `owner.html` (or the "For restaurants" link at the bottom of the booking page):
- **Bookings**: every booking for each day, with "Arrived", "Cancel" and a WhatsApp button that sends the guest a confirmation.
- **Tables**: the live floor plan for any day and time. Tap a table to block it for walk-ins or phone bookings.
- **Photos**: upload a real photo of the view from each table. Customers see it when they pick that table.
- **Settings**: restaurant name, WhatsApp number (customers get a "Send booking to the restaurant" button), and sample busy tables on/off for demos.
- Download all bookings as a CSV file (opens in Excel).

In this demo everything is saved in the browser. A real version would use a small online database so the restaurant and its customers share the same bookings.
