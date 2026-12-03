"""
╔══════════════════════════════════════════════════════════════════╗
║   🚗 AutoSense AI — Full-Screen Edition                          ║
║   Premium Tkinter Chatbot | SVR Non-Linear AI | PDF Export       ║
╚══════════════════════════════════════════════════════════════════╝

Requirements:
    pip install scikit-learn numpy joblib reportlab

Model files (same folder as this script):
    svr_model.pkl, norm_scaler.pkl, std_scaler.pkl,
    y_scaler.pkl, le_brand.pkl, le_fuel.pkl
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
import joblib, os, threading, time, datetime, re, random, math

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                    Table, TableStyle, HRFlowable)
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
    PDF_OK = True
except ImportError:
    PDF_OK = False

# ══════════════════════════════════════════════════════════════════
# DESIGN TOKENS
# ══════════════════════════════════════════════════════════════════
C = {
    "bg":        "#080A14",
    "sidebar":   "#0E1020",
    "surface":   "#12152B",
    "card":      "#1A1E38",
    "card2":     "#1F2340",
    "border":    "#2A2F52",
    "border2":   "#353A60",
    "accent":    "#4F8EF7",
    "accent2":   "#7C5CFC",
    "gold":      "#F5C842",
    "green":     "#2ECC71",
    "green2":    "#27AE60",
    "red":       "#E74C3C",
    "text":      "#E8ECF8",
    "text2":     "#B8C0D8",
    "muted":     "#6B7394",
    "muted2":    "#4A5070",
    "user_bg":   "#162448",
    "input_bg":  "#0A0C1A",
    "white":     "#FFFFFF",
    "typing":    "#4F8EF7",
}

BRANDS     = ["BMW", "Ford", "Honda", "Hyundai", "Kia", "Mercedes", "Nissan", "Toyota"]
FUEL_TYPES = ["Diesel", "Hybrid", "Petrol"]

BRAND_EMOJI  = {"BMW":"🔵","Ford":"🔴","Honda":"🟠","Hyundai":"⚪",
                "Kia":"🟢","Mercedes":"⭐","Nissan":"🔷","Toyota":"🔺"}
FUEL_EMOJI   = {"Diesel":"⛽","Hybrid":"🔋","Petrol":"🛢️"}

BRAND_COLORS = {"BMW":"#4F8EF7","Ford":"#E74C3C","Honda":"#F5C842",
                "Hyundai":"#B8C0D8","Kia":"#2ECC71","Mercedes":"#7C5CFC",
                "Nissan":"#4FC3F7","Toyota":"#FF7043"}

# ══════════════════════════════════════════════════════════════════
# SMALL-TALK ENGINE
# ══════════════════════════════════════════════════════════════════
SMALL_TALK = {
    r"\b(hi|hello|hey|howdy|hiya|salut|greetings)\b": [
        "Hey there! 👋  Welcome to AutoSense AI — your intelligent car pricing assistant.\nType **start** to estimate a car price, or feel free to chat!",
        "Hello! 😊  Great to see you. I'm AutoSense AI, powered by SVR machine learning.\nType **start** when you're ready, or ask me anything!",
        "Hi! 🚗  AutoSense AI here. I can estimate used car prices with machine learning.\nJust type **start** to kick things off!",
    ],
    r"\b(how are you|how do you do|you ok|are you ok|how.s it going)\b": [
        "Running at full speed — just like a well-tuned engine! ⚙️\nHow can I help you today?",
        "All systems go! 🚀  Ready to crunch some car price data. What can I do for you?",
        "Feeling great, thanks for asking! 😄  Ready to estimate some car prices!",
    ],
    r"\b(what.s your name|who are you|what are you|your name)\b": [
        "I'm **AutoSense AI** 🚗 — a conversational pricing assistant powered by a Support Vector Regression (SVR) model with an RBF kernel.\nI estimate used car prices based on age, mileage, brand, engine size, and fuel type.",
        "My name is **AutoSense AI**! I'm trained on real used-car data, powered by SVR Non-Linear ML. Type **start** to see me in action!",
    ],
    r"\b(what can you do|help me|how does this work|how do you work|what do you do)\b": [
        "Here's what I can do for you:\n\n🚗  **Estimate car prices** — type **start**\n📄  **Export PDF reports** — click the button after estimation\n💬  **Answer questions** about cars and AI\n🤖  **Chat** about anything!\n\nType **start** to begin!",
        "I'm your AI car pricing expert! 🤖\n1. Type **start** to begin\n2. Answer 5 quick questions about the car\n3. Get an AI price estimate instantly\n4. Export a professional PDF report!\n\nI also love a good conversation — feel free to talk!",
    ],
    r"\b(thank(s| you)|thx|ty|cheers|appreciate|thanks a lot)\b": [
        "You're very welcome! 😊  Always happy to help.",
        "Anytime! That's what I'm here for. 🚗✨",
        "My pleasure! Is there anything else I can help you with?",
    ],
    r"\b(bye|goodbye|see you|cya|later|exit|quit)\b": [
        "Goodbye! 👋  Thanks for using AutoSense AI. Drive safe! 🚗",
        "Take care! Come back anytime you need a car price estimate. 😊",
        "See you later! Hope I was helpful today. 🚗✨",
    ],
    r"\b(good (morning|afternoon|evening|night))\b": [
        "Good {tod} to you too! 🌟  Ready to help you price a car?\nType **start** when you're ready!",
    ],
    r"\b(tell me (a )?joke|joke|funny)\b": [
        "Why did the car apply for a job? 🚗\nBecause it wanted to get more mileage out of life! 😄",
        "What do you call a car that doesn't start? A great negotiation opportunity! 😄\nType **start** and I'll tell you if YOUR car price is a good deal!",
    ],
    r"\b(cool|awesome|great|nice|amazing|wow|impressive|excellent)\b": [
        "Thanks! 😊  I'm pretty excited about it too. Type **start** to see the AI in action!",
        "Glad you think so! 🚀  The SVR model really does produce impressive results.",
    ],
    r"\b(what.s svr|svr|support vector|machine learning|ai model|artificial intelligence)\b": [
        "**SVR (Support Vector Regression)** is a powerful ML algorithm that predicts continuous values — like car prices! 🤖\n\nWe use the **RBF (Radial Basis Function) kernel**, which is non-linear, letting it capture complex patterns between car features and market price.\n\nType **start** to see it in action!",
    ],
    r"\b(how accurate|accuracy|how good|precision|reliable|performance)\b": [
        "The model is evaluated using:\n📊  **MAE** — Mean Absolute Error (avg $ difference)\n📊  **RMSE** — Root Mean Squared Error\n📊  **R²** — Variance explained by the model\n\nGridSearchCV automatically finds the best hyperparameters (C, epsilon, gamma). SVR with RBF kernel performs very well on structured tabular data like this!",
    ],
    r"\b(what factors|what features|what determines|what affects|what influences)\b": [
        "I estimate prices using 5 key factors:\n🗓️  **Car Age** (years)\n🛣️  **Mileage** (km)\n⚙️  **Engine Size** (liters)\n🏷️  **Brand** (BMW, Toyota, etc.)\n⛽  **Fuel Type** (Petrol/Diesel/Hybrid)\n\nType **start** to get your car's estimate!",
    ],
    r"\b(brands?|manufacturers?|makes?)\b": [
        "I support the following brands:\n🔵 BMW  •  🔴 Ford  •  🟠 Honda  •  ⚪ Hyundai\n🟢 Kia  •  ⭐ Mercedes  •  🔷 Nissan  •  🔺 Toyota\n\nType **start** to select yours!",
    ],
    r"\b(fuel|petrol|diesel|hybrid|electric)\b": [
        "I support 3 fuel types:\n⛽  **Petrol** — most common\n🔋  **Hybrid** — electric + petrol combo\n⛽  **Diesel** — efficient for long distances\n\nType **start** to get started!",
    ],
}

def get_small_talk(text):
    t = text.lower().strip()
    for pat, resps in SMALL_TALK.items():
        if re.search(pat, t):
            r   = random.choice(resps)
            h   = datetime.datetime.now().hour
            tod = "morning" if h < 12 else "afternoon" if h < 18 else "evening"
            return r.replace("{tod}", tod)
    return None

# ══════════════════════════════════════════════════════════════════
# MODEL MANAGER
# ══════════════════════════════════════════════════════════════════
class ModelManager:
    def __init__(self):
        self.model = self.norm = self.std = self.ysc = self.lb = self.lf = None
        self.loaded = False
        self.error  = ""

    def load(self):
        try:
            base = os.path.dirname(os.path.abspath(__file__))
            self.model = joblib.load(os.path.join(base, "svr_model.pkl"))
            self.norm  = joblib.load(os.path.join(base, "norm_scaler.pkl"))
            self.std   = joblib.load(os.path.join(base, "std_scaler.pkl"))
            self.ysc   = joblib.load(os.path.join(base, "y_scaler.pkl"))
            self.lb    = joblib.load(os.path.join(base, "le_brand.pkl"))
            self.lf    = joblib.load(os.path.join(base, "le_fuel.pkl"))
            self.loaded = True
        except FileNotFoundError as e:
            self.error = f"Missing file: {e}\n\nPlease run the Colab notebook first."
        except Exception as e:
            self.error = str(e)

    def predict(self, age, mileage, engine, brand, fuel):
        be  = self.lb.transform([brand])[0]
        fe  = self.lf.transform([fuel])[0]
        raw = np.array([[age, mileage, engine, be, fe]])
        ps  = self.model.predict(self.std.transform(self.norm.transform(raw)))
        return round(float(self.ysc.inverse_transform(ps.reshape(-1,1)).ravel()[0]), 2)

# ══════════════════════════════════════════════════════════════════
# CONVERSATION STATE
# ══════════════════════════════════════════════════════════════════
class State:
    STEPS = ["age","mileage","engine","brand","fuel"]
    def __init__(self): self.reset()
    def reset(self):
        self.step   = 0
        self.data   = {}
        self.active = False
    @property
    def key(self): return self.STEPS[self.step] if self.step < len(self.STEPS) else None
    def next(self): self.step += 1
    def done(self): return self.step >= len(self.STEPS)

# ══════════════════════════════════════════════════════════════════
# PDF EXPORT
# ══════════════════════════════════════════════════════════════════
def export_pdf(data, price, chat_log, filepath):
    doc = SimpleDocTemplate(filepath, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    NAVY=colors.HexColor("#080A14"); BLUE=colors.HexColor("#4F8EF7")
    GREEN=colors.HexColor("#2ECC71"); LIGHT=colors.HexColor("#E8ECF8")
    SURF=colors.HexColor("#1A1E38"); MID=colors.HexColor("#6B7394")
    PURP=colors.HexColor("#7C5CFC"); GOLD=colors.HexColor("#F5C842")
    ALT=colors.HexColor("#12152B")

    def s(nm, **kw): return ParagraphStyle(nm, **kw)
    S = {
        "h1":   s("h1",  fontSize=28, fontName="Helvetica-Bold",  textColor=LIGHT, alignment=TA_CENTER, spaceAfter=2),
        "sub":  s("sub", fontSize=11, fontName="Helvetica",        textColor=MID,   alignment=TA_CENTER, spaceAfter=18),
        "h2":   s("h2",  fontSize=14, fontName="Helvetica-Bold",  textColor=BLUE,  spaceBefore=16, spaceAfter=8),
        "price":s("pr",  fontSize=36, fontName="Helvetica-Bold",  textColor=GREEN, alignment=TA_CENTER, spaceAfter=4),
        "psub": s("ps",  fontSize=12, fontName="Helvetica",        textColor=MID,   alignment=TA_CENTER, spaceAfter=14),
        "body": s("bd",  fontSize=10, fontName="Helvetica",        textColor=LIGHT, leading=16),
        "foot": s("ft",  fontSize=8,  fontName="Helvetica",        textColor=MID,   alignment=TA_CENTER),
        "cbot": s("cb",  fontSize=9,  fontName="Helvetica",        textColor=LIGHT, spaceAfter=2, leading=13),
        "cusr": s("cu",  fontSize=9,  fontName="Helvetica-Bold",  textColor=colors.HexColor("#7CC8FF"), spaceAfter=2, leading=13),
        "disc": s("di",  fontSize=8,  fontName="Helvetica",        textColor=MID,   alignment=TA_CENTER, leading=12),
    }
    W = A4[0] - 4*cm
    story = []

    story.append(Paragraph("AutoSense AI", S["h1"]))
    story.append(Paragraph("Used Car Price Estimation Report  •  SVR Non-Linear Model", S["sub"]))
    story.append(HRFlowable(width=W, thickness=2, color=BLUE, spaceAfter=14))

    now = datetime.datetime.now().strftime("%B %d, %Y  •  %H:%M")
    mt = Table([["Generated", now, "Algorithm", "SVR — RBF Kernel"]], colWidths=[2.5*cm,7*cm,2.5*cm,5*cm])
    mt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,-1),SURF),("TEXTCOLOR",(0,0),(0,0),MID),("TEXTCOLOR",(1,0),(1,0),LIGHT),
        ("TEXTCOLOR",(2,0),(2,0),MID),("TEXTCOLOR",(3,0),(3,0),LIGHT),
        ("FONTNAME",(0,0),(-1,-1),"Helvetica"),("FONTSIZE",(0,0),(-1,-1),9),
        ("PADDING",(0,0),(-1,-1),9),("BOX",(0,0),(-1,-1),0.5,BLUE),
    ]))
    story += [mt, Spacer(1,18)]

    story.append(Paragraph("ESTIMATED MARKET PRICE", S["psub"]))
    story.append(Paragraph(f"$ {price:,.2f}  USD", S["price"]))
    story.append(HRFlowable(width=W, thickness=1.5, color=GREEN, spaceAfter=18))

    story.append(Paragraph("Vehicle Details", S["h2"]))
    vrows=[["Feature","Value","Unit"],
           ["Car Age",str(int(data.get("age",0))),"Years"],
           ["Mileage",f"{int(data.get('mileage',0)):,}","km"],
           ["Engine Size",str(data.get("engine","")),"Liters"],
           ["Brand",data.get("brand",""),"—"],
           ["Fuel Type",data.get("fuel",""),"—"]]
    vt = Table(vrows, colWidths=[5*cm,7*cm,5*cm])
    vt.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),BLUE),("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),10),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[SURF,ALT]),("TEXTCOLOR",(0,1),(-1,-1),LIGHT),
        ("TEXTCOLOR",(0,1),(0,-1),MID),("FONTNAME",(0,1),(0,-1),"Helvetica-Bold"),
        ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#2A2F52")),("PADDING",(0,0),(-1,-1),10),
    ]))
    story += [vt, Spacer(1,18)]

    story.append(Paragraph("AI Model Information", S["h2"]))
    ai=[["Algorithm","Support Vector Regression (SVR)"],["Kernel","RBF — Radial Basis Function (Non-Linear)"],
        ["Preprocessing","MinMaxScaler then StandardScaler (features and target)"],
        ["Tuning","GridSearchCV with 5-fold cross-validation"],
        ["Features","Age, Mileage, Engine Size, Brand, Fuel Type"],["Dataset","100 real used-car records"]]
    at = Table(ai, colWidths=[5*cm,12*cm])
    at.setStyle(TableStyle([
        ("FONTNAME",(0,0),(0,-1),"Helvetica-Bold"),("FONTNAME",(1,0),(1,-1),"Helvetica"),
        ("FONTSIZE",(0,0),(-1,-1),9),("TEXTCOLOR",(0,0),(0,-1),MID),("TEXTCOLOR",(1,0),(1,-1),LIGHT),
        ("ROWBACKGROUNDS",(0,0),(-1,-1),[SURF,ALT]),("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#2A2F52")),
        ("PADDING",(0,0),(-1,-1),8),
    ]))
    story += [at, Spacer(1,18)]

    if chat_log:
        story.append(Paragraph("Conversation Transcript", S["h2"]))
        story.append(HRFlowable(width=W, thickness=0.5, color=BLUE, spaceAfter=8))
        for role, text in chat_log[-28:]:
            clean = re.sub(r"\*\*(.+?)\*\*", r"\1", text).replace("\n"," | ")[:200]
            lbl   = "AutoSense:" if role=="bot" else "You:"
            tag   = S["cbot"] if role=="bot" else S["cusr"]
            story.append(Paragraph(f"<b>{lbl}</b>  {clean}", tag))
        story.append(Spacer(1,10))

    story.append(HRFlowable(width=W, thickness=0.5, color=MID, spaceAfter=8))
    story.append(Paragraph(
        "Disclaimer: This estimate is generated by an AI model for informational purposes only. "
        "Actual market prices may vary based on vehicle condition, location, and market conditions. "
        "Consult a certified automotive professional before making financial decisions.", S["disc"]))
    story.append(Spacer(1,6))
    story.append(Paragraph(f"AutoSense AI  •  SVR Non-Linear Model  •  {now}", S["foot"]))

    def bg(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0,0,A4[0],A4[1],fill=1,stroke=0)
        canvas.restoreState()

    doc.build(story, onFirstPage=bg, onLaterPages=bg)

# ══════════════════════════════════════════════════════════════════
# MAIN APPLICATION — FULL-SCREEN LAYOUT
# ══════════════════════════════════════════════════════════════════
class AutoSenseApp:
    PROMPTS = {
        "age":     ("🗓️  How old is the car?",           "Enter years, e.g.  3"),
        "mileage": ("🛣️  What is the total mileage?",    "Enter km, e.g.  75000"),
        "engine":  ("⚙️  What is the engine size?",      "Enter liters, e.g.  2.0"),
        "brand":   ("🏷️  Which brand is the car?",       "Choose from the list →"),
        "fuel":    ("⛽  What fuel type does it use?",   "Choose from the list →"),
    }
    STEP_LABELS = ["Age", "Mileage", "Engine", "Brand", "Fuel"]

    def __init__(self, root):
        self.root      = root
        self.mm        = ModelManager()
        self.state     = State()
        self.chat_log  = []
        self.last_data  = {}
        self.last_price = None
        self._typing_id = None
        self._setup_window()
        self._build()
        threading.Thread(target=self._load_thread, daemon=True).start()

    # ── Window ─────────────────────────────────────────────────────
    def _setup_window(self):
        self.root.title("AutoSense AI  —  Used Car Price Estimator")
        self.root.configure(bg=C["bg"])
        # Full screen
        self.root.state("zoomed")          # Windows maximised
        try:
            self.root.attributes("-zoomed", True)  # Linux maximised
        except Exception:
            pass
        self.root.minsize(900, 600)

    # ── Build all UI ───────────────────────────────────────────────
    def _build(self):
        self._build_topbar()
        self._build_main_area()

    # ── Top bar ────────────────────────────────────────────────────
    def _build_topbar(self):
        bar = tk.Frame(self.root, bg=C["surface"], height=62)
        bar.pack(fill="x")
        bar.pack_propagate(False)

        # Logo
        left = tk.Frame(bar, bg=C["surface"])
        left.pack(side="left", padx=20, pady=10)
        tk.Label(left, text="🚗", font=("Segoe UI Emoji",20),
                 bg=C["surface"], fg=C["text"]).pack(side="left", padx=(0,10))
        col = tk.Frame(left, bg=C["surface"])
        col.pack(side="left")
        tk.Label(col, text="AutoSense AI",
                 font=("Georgia",16,"bold"), bg=C["surface"], fg=C["text"]).pack(anchor="w")
        tk.Label(col, text="Used Car Price Estimator  •  SVR Non-Linear Model",
                 font=("Segoe UI",9), bg=C["surface"], fg=C["muted"]).pack(anchor="w")

        # Right cluster
        right = tk.Frame(bar, bg=C["surface"])
        right.pack(side="right", padx=20, pady=12)

        # Clock label
        self.clock_lbl = tk.Label(right, text="", font=("Segoe UI",9),
                                  bg=C["surface"], fg=C["muted"])
        self.clock_lbl.pack(side="right", padx=(16,0))
        self._tick_clock()

        # Status pill
        pill = tk.Frame(right, bg=C["card"], padx=10, pady=4)
        pill.pack(side="right")
        self.status_dot = tk.Label(pill, text="●", font=("Segoe UI",11),
                                   bg=C["card"], fg=C["gold"])
        self.status_dot.pack(side="left")
        self.status_lbl = tk.Label(pill, text="Loading model…",
                                   font=("Segoe UI",9), bg=C["card"], fg=C["muted"])
        self.status_lbl.pack(side="left", padx=(5,0))

        # Accent bar at bottom of topbar
        tk.Frame(self.root, bg=C["accent"], height=2).pack(fill="x")

    def _tick_clock(self):
        self.clock_lbl.config(text=datetime.datetime.now().strftime("%A, %d %b %Y  •  %H:%M:%S"))
        self.root.after(1000, self._tick_clock)

    # ── Main area: sidebar + chat ──────────────────────────────────
    def _build_main_area(self):
        main = tk.Frame(self.root, bg=C["bg"])
        main.pack(fill="both", expand=True)

        # Sidebar (left panel)
        self._sidebar = tk.Frame(main, bg=C["sidebar"], width=280)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)
        self._build_sidebar()

        # Thin divider
        tk.Frame(main, bg=C["border"], width=1).pack(side="left", fill="y")

        # Chat panel (right, fills rest)
        chat_panel = tk.Frame(main, bg=C["bg"])
        chat_panel.pack(side="left", fill="both", expand=True)
        self._build_chat(chat_panel)

    # ── Sidebar ────────────────────────────────────────────────────
    def _build_sidebar(self):
        sb = self._sidebar

        # ── Sidebar header ─────────────────────────────────────────
        hdr = tk.Frame(sb, bg=C["card"], pady=16)
        hdr.pack(fill="x")
        tk.Label(hdr, text="🤖", font=("Segoe UI Emoji",28),
                 bg=C["card"]).pack()
        tk.Label(hdr, text="AutoSense AI",
                 font=("Georgia",13,"bold"), bg=C["card"], fg=C["text"]).pack(pady=(4,0))
        tk.Label(hdr, text="AI Pricing Assistant",
                 font=("Segoe UI",9), bg=C["card"], fg=C["muted"]).pack()

        tk.Frame(sb, bg=C["border"], height=1).pack(fill="x", pady=8)

        # ── Progress tracker ───────────────────────────────────────
        tk.Label(sb, text="ESTIMATION PROGRESS",
                 font=("Segoe UI",8,"bold"), bg=C["sidebar"],
                 fg=C["muted2"]).pack(padx=16, anchor="w", pady=(4,8))

        self._prog_frame = tk.Frame(sb, bg=C["sidebar"])
        self._prog_frame.pack(fill="x", padx=16)
        self._prog_dots = []
        for i, lbl in enumerate(self.STEP_LABELS):
            row = tk.Frame(self._prog_frame, bg=C["sidebar"])
            row.pack(fill="x", pady=3)
            dot = tk.Label(row, text="○", font=("Segoe UI",14),
                           bg=C["sidebar"], fg=C["muted2"], width=2)
            dot.pack(side="left")
            tk.Label(row, text=lbl, font=("Segoe UI",11),
                     bg=C["sidebar"], fg=C["muted"]).pack(side="left", padx=(6,0))
            self._prog_dots.append(dot)

        tk.Frame(sb, bg=C["border"], height=1).pack(fill="x", padx=16, pady=14)

        # ── Quick actions ──────────────────────────────────────────
        tk.Label(sb, text="QUICK ACTIONS",
                 font=("Segoe UI",8,"bold"), bg=C["sidebar"],
                 fg=C["muted2"]).pack(padx=16, anchor="w", pady=(0,8))

        def sb_btn(parent, icon, label, cmd, color=C["text"]):
            f = tk.Frame(parent, bg=C["sidebar"], cursor="hand2")
            f.pack(fill="x", padx=12, pady=2)
            inner = tk.Frame(f, bg=C["card"], pady=8, padx=12)
            inner.pack(fill="x")
            tk.Label(inner, text=icon, font=("Segoe UI Emoji",14),
                     bg=C["card"]).pack(side="left")
            tk.Label(inner, text=label, font=("Segoe UI",11),
                     bg=C["card"], fg=color).pack(side="left", padx=(10,0))
            for w in (f, inner):
                w.bind("<Button-1>", lambda e: cmd())
                w.bind("<Enter>",    lambda e, wi=inner: wi.config(bg=C["card2"]))
                w.bind("<Leave>",    lambda e, wi=inner: wi.config(bg=C["card"]))
            return inner

        self._start_btn_frame = sb_btn(sb, "🚀", "Start Estimation", self._start, C["accent"])
        sb_btn(sb, "📄", "Export PDF",        self._export_pdf, C["gold"])
        sb_btn(sb, "🔄", "New Estimate",       self._restart)
        sb_btn(sb, "🗑️", "Clear Chat",         self._clear_chat)

        tk.Frame(sb, bg=C["border"], height=1).pack(fill="x", padx=16, pady=14)

        # ── Model info card ────────────────────────────────────────
        tk.Label(sb, text="MODEL INFO",
                 font=("Segoe UI",8,"bold"), bg=C["sidebar"],
                 fg=C["muted2"]).pack(padx=16, anchor="w", pady=(0,8))

        info_card = tk.Frame(sb, bg=C["card"], padx=14, pady=12)
        info_card.pack(fill="x", padx=12)

        def info_row(lbl, val, col=C["text2"]):
            r = tk.Frame(info_card, bg=C["card"])
            r.pack(fill="x", pady=2)
            tk.Label(r, text=lbl, font=("Segoe UI",9),
                     bg=C["card"], fg=C["muted"], width=12, anchor="w").pack(side="left")
            tk.Label(r, text=val, font=("Segoe UI",9,"bold"),
                     bg=C["card"], fg=col, anchor="w").pack(side="left")

        info_row("Algorithm",  "SVR")
        info_row("Kernel",     "RBF Non-Linear")
        info_row("Dataset",    "100 records")
        info_row("Features",   "5 inputs")
        info_row("Scaling",    "MinMax + Std")

        tk.Frame(sb, bg=C["border"], height=1).pack(fill="x", padx=16, pady=14)

        # ── Tips ───────────────────────────────────────────────────
        tk.Label(sb, text="TIPS",
                 font=("Segoe UI",8,"bold"), bg=C["sidebar"],
                 fg=C["muted2"]).pack(padx=16, anchor="w", pady=(0,6))

        tips = ["Type 'start' to begin", "Type 'help' for guidance",
                "Type 'export pdf' anytime", "Say 'hello' to chat!"]
        for tip in tips:
            tk.Label(sb, text=f"  › {tip}", font=("Segoe UI",9),
                     bg=C["sidebar"], fg=C["muted"], anchor="w").pack(fill="x", padx=14, pady=1)

    def _update_progress(self):
        step = self.state.step if self.state.active else -1
        for i, dot in enumerate(self._prog_dots):
            if not self.state.active or step == -1:
                dot.config(text="○", fg=C["muted2"])
            elif i < step:
                dot.config(text="✓", fg=C["green"])
            elif i == step:
                dot.config(text="●", fg=C["accent"])
            else:
                dot.config(text="○", fg=C["muted2"])

    # ── Chat panel ─────────────────────────────────────────────────
    def _build_chat(self, parent):
        # Grid layout: chat expands, input pinned at bottom
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=0)
        parent.grid_rowconfigure(2, weight=0)
        parent.grid_columnconfigure(0, weight=1)
        chat_wrap = tk.Frame(parent, bg=C["bg"])
        chat_wrap.grid(row=0, column=0, sticky="nsew")

        self.chat_text = tk.Text(
            chat_wrap,
            bg=C["bg"], fg=C["text"],
            font=("Segoe UI", 12),
            wrap="word", state="disabled",
            relief="flat", bd=0,
            padx=30, pady=20,
            insertbackground=C["text"],
            selectbackground=C["accent"],
            cursor="arrow", spacing3=8,
        )
        sb2 = tk.Scrollbar(chat_wrap, orient="vertical",
                           command=self.chat_text.yview,
                           bg=C["border"], troughcolor=C["bg"],
                           activebackground=C["border2"],
                           width=8, relief="flat")
        self.chat_text.config(yscrollcommand=sb2.set)
        self.chat_text.pack(side="left", fill="both", expand=True)
        sb2.pack(side="right", fill="y")

        # ── FIX: defer tag_config until widget is fully realized ───
        self.root.after(10, self._configure_tags)

        # Thin divider pinned below chat
        tk.Frame(parent, bg=C["border"], height=1).grid(row=1, column=0, sticky="ew")

        # ── Input panel pinned at bottom ───────────────────────────
        inp = tk.Frame(parent, bg=C["surface"], pady=14)
        inp.grid(row=2, column=0, sticky="ew")

        # Dropdown row (hidden until needed)
        self._combo_row = tk.Frame(inp, bg=C["surface"])
        self._combo_row.pack(fill="x", padx=30, pady=(0,8))

        self.combo_var = tk.StringVar()
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("AS.TCombobox",
                        fieldbackground=C["card"],
                        background=C["card2"],
                        foreground=C["text"],
                        selectbackground=C["accent"],
                        arrowcolor=C["text"],
                        bordercolor=C["border"])
        style.map("AS.TCombobox",
                  fieldbackground=[("readonly",C["card"])],
                  selectbackground=[("readonly",C["accent"])])

        self._combo = ttk.Combobox(
            self._combo_row,
            textvariable=self.combo_var,
            font=("Segoe UI",12),
            style="AS.TCombobox",
            state="readonly",
        )
        self._sel_btn = tk.Button(
            self._combo_row, text="✓  Confirm",
            font=("Segoe UI",11,"bold"),
            bg=C["green"], fg=C["bg"],
            activebackground=C["green2"],
            relief="flat", cursor="hand2",
            padx=18, pady=8,
            command=self._on_select,
        )
        # Hide combo widgets initially (entry doesn't exist yet, so call pack_forget directly)
        self._combo.pack_forget()
        self._sel_btn.pack_forget()

        # Entry row
        row = tk.Frame(inp, bg=C["surface"])
        row.pack(fill="x", padx=30)

        # Entry wrapper with border effect
        ew = tk.Frame(row, bg=C["border"], padx=1, pady=1)
        ew.pack(side="left", fill="x", expand=True)
        ei = tk.Frame(ew, bg=C["input_bg"])
        ei.pack(fill="both")

        self.entry = tk.Entry(
            ei,
            font=("Segoe UI",13),
            bg=C["input_bg"], fg=C["text"],
            insertbackground=C["accent"],
            relief="flat", bd=10,
        )
        self.entry.pack(fill="x", ipady=10)
        self.entry.bind("<Return>", self._on_send)
        self.entry.bind("<FocusIn>",  lambda e: ew.config(bg=C["accent"]))
        self.entry.bind("<FocusOut>", lambda e: ew.config(bg=C["border"]))

        # Send button
        self.send_btn = tk.Button(
            row, text="Send  ➤",
            font=("Segoe UI",12,"bold"),
            bg=C["accent"], fg=C["white"],
            activebackground=C["accent2"],
            activeforeground=C["white"],
            relief="flat", cursor="hand2",
            padx=26, pady=12,
            command=self._on_send,
        )
        self.send_btn.pack(side="right", padx=(12,0))

        # Bottom action bar
        act = tk.Frame(inp, bg=C["surface"])
        act.pack(fill="x", padx=30, pady=(10,0))

        def act_btn(text, cmd, fg=C["muted"], bg=C["card"]):
            b = tk.Button(act, text=text, font=("Segoe UI",10),
                          bg=bg, fg=fg, activebackground=C["card2"],
                          activeforeground=C["text"],
                          relief="flat", cursor="hand2",
                          padx=14, pady=6, command=cmd)
            b.pack(side="left", padx=(0,8))
            return b

        act_btn("🚀 Start", self._start, fg=C["accent"])
        act_btn("🔄 New",   self._restart)
        act_btn("🗑️ Clear", self._clear_chat)

        self.pdf_act = act_btn("📄 Export PDF", self._export_pdf, fg=C["muted"])
        self.pdf_act.pack_configure(side="right", padx=0)

        # Character hint
        tk.Label(act, text="Press Enter to send  •  Type 'help' for commands",
                 font=("Segoe UI",9), bg=C["surface"], fg=C["muted2"]).pack(side="right", padx=(0,12))

    # ── FIX: configure tags after widget is realized ───────────────
    def _configure_tags(self):
        self.chat_text.tag_config("bot_lbl",   fg=C["accent"],   font=("Segoe UI",10,"bold"))
        self.chat_text.tag_config("bot_txt",   fg=C["text"],     font=("Segoe UI",12), lmargin1=42, lmargin2=42, spacing1=2)
        self.chat_text.tag_config("bot_bold",  fg=C["accent2"],  font=("Segoe UI",12,"bold"), lmargin1=42, lmargin2=42)
        self.chat_text.tag_config("usr_lbl",   fg=C["gold"],     font=("Segoe UI",10,"bold"))
        self.chat_text.tag_config("usr_txt",   fg="#a5d8ff",     font=("Segoe UI",12), lmargin1=42, lmargin2=42, spacing1=2)
        self.chat_text.tag_config("hint",      fg=C["muted"],    font=("Segoe UI",10,"italic"), lmargin1=42)
        self.chat_text.tag_config("divider",   fg=C["border"],   font=("Segoe UI",9))
        self.chat_text.tag_config("sum_lbl",   fg=C["muted"],    font=("Segoe UI",11), lmargin1=52)
        self.chat_text.tag_config("sum_val",   fg=C["text"],     font=("Segoe UI",11,"bold"), lmargin1=52)
        self.chat_text.tag_config("price_big", fg=C["green"],    font=("Segoe UI",22,"bold"), lmargin1=52, spacing1=6, spacing3=6)
        self.chat_text.tag_config("typing",    fg=C["muted"],    font=("Segoe UI",11,"italic"), lmargin1=42)

    # ── Combo helpers ───────────────────────────────────────────────
    def _show_combo(self, values):
        self._combo["values"] = values
        self.combo_var.set(values[0])
        self._combo.pack(side="left", fill="x", expand=True, padx=(0,10))
        self._sel_btn.pack(side="left")
        self.entry.config(state="disabled")

    def _hide_combo(self):
        self._combo.pack_forget()
        self._sel_btn.pack_forget()
        self.entry.config(state="normal")

    # ── Model load ─────────────────────────────────────────────────
    def _load_thread(self):
        self.mm.load()
        self.root.after(0, self._on_loaded)

    def _on_loaded(self):
        if self.mm.loaded:
            self.status_dot.config(fg=C["green"])
            self.status_lbl.config(text="Model Ready", fg=C["green"])
            self._greet()
        else:
            self.status_dot.config(fg=C["red"])
            self.status_lbl.config(text="Model Error", fg=C["red"])
            self._bot("⚠️  Could not load model files.\n\n" + self.mm.error)

    # ── Chat writers ───────────────────────────────────────────────
    def _bot(self, text, delay=0):
        if delay:
            self.root.after(delay, lambda: self._bot(text))
            return
        self.chat_log.append(("bot", text))
        ct = self.chat_text
        ct.config(state="normal")
        ct.insert("end", "🤖  AutoSense  ", "bot_lbl")
        parts = re.split(r"\*\*(.+?)\*\*", text)
        for i, part in enumerate(parts):
            ct.insert("end", part, "bot_bold" if i % 2 else "bot_txt")
        ct.insert("end", "\n\n")
        ct.config(state="disabled")
        ct.see("end")

    def _usr(self, text):
        self.chat_log.append(("user", text))
        ct = self.chat_text
        ct.config(state="normal")
        ct.insert("end", "👤  You  ", "usr_lbl")
        ct.insert("end", text + "\n\n", "usr_txt")
        ct.config(state="disabled")
        ct.see("end")

    def _hint(self, text):
        ct = self.chat_text
        ct.config(state="normal")
        ct.insert("end", "    " + text + "\n\n", "hint")
        ct.config(state="disabled")
        ct.see("end")

    def _divider(self):
        ct = self.chat_text
        ct.config(state="normal")
        ct.insert("end", "\n    " + "─" * 72 + "\n\n", "divider")
        ct.config(state="disabled")

    def _typing_start(self):
        if self._typing_id:
            self.root.after_cancel(self._typing_id)
        ct = self.chat_text
        ct.config(state="normal")
        ct.insert("end", "🤖  AutoSense  ", "bot_lbl")
        ct.insert("end", "is analysing…  ⏳\n\n", "typing")
        ct.config(state="disabled")
        ct.see("end")

    def _clear_chat(self):
        self.chat_text.config(state="normal")
        self.chat_text.delete("1.0", "end")
        self.chat_text.config(state="disabled")
        self.chat_log.clear()
        self._bot("Chat cleared! Type **start** to begin a new estimation, or just chat. 😊")

    # ── Greeting ───────────────────────────────────────────────────
    def _greet(self):
        h   = datetime.datetime.now().hour
        tod = "morning" if h < 12 else "afternoon" if h < 18 else "evening"
        self._divider()
        self._bot(
            f"Good {tod}! 👋  Welcome to **AutoSense AI** — your intelligent used car pricing assistant.\n\n"
            "I'm powered by a **Support Vector Regression (SVR)** model with an RBF non-linear kernel, "
            "trained on 100 real used-car records.\n\n"
            "Type **start** to estimate a car's market price, or just say **hello** — I love to chat! 😊"
        )
        self._hint("Quick start: type 'start'  •  Need help? type 'help'  •  Export: type 'export pdf'")

    # ── Conversation flow ──────────────────────────────────────────
    def _start(self):
        self.state.reset()
        self.state.active = True
        self._update_progress()
        self._divider()
        self._bot(
            "Let's estimate the price of your used car! 🚗\n\n"
            "I'll ask you **5 quick questions** about the vehicle.\n"
            "Watch the progress tracker on the left as we go through each step."
        )
        self._ask()

    def _ask(self):
        key = self.state.key
        if not key:
            return
        self._update_progress()
        title, hint = self.PROMPTS[key]
        self._bot(title)
        self._hint(hint)
        if key == "brand":
            self._hide_combo()
            self._show_combo(BRANDS)
        elif key == "fuel":
            self._hide_combo()
            self._show_combo(FUEL_TYPES)
        else:
            self._hide_combo()
            self.entry.focus_set()

    def _validate(self, text):
        key = self.state.key
        try:
            if key == "age":
                v = float(text)
                if not (0 <= v <= 60): raise ValueError("Age must be 0–60 years.")
                self.state.data["age"] = v
            elif key == "mileage":
                v = float(text.replace(",","").replace(" ",""))
                if not (0 <= v <= 2_000_000): raise ValueError("Enter a mileage between 0 and 2,000,000 km.")
                self.state.data["mileage"] = v
            elif key == "engine":
                v = float(text)
                if not (0.5 <= v <= 12): raise ValueError("Engine size must be 0.5–12 L.")
                self.state.data["engine"] = v
            else:
                return False, "Use the dropdown."
        except ValueError as e:
            return False, str(e)
        return True, ""

    def _on_select(self):
        key = self.state.key
        val = self.combo_var.get()
        if not val: return
        em = BRAND_EMOJI.get(val, FUEL_EMOJI.get(val, ""))
        self._usr(f"{em} {val}")
        self.state.data[key] = val
        self.state.next()
        self._hide_combo()
        if not self.state.done():
            self._ask()
        else:
            self._run_prediction()

    def _run_prediction(self):
        self._update_progress()
        self._typing_start()
        self.root.update()

        def _worker():
            time.sleep(0.8)
            try:
                d = self.state.data
                p = self.mm.predict(d["age"], d["mileage"], d["engine"], d["brand"], d["fuel"])
                self.last_data  = dict(d)
                self.last_price = p
                self.root.after(0, lambda: self._show_result(d, p))
            except Exception as e:
                self.root.after(0, lambda: self._bot(f"⚠️  Prediction error: {e}"))
                self.state.reset()
                self._update_progress()

        threading.Thread(target=_worker, daemon=True).start()

    def _show_result(self, d, price):
        self._divider()
        ct = self.chat_text
        ct.config(state="normal")
        ct.insert("end", "🤖  AutoSense  ", "bot_lbl")
        ct.insert("end", "Vehicle analysis complete! Here's your report:\n\n", "bot_txt")

        rows = [
            ("🗓️  Car Age",   f"{int(d['age'])} years"),
            ("🛣️  Mileage",   f"{int(d['mileage']):,} km"),
            ("⚙️  Engine",    f"{d['engine']} L"),
            ("🏷️  Brand",     f"{BRAND_EMOJI.get(d['brand'],'')} {d['brand']}"),
            ("⛽  Fuel Type", f"{FUEL_EMOJI.get(d['fuel'],'')} {d['fuel']}"),
        ]
        for lbl, val in rows:
            ct.insert("end", f"    {lbl:<24}", "sum_lbl")
            ct.insert("end", f"{val}\n", "sum_val")

        ct.insert("end", "\n")
        ct.insert("end", "    💰  Estimated Market Price\n", "bot_txt")
        ct.insert("end", f"    $ {price:,.2f}  USD\n\n", "price_big")
        ct.config(state="disabled")
        ct.see("end")

        self._divider()
        self._bot(
            "Your AI-powered price estimate is ready! 🎉\n\n"
            "Click **📄 Export PDF** in the sidebar or action bar to download a professional report.\n"
            "Type **start** or click **🚀 Start Estimation** to price another car.",
            delay=300
        )

        self.pdf_act.config(fg=C["gold"], font=("Segoe UI",10,"bold"))
        self.state.reset()
        self._update_progress()

    # ── Send handler ───────────────────────────────────────────────
    def _on_send(self, event=None):
        text = self.entry.get().strip()
        if not text: return
        self.entry.delete(0, "end")
        self._usr(text)
        lo = text.lower()

        if re.search(r"\b(export|pdf|report|download)\b", lo):
            self._export_pdf(); return

        if re.search(r"\b(start|begin|go|estimate|new estimate)\b", lo):
            if not self.mm.loaded:
                self._bot("⚠️  Model is still loading. Please wait a moment.")
                return
            self._start(); return

        if re.search(r"\b(restart|reset|clear)\b", lo):
            self._restart(); return

        if self.state.active and self.state.key in ("age","mileage","engine"):
            ok, err = self._validate(text)
            if not ok:
                self._bot(f"⚠️  {err}")
            else:
                self.state.next()
                if not self.state.done():
                    self._ask()
                else:
                    self._run_prediction()
            return

        resp = get_small_talk(text)
        if resp:
            self._bot(resp); return

        if not self.mm.loaded:
            self._bot("⚠️  Model not loaded yet. Please wait."); return

        self._bot(
            "I didn't quite catch that. 🤔  Here's what I can do:\n\n"
            "• Type **start** — estimate a car price\n"
            "• Type **help** — see all commands\n"
            "• Type **export pdf** — download a report\n"
            "• Type **hello** — just chat! 😊"
        )

    # ── Export PDF ─────────────────────────────────────────────────
    def _export_pdf(self):
        if not PDF_OK:
            messagebox.showerror("Missing Library",
                "reportlab is not installed.\n\nRun:  pip install reportlab")
            return
        if self.last_price is None:
            messagebox.showinfo("No Estimate",
                "Please estimate a car price first, then export the report.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files","*.pdf")],
            initialfile=f"AutoSense_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
            title="Save PDF Report",
        )
        if not path: return
        try:
            export_pdf(self.last_data, self.last_price, self.chat_log, path)
            self._bot(f"📄  PDF report saved successfully!\n\n📁  {path}")
            messagebox.showinfo("PDF Saved", f"Saved to:\n{path}")
        except Exception as e:
            messagebox.showerror("PDF Error", str(e))
            self._bot(f"⚠️  PDF export failed: {e}")

    # ── Restart ────────────────────────────────────────────────────
    def _restart(self):
        self.state.reset()
        self._update_progress()
        self._hide_combo()
        self.entry.config(state="normal")
        self._divider()
        if self.mm.loaded:
            self._bot("Ready for a new estimate! 🔄\n\nType **start** or click **🚀 Start Estimation** in the sidebar.")
        else:
            self._bot("⚠️  Model files not found. Please add .pkl files and restart the app.")


# ══════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()
    AutoSenseApp(root)
    root.mainloop()