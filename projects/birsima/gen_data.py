# Builds the made-up restaurant data for the Birsima demo (40 places, each with its own menu).
import json, random

# dish pools per category: en | ku | emoji | tags | base price (IQD)
POOLS = {
"kurdish": """Dolma|دۆڵمە|🫑|dolma rice veg filling sharing warm|8000
Kubba|کوبە|🧆|beef filling warm|6000
Shifta with rice|شفتە و برنج|🍖|beef rice filling warm|7000
Rice & bean stew|برنج و شلەی فاسۆلیا|🍛|rice stew veg filling warm|5000
Okra stew with rice|برنج و شلەی بامیە|🍲|rice stew lamb warm filling|7500
Quzi (lamb on rice)|قوزی|🍖|lamb rice filling sharing warm|15000
Tepsi|تەپسی|🍆|beef veg-side warm filling|8000
Lentil soup|شۆربای نیسک|🥣|stew veg light warm|3000
Pacha|پاچە|🍲|lamb stew warm filling|9000
Yogurt drink (dew)|دۆ|🥛|drink cold veg|1000
Kurdish salad|زەڵاتەی کوردی|🥗|salad veg light cold|2500
Tashreeb|تەشریب|🍲|chicken bread stew warm filling|7000""",
"grill": """Lamb kebab skewers|کەبابی بەرخ|🍢|lamb kebab warm filling|9000
Chicken tikka|تکەی مریشک|🍢|chicken kebab warm|8000
Shish tawook with garlic sauce|شیش تاووق لەگەڵ سۆسی سیر|🍢|chicken kebab garlic warm|8500
Mixed grill platter|قاپی گریلی تێکەڵ|🍖|lamb chicken beef kebab sharing filling warm|22000
Kebab sandwich|ساندویچی کەباب|🥙|beef kebab sandwich warm|3500
Spicy grilled wings|باڵی برژاوی تیژ|🍗|chicken spicy warm|7000
Lamb chops|پارچەی بەرخی برژاو|🥩|lamb warm filling|16000
Grilled tomatoes & onions|تەماتە و پیازی برژاو|🍅|veg light warm|2000
Grilled halloumi|حەلومی برژاو|🧀|cheesy veg warm light|6000""",
"shawarma": """Chicken shawarma wrap|ڕاپی شاورمەی مریشک|🌯|chicken shawarma wrap garlic warm|3000
Meat shawarma wrap|ڕاپی شاورمەی گۆشت|🌯|beef shawarma wrap tahini warm|4000
Arabi shawarma plate|قاپی شاورمەی عەرەبی|🍽️|chicken shawarma garlic fries filling warm|8000
Spicy chicken shawarma|شاورمەی مریشکی تیژ|🌶️|chicken shawarma wrap spicy garlic warm|3500
Cheesy shawarma|شاورمەی پەنیر|🧀|chicken shawarma wrap cheesy warm|4000
Falafel wrap|ڕاپی فەلافل|🧆|veg wrap tahini warm|2000
Fries with garlic sauce|پەتاتەی سوورکراو لەگەڵ سۆسی سیر|🍟|fries veg garlic warm|2000
Shawarma meal for 2|ژەمی شاورمە بۆ ٢ کەس|👥|chicken shawarma fries garlic sharing filling warm|12000""",
"burger": """Classic beef burger|بەرگری گۆشتی کلاسیک|🍔|beef burger warm filling|6000
Double cheeseburger|دەبڵ چیزبەرگر|🍔|beef burger cheesy filling warm|8500
Spicy chicken burger|بەرگری مریشکی تیژ|🌶️|chicken burger spicy fried warm|6500
Crispy chicken burger with ranch|بەرگری مریشکی ترسکە لەگەڵ ڕانچ|🍔|chicken burger ranch fried warm|6500
BBQ smash burger|سماش بەرگری باربیکیو|🍔|beef burger bbq warm filling|7500
Mushroom & cheese burger|بەرگری قارچک و پەنیر|🍄|beef burger mushroom cheesy warm|8000
Veggie burger|بەرگری ڕووەکی|🥬|veg burger light warm|5500
Loaded cheese fries|پەتاتەی پڕ لە پەنیر|🍟|fries cheesy veg warm|4000
Fries|پەتاتەی سوورکراو|🍟|fries veg warm|2000
Chocolate milkshake|میڵک شەیکی چۆکلێت|🥤|drink sweet cold veg|3500""",
"pizza": """Margherita pizza|پیتزای مارگاریتا|🍕|pizza veg cheesy warm|7000
Pepperoni pizza|پیتزای پێپەرۆنی|🍕|pizza beef cheesy spicy warm|9000
BBQ chicken pizza|پیتزای مریشکی باربیکیو|🍕|pizza chicken bbq cheesy warm|10000
Four cheese pizza|پیتزای چوار پەنیر|🧀|pizza veg cheesy warm|10000
Spicy hot pizza|پیتزای تیژ|🌶️|pizza beef spicy cheesy warm|9500
Veggie pizza|پیتزای سەوزە|🫑|pizza veg warm|8000
Family pizza (large)|پیتزای خێزانی (گەورە)|👨‍👩‍👧|pizza chicken cheesy sharing filling warm|16000
Garlic bread|نانی سیر|🥖|bread garlic veg warm|2500
Chicken mushroom pizza|پیتزای مریشک و قارچک|🍄|pizza chicken mushroom cheesy warm|9500""",
"chicken": """Crispy chicken bucket (8 pcs)|سەتڵی مریشکی ترسکە (٨ پارچە)|🍗|chicken fried sharing filling warm|15000
Spicy chicken strips|ستریپسی مریشکی تیژ|🌶️|chicken fried spicy warm|6000
Chicken nuggets|ناگێتی مریشک|🍗|chicken fried warm|4000
Zinger sandwich|ساندویچی زینگەر|🥪|chicken sandwich spicy fried warm|5000
Buffalo wings|باڵی بەفەلۆ|🍗|chicken spicy fried warm|6500
Honey garlic wings|باڵی هەنگوین و سیر|🍯|chicken honey garlic fried warm|7000
Coleslaw|کۆڵسلۆ|🥗|salad veg cold light|1500
Fries|پەتاتەی سوورکراو|🍟|fries veg warm|2000""",
"bakery": """Hot tandoor bread|نانی تەنووری گەرم|🫓|bread veg breakfast warm|500
Kulera (Kurdish sweet bread)|کولێرە|🥯|bread pastry sweet breakfast veg|1000
Date kleicha (box)|کلێچەی خورما (سندوق)|🍪|pastry sweet dessert veg|3000
Cheese pastry|فەتایەری پەنیر|🥐|pastry cheesy veg breakfast warm|1500
Zaatar manakish|مەناقیشی زەعتەر|🫓|bread pastry veg breakfast warm|1500
Spinach fatayer|فەتایەری سپێناخ|🥬|pastry veg light warm|1500
Lahmacun|لەحم بەعەجین|🫓|pastry beef warm|2000
Butter croissant|کرواسانی کەرە|🥐|pastry breakfast sweet veg|1500
Chocolate croissant|کرواسانی چۆکلێت|🥐|pastry sweet breakfast veg|2000
Samoon bread (bag)|سەموون (کیسە)|🥖|bread veg|1000
Sesame simit|سیمیت|🥯|bread breakfast veg|750
Birthday cake|کێکی لەدایکبوون|🎂|dessert sweet sharing veg|25000
Cinnamon roll|ڕۆڵی دارچین|🌀|pastry sweet veg|2500""",
"sweets": """Kunafa|کونافە|🍮|dessert sweet cheesy warm veg|5000
Baklava box|سندوقی بەقلاوە|🍯|dessert sweet sharing veg|12000
Cheesecake|چیزکەیک|🍰|dessert sweet cold veg|6000
Nutella waffle|وافڵی نوتێلا|🧇|dessert sweet warm veg|5000
Ice cream (3 scoops)|بەستەنی (٣ گۆ)|🍨|dessert sweet cold veg|3000
Rice pudding|شیربرنج|🍚|dessert sweet cold light veg|2000
Zlabia|زەلابیە|🍩|dessert sweet warm veg|2000
Chocolate brownie|براونی چۆکلێت|🍫|dessert sweet veg|3500
Fruit salad|زەڵاتەی میوە|🍓|dessert sweet light cold veg|3000""",
"cafe": """Turkish coffee|قاوەی تورکی|☕|coffee drink warm veg|2500
Spanish latte|سپانیش لاتێ|🥛|coffee drink sweet warm veg|5000
Iced latte|ئایس لاتێ|🧊|coffee drink cold veg|5000
Kurdish tea|چای کوردی|🫖|drink warm veg|1000
Lemon & mint|لیمۆ و نەعنا|🍋|drink cold light veg|3500
Cheesecake slice|پارچەیەک چیزکەیک|🍰|dessert sweet cold veg|6000
Club sandwich|کلەب ساندویچ|🥪|chicken sandwich cheesy|6000
Kurdish breakfast plate|قاپی نانی بەیانی کوردی|🍳|breakfast veg cheesy filling|8000""",
"healthy": """Grilled chicken bowl|کاسەی مریشکی برژاو|🥗|chicken rice light|9000
Chicken caesar salad|زەڵاتەی سیزەر بە مریشک|🥗|chicken salad light cheesy|8000
Fattoush|فەتووش|🥗|salad veg light|4000
Tabbouleh|تەبوولە|🌿|salad veg light|3500
Quinoa veggie bowl|کاسەی کینوا و سەوزە|🥣|veg light|9000
Berry smoothie|سمووزی توو|🍓|drink cold light sweet veg|4500
Grilled salmon|سەلمۆنی برژاو|🐟|fish light warm|16000""",
"fish": """Masgouf (grilled carp)|مەسگووف|🐟|fish sharing filling warm|18000
Fried fish & fries|ماسی سوورکراو و پەتاتە|🐟|fish fries fried warm|9000
Fish sandwich|ساندویچی ماسی|🥪|fish sandwich warm|5000
Spicy fish|ماسی تیژ|🌶️|fish spicy warm|10000
Garlic shrimp|میگوو لەگەڵ سیر|🦐|fish garlic warm|14000
Rice with fish|برنج و ماسی|🍛|fish rice filling warm|10000""",
"asian": """Chicken noodles|نوودڵی مریشک|🍜|chicken noodles warm|7000
Spicy beef noodles|نوودڵی گۆشتی تیژ|🌶️|beef noodles spicy warm|8000
Veggie fried rice|برنجی سوورکراوی سەوزە|🍚|rice veg warm|5000
Sweet & sour chicken|مریشکی شیرین و ترش|🍗|chicken warm|8000
Sushi box|سندوقی سووشی|🍣|fish light cold|14000
Spring rolls|سپرینگ ڕۆڵ|🥟|veg warm fried|3500"""
}

