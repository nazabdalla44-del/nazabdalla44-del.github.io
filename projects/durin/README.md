# ✂️ Dûrîn: describe a dress, get its sewing pattern

**[Try it live →](https://nazabdalla44-del.github.io/projects/durin/)** · Kurdish (Sorani) + English · works on any phone

Describe the dress you want, like *"a navy midi dress with a V-neck, puff sleeves and a flowy circle skirt"*, type your measurements, and Dûrîn:

- **works in English, Kurdish and Arabic** (switch at the top; Kurdish and Arabic are right-to-left)
- **understands the design** written in Kurdish, Arabic or English: garment (dress, top, skirt, trousers, abaya, or a Kurdish dress with فەقیانە and an ئێلەک vest), neckline (round, V, square, boat, sweetheart, high/modest), waistline (natural or empire), peplum, back or side slit, sleeves (sleeveless, cap, short, puff, elbow, 3/4, long), skirt (pencil, straight, A-line, half circle, full circle, gathered), length and color
- **drafts every pattern piece** from your bust, waist, hips and height (plus optional shoulder, arm, back, under-bust, neck, upper arm, wrist, waist-to-hips, waist-to-floor, crotch depth and inside-leg measurements, a close-fitting / regular / loose choice, and kids' sizes 4 to 12 years) with standard pattern-making formulas: bodice blocks with darts, sleeves whose cap is matched to the armhole length, circle-skirt radii from the waist, grain lines and a 1.5 cm seam allowance
- **prints the pattern at true size**: pieces are packed tightly onto as few A4 pages as possible (empty pages skipped, with a page map), or onto one big sheet for a print shop, with a 5 cm test square
- **matching letters** (A, B, C…) on the edges show which edges sew together, with double marks for the back
- **Fix my fit**: after a test version, tap what didn't fit (too tight, sleeves too short, armholes too low, crotch too tight…) and the pattern changes, with a before → now table of the finished measurements
- **Saved designs** on the device, and a short "how it works" guide
- **Send to my tailor**: a WhatsApp or copy link that opens the same design and measurements
- **plans the cutting**: places every piece on folded (or open) fabric and says how many meters to buy for 110, 140 or 150 cm fabric
- **gives the sewing steps** in order, the best fabrics and the notions (zip, bias tape, elastic)
- **draws a sketch** of the finished dress on a dress form, and writes a description you can paste into any AI image app for a photo-style picture

## For fabric shops

With `"cloud": true` in the shop file, customers can also **order online**: their order (name, phone, fabric, meters, design) goes to a Supabase database (`database.sql`). Only the signed-in shop owner can see orders; customers can only send one through the `durin_order` function. The owner signs in with an email link, moves each order through New → Cutting → Ready → Picked up, sends a WhatsApp "it's ready" message and opens the customer's pattern. Try it: `?shop=naz-test-fabrics`.

A shop gets its own version (`?shop=<name>`, or made in a minute with the demo kit) with its name, colors and fabrics. Customers pick a fabric, see the exact meters and the total price for their pattern, and order on WhatsApp. "Buy your fabric here, get your pattern free." Example: [Jwan Fabrics](https://nazabdalla44-del.github.io/projects/durin/?shop=jwan-fabrics) (a made-up shop).

It's a starter pattern: like tailors do, sew a quick test version from cheap fabric first.

Everything runs in the browser. Measurements stay on the device.

Built by **Naz Diyari** · Sulaymaniyah