# 40 made-up places: en | ku | category | emoji
PLACES = """Mala Dapir|ماڵە داپیر|kurdish|🏡
Dolma House|ماڵی دۆڵمە|kurdish|🫑
Chiya Kitchen|چێشتخانەی چیا|kurdish|🏔️
Gulzar Kitchen|چێشتخانەی گوڵزار|kurdish|🌸
Agir Grill|ئاگر گریل|grill|🔥
Shish & Coal|شیش و ڕەژوو|grill|🍢
Kebab Baran|کەبابی باران|grill|🌧️
Smoke Yard|حەوشەی دووکەڵ|grill|💨
Royal Grill|گریلی شاهانە|grill|👑
Shawarma Lezzet|شاورمەی لەززەت|shawarma|🌯
Wrap Street|شەقامی ڕاپ|shawarma|🛣️
Garlic Corner|گۆشەی سیر|shawarma|🧄
Saj & Wrap|ساج و ڕاپ|shawarma|🫓
Smash Lab|سماش لاب|burger|🧪
Bun & Fire|بەن و ئاگر|burger|🍔
Stack House|ستاک هاوس|burger|🥪
Burger Nest|هێلانەی بەرگر|burger|🪺
Double Patty|دەبڵ پاتی|burger|✌️
Forno Rosso|فۆرنۆ ڕۆسۆ|pizza|🍕
Slice Club|سلایس کلەب|pizza|🔺
Cheesy Oven|فڕنی پەنیر|pizza|🧀
Pizza Chiya|پیتزای چیا|pizza|⛰️
Crispy Hen|مریشکی ترسکە|chicken|🐔
Golden Wings|باڵی زێڕین|chicken|🪽
Crunch Town|شاری کرانچ|chicken|🍗
Kulera Bakehouse|کولێرەخانە|bakery|🥯
Morning Oven|فڕنی بەیانی|bakery|🌅
Sweet Dough|هەویری شیرین|bakery|🥐
Tandoor House|ماڵی تەنوور|bakery|🫓
Golden Crust|توێکڵی زێڕین|bakery|✨
Flour & Love|ئارد و خۆشەویستی|bakery|💗
Kunafa Queen|شاژنی کونافە|sweets|👸
Sugar Cloud|هەوری شەکر|sweets|☁️
Baklava Palace|کۆشکی بەقلاوە|sweets|🏰
Waffle Spot|شوێنی وافڵ|sweets|🧇
Gul & Bean|گوڵ و بین|cafe|☕
Brew Corner|گۆشەی قاوە|cafe|🫖
Green Bowl|کاسەی سەوز|healthy|🥗
Lake Fish House|ماڵی ماسی دەریاچە|fish|🐟
Wok Wok|ووک ووک|asian|🥢"""

AREAS = [("Salim St","شەقامی سالم"),("Sarchinar","سەرچنار"),("Bakhtiari","بەختیاری"),("Azadi","ئازادی"),
         ("Malkandi","مەڵکەندی"),("Goizha","گۆیژە"),("Shorsh","شۆڕش"),("Ibrahim Pasha","ئیبراهیم پاشا")]

rng = random.Random(2026)
pools = {c:[l.split("|") for l in v.strip().splitlines()] for c,v in POOLS.items()}
out = []
for i, line in enumerate(PLACES.strip().splitlines()):
    en, ku, cat, emo = line.split("|")
    pool = pools[cat]
    n = min(len(pool), rng.randint(6, 9))
    picks = rng.sample(pool, n)
    # bakeries and cafés also sell a drink or two from the café list
    if cat == "bakery":
        picks += rng.sample(pools["cafe"][:5], 2)
    style = rng.uniform(0.88, 1.15)           # some places are pricier than others
    items = []
    for j, (den, dku, de, tags, price) in enumerate(picks):
        p = int(price) * style * rng.uniform(0.95, 1.06)
        p = max(250, int(round(p / 250.0) * 250))
        items.append({"id": f"r{i}_{j}", "en": den, "ku": dku, "e": de, "t": tags.split(), "p": p})
    a = rng.choice(AREAS)
    out.append({"id": f"r{i}", "en": en, "ku": ku, "cat": cat, "e": emo,
                "rating": round(rng.uniform(3.9, 4.9), 1), "time": rng.randrange(15, 50, 5),
                "fee": rng.choice([1000, 1500, 2000, 2500, 3000]), "areaEn": a[0], "areaKu": a[1], "items": items})

json.dump(out, open("/home/claude/birsima/data.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "places,", sum(len(r["items"]) for r in out), "dishes")
