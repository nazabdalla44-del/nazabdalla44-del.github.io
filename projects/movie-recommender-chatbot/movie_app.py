"""Movie recommendation chatbot - single-file tkinter desktop app (dark theme)."""
import json
import pickle
import re
import threading
import tkinter as tk
from pathlib import Path

import numpy as np

# Put the unzipped "tmdb_chatbot_artifacts" folder next to this file
ARTIFACTS_DIR = Path(__file__).resolve().parent / "tmdb_chatbot_artifacts"
OVERVIEW_TRUNCATE_LEN = 220
TOP_N = 5
THINK_DELAY_MS = 500

# ---------------------------------------------------------------- theme ----
BG = "#0f1117"
CARD = "#1a1d29"
BORDER = "#2a2f3e"
ACCENT = "#6366f1"
ACCENT_HOVER = "#7679f5"
TEXT = "#e4e6eb"
MUTED = "#9ca3af"
GOLD = "#fbbf24"
WHITE = "#ffffff"
FONT = "Segoe UI"

ANYTHING_WORDS = (
    "anything", "surprise me", "no preference", "don't care", "dont care",
    "doesn't matter", "doesnt matter", "whatever", "i don't mind", "i dont mind",
)


def mentions_anything(text):
    t = text.lower()
    return any(w in t for w in ANYTHING_WORDS)


def is_reset(text):
    return text.strip().lower() in ("reset", "start over", "restart")


def is_more(text):
    return text.strip().lower() in ("more", "show more", "more?", "more please", "give me more")


def is_why(text):
    return text.strip().lower() in ("why", "why?", "why these", "why those", "explain")


def parse_rating_preference(text):
    if mentions_anything(text):
        return None
    t = text.lower()
    if any(w in t for w in ("high", "top", "best", "great", "excellent", "well rated", "well-rated", "good")):
        return 7.0
    match = re.search(r"(\d+(\.\d+)?)", t)
    if match:
        return float(match.group(1))
    return None


def parse_runtime_preference(text):
    if mentions_anything(text):
        return None, None
    t = text.lower()
    if any(w in t for w in ("short", "quick", "brief")):
        return None, 100.0
    if any(w in t for w in ("long", "lengthy", "epic")):
        return 130.0, None
    match = re.search(r"(\d+)", t)
    if match:
        return None, float(match.group(1))
    return None, None


def round_rect(canvas, x1, y1, x2, y2, radius=14, **kwargs):
    points = [
        x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
        x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
        x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


# ---------------------------------------------------------- recommender ----
class MovieRecommender:
    def __init__(self):
        self.model = None
        self.genre_binarizer = None
        self.genre_confidence = None
        self.movies = None
        self.config = None
        self.all_genres = []
        self.synonyms = {}
        self._genre_index = {}
        self._genre_masks = {}
        self._genre_keys_sorted = []
        self._synonym_keys_sorted = []

    def load(self):
        import tensorflow as tf

        if not ARTIFACTS_DIR.is_dir():
            raise FileNotFoundError(f"Artifacts folder not found: {ARTIFACTS_DIR}")

        with open(ARTIFACTS_DIR / "config.json", "r", encoding="utf-8") as f:
            self.config = json.load(f)
        self.all_genres = self.config["all_genres"]
        self.synonyms = {k.lower(): v for k, v in self.config["synonyms"].items()}

        with open(ARTIFACTS_DIR / "genre_binarizer.pkl", "rb") as f:
            self.genre_binarizer = pickle.load(f)

        self.genre_confidence = np.load(ARTIFACTS_DIR / "genre_confidence.npy")

        with open(ARTIFACTS_DIR / "movies_clean.pkl", "rb") as f:
            self.movies = pickle.load(f)

        if len(self.genre_confidence) != len(self.movies):
            raise ValueError(
                "Data mismatch: genre_confidence.npy has "
                f"{len(self.genre_confidence)} rows but movies_clean.pkl has "
                f"{len(self.movies)} rows. These files must come from the same "
                "training run."
            )

        self.movies = self.movies.reset_index(drop=True)
        self.movies["genre_list"] = self.movies["genres"].fillna("").apply(
            lambda s: [g.strip() for g in s.split(",") if g.strip()]
        )

        popularity = self.movies["popularity"].astype(float)
        pop_min, pop_max = popularity.min(), popularity.max()
        span = pop_max - pop_min
        self.movies["norm_popularity"] = (
            (popularity - pop_min) / span if span > 0 else 0.0
        )

        self.model = tf.keras.models.load_model(ARTIFACTS_DIR / "movie_genre_model.keras")

        self._genre_index = {g: i for i, g in enumerate(self.genre_binarizer.classes_)}
        self._genre_keys_sorted = sorted(self.all_genres, key=len, reverse=True)
        self._synonym_keys_sorted = sorted(self.synonyms.keys(), key=len, reverse=True)
        self._genre_masks = {
            g: np.array([g in gl for gl in self.movies["genre_list"]])
            for g in self.all_genres
        }

    def extract_genre(self, text):
        text_lower = text.lower()
        for genre in self._genre_keys_sorted:
            if genre.lower() in text_lower:
                return genre
        for synonym in self._synonym_keys_sorted:
            if synonym in text_lower:
                return self.synonyms[synonym]
        return None

    def query_movies(self, genre, min_rating=None, min_runtime=None, max_runtime=None,
                      offset=0, top_n=TOP_N):
        genre_idx = self._genre_index[genre]
        subset = self.movies[self._genre_masks[genre]]
        if min_rating is not None:
            subset = subset[subset["vote_average"] >= min_rating]
        if min_runtime is not None:
            subset = subset[subset["runtime"] >= min_runtime]
        if max_runtime is not None:
            subset = subset[(subset["runtime"] <= max_runtime) & (subset["runtime"] > 0)]
        if subset.empty:
            return [], False, 0

        row_idx = subset.index.to_numpy()
        confidence = self.genre_confidence[row_idx, genre_idx]
        vote_average = subset["vote_average"].to_numpy(dtype=float)
        norm_popularity = subset["norm_popularity"].to_numpy(dtype=float)

        score = 0.5 * confidence + 0.3 * (vote_average / 10.0) + 0.2 * norm_popularity
        subset = subset.assign(score=score, confidence=confidence)
        ranked = subset.sort_values("score", ascending=False)
        total = len(ranked)
        page = ranked.iloc[offset: offset + top_n]

        results = []
        for _, row in page.iterrows():
            overview = row["overview"] or ""
            if len(overview) > OVERVIEW_TRUNCATE_LEN:
                overview = overview[:OVERVIEW_TRUNCATE_LEN].rsplit(" ", 1)[0] + "..."
            results.append({
                "title": row["title"],
                "rating": float(row["vote_average"]),
                "overview": overview,
                "runtime": float(row["runtime"]),
                "match": float(row["confidence"]),
            })
        has_more = offset + top_n < total
        return results, has_more, total


# --------------------------------------------------------------- widgets ----
class PillButton(tk.Canvas):
    """Rounded pill-shaped button with a hover effect."""

    def __init__(self, parent, text, command, bg_color=CARD, hover_color=BORDER,
                 fg_color=TEXT, font_size=9, bold=False, padx=14, pady=8):
        font = (FONT, font_size, "bold" if bold else "normal")
        tmp = tk.Label(parent, text=text, font=font)
        tmp.update_idletasks()
        w = tmp.winfo_reqwidth() + padx * 2
        h = tmp.winfo_reqheight() + pady * 2
        tmp.destroy()

        super().__init__(parent, width=w, height=h, bg=parent["bg"], highlightthickness=0, cursor="hand2")
        self.command = command
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.enabled = True
        self._shape = round_rect(self, 1, 1, w - 1, h - 1, radius=h // 2, fill=bg_color, outline=BORDER)
        self.create_text(w / 2, h / 2, text=text, fill=fg_color, font=font)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _on_enter(self, _event):
        if self.enabled:
            self.itemconfig(self._shape, fill=self.hover_color)

    def _on_leave(self, _event):
        self.itemconfig(self._shape, fill=self.bg_color)

    def _on_click(self, _event):
        if self.enabled:
            self.command()

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self.itemconfig(self._shape, fill=self.bg_color if enabled else BORDER)


class MatchPill(tk.Canvas):
    """Small non-interactive rounded badge showing the match percentage."""

    def __init__(self, parent, match_fraction):
        pct = round(match_fraction * 100)
        text = f"{pct}% match"
        font = (FONT, 8, "bold")
        tmp = tk.Label(parent, text=text, font=font)
        tmp.update_idletasks()
        w = tmp.winfo_reqwidth() + 18
        h = tmp.winfo_reqheight() + 8
        tmp.destroy()

        super().__init__(parent, width=w, height=h, bg=CARD, highlightthickness=0)
        round_rect(self, 0, 0, w, h, radius=h // 2, fill=ACCENT, outline=ACCENT)
        self.create_text(w / 2, h / 2, text=text, fill=WHITE, font=font)


class RecommendationCard(tk.Frame):
    def __init__(self, parent, movie):
        super().__init__(parent, bg=CARD, highlightbackground=BORDER, highlightthickness=1,
                          bd=0, padx=14, pady=12)

        top = tk.Frame(self, bg=CARD)
        top.pack(fill="x")
        tk.Label(top, text=movie["title"], bg=CARD, fg=TEXT, font=(FONT, 12, "bold"),
                  anchor="w", justify="left", wraplength=380).pack(side="left", fill="x", expand=True)
        MatchPill(top, movie["match"]).pack(side="right", padx=(8, 0))

        stars_row = tk.Frame(self, bg=CARD)
        stars_row.pack(fill="x", pady=(6, 4), anchor="w")
        filled = max(0, min(5, round(movie["rating"] / 2)))
        star_text = "\u2605" * filled + "\u2606" * (5 - filled)
        tk.Label(stars_row, text=star_text, bg=CARD, fg=GOLD, font=(FONT, 11)).pack(side="left")
        tk.Label(stars_row, text=f"  {movie['rating']:.1f}/10   \u00b7   {int(movie['runtime'])} min",
                 bg=CARD, fg=MUTED, font=(FONT, 9)).pack(side="left")

        tk.Label(self, text=movie["overview"], bg=CARD, fg=MUTED, font=(FONT, 9),
                  anchor="w", justify="left", wraplength=460).pack(fill="x", pady=(2, 0), anchor="w")


# ------------------------------------------------------------------ app ----
class MovieApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Recommender")
        self.root.geometry("820x760")
        self.root.minsize(600, 520)
        self.root.configure(bg=BG)

        self.recommender = MovieRecommender()

        # conversation state
        self.state = "idle"  # idle | await_rating | await_runtime
        self.pending_genre = None
        self.pending_min_rating = None
        self.last_query = None
        self.last_offset = 0
        self.last_results = []
        self.last_genre = None

        self._typing_row = None
        self._typing_canvas = None
        self._typing_text_id = None
        self._typing_job = None

        self._build_header()
        self._build_genre_row()
        self._build_chat_area()
        self._build_input_row()

        self._add_bot_bubble("Hi! I'm loading movie data \u2014 I'll be ready in a moment...")

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        threading.Thread(target=self._load_in_background, daemon=True).start()

    # ---- layout ----
    def _build_header(self):
        header = tk.Frame(self.root, bg=CARD, height=64)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        tk.Label(header, text="\U0001F3AC  Movie Recommender", bg=CARD, fg=TEXT,
                 font=(FONT, 15, "bold")).pack(side="left", padx=18)

        self.count_var = tk.StringVar(value="Loading\u2026")
        tk.Label(header, textvariable=self.count_var, bg=CARD, fg=MUTED,
                 font=(FONT, 9)).pack(side="right", padx=18)

        tk.Frame(self.root, bg=BORDER, height=1).pack(fill="x")

    def _build_genre_row(self):
        self.genre_row = tk.Frame(self.root, bg=BG)
        self.genre_row.pack(fill="x", padx=14, pady=(10, 4))

    def _build_chat_area(self):
        container = tk.Frame(self.root, bg=BG)
        container.pack(fill="both", expand=True, padx=0, pady=(4, 4))

        self.canvas = tk.Canvas(container, bg=BG, highlightthickness=0)
        scrollbar = tk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.scroll_frame = tk.Frame(self.canvas, bg=BG)

        self.scroll_frame.bind(
            "<Configure>",
            lambda _e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True, padx=(14, 0))
        scrollbar.pack(side="right", fill="y")

        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _build_input_row(self):
        hint = tk.Label(self.root, text='Try: a genre like "horror", "surprise me", "more", "why?", or "reset"',
                         bg=BG, fg=MUTED, font=(FONT, 8))
        hint.pack(fill="x", padx=16, pady=(0, 4), anchor="w")

        row = tk.Frame(self.root, bg=BG)
        row.pack(fill="x", padx=14, pady=(0, 14))

        self.entry = tk.Entry(row, bg=CARD, fg=TEXT, insertbackground=TEXT, relief="flat",
                               font=(FONT, 11), highlightthickness=1,
                               highlightbackground=BORDER, highlightcolor=ACCENT,
                               disabledbackground=CARD, disabledforeground=MUTED,
                               state="disabled")
        self.entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))
        self.entry.bind("<Return>", lambda _e: self.on_send())

        self.send_button = PillButton(row, "Send", self.on_send, bg_color=ACCENT,
                                       hover_color=ACCENT_HOVER, fg_color=WHITE, bold=True,
                                       padx=20, pady=10)
        self.send_button.set_enabled(False)
        self.send_button.pack(side="left")

    # ---- loading ----
    def _load_in_background(self):
        try:
            self.recommender.load()
        except Exception as exc:
            self.root.after(0, self._on_load_error, exc)
            return
        self.root.after(0, self._on_load_success)

    def _on_load_success(self):
        self.count_var.set(f"{len(self.recommender.movies):,} movies loaded")
        self.entry.config(state="normal")
        self.send_button.set_enabled(True)
        self._build_genre_buttons()
        self._add_bot_bubble(
            "I'm ready! Tell me what kind of movie you're in the mood for "
            "(e.g. \"something scary\" or \"a funny sci-fi movie\"), or tap a genre below."
        )
        self.entry.focus_set()

    def _on_load_error(self, exc):
        self.count_var.set("Failed to load")
        self._add_bot_bubble(f"Sorry, I couldn't start up: {exc}")

    def _build_genre_buttons(self):
        columns = 5
        for i, genre in enumerate(self.recommender.all_genres):
            btn = PillButton(self.genre_row, genre, lambda g=genre: self.on_genre_button(g))
            btn.grid(row=i // columns, column=i % columns, padx=4, pady=4, sticky="w")

    def on_genre_button(self, genre):
        self.entry.delete(0, "end")
        self.entry.insert(0, f"Show me some {genre} movies")
        self.on_send()

    # ---- chat rendering ----
    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _scroll_to_bottom(self):
        self.root.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def _add_bubble(self, text, is_user):
        row = tk.Frame(self.scroll_frame, bg=BG)
        row.pack(fill="x", pady=4, padx=10)

        bg = ACCENT if is_user else CARD
        fg = WHITE if is_user else TEXT
        wrap = 420

        tmp = tk.Label(row, text=text, font=(FONT, 10), wraplength=wrap, justify="left")
        tmp.update_idletasks()
        req_w = min(tmp.winfo_reqwidth(), wrap) + 28
        req_h = tmp.winfo_reqheight() + 20
        tmp.destroy()

        canvas = tk.Canvas(row, width=req_w, height=req_h, bg=BG, highlightthickness=0)
        round_rect(canvas, 1, 1, req_w - 1, req_h - 1, radius=14, fill=bg, outline=bg)
        canvas.create_text(req_w / 2, req_h / 2, text=text, fill=fg, font=(FONT, 10),
                            width=wrap, justify="left")
        canvas.pack(side="right" if is_user else "left", anchor="e" if is_user else "w")

        self._scroll_to_bottom()

    def _add_user_bubble(self, text):
        self._add_bubble(text, is_user=True)

    def _add_bot_bubble(self, text):
        self._add_bubble(text, is_user=False)

    def _add_cards(self, movies):
        for movie in movies:
            row = tk.Frame(self.scroll_frame, bg=BG)
            row.pack(fill="x", padx=10, pady=4)
            RecommendationCard(row, movie).pack(fill="x")
        self._scroll_to_bottom()

    def _clear_chat(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

    # ---- typing indicator ----
    def _show_typing(self):
        row = tk.Frame(self.scroll_frame, bg=BG)
        row.pack(fill="x", pady=4, padx=10, anchor="w")
        canvas = tk.Canvas(row, width=60, height=36, bg=BG, highlightthickness=0)
        round_rect(canvas, 1, 1, 59, 35, radius=14, fill=CARD, outline=CARD)
        text_id = canvas.create_text(30, 18, text="\u2022", fill=MUTED, font=(FONT, 14, "bold"))
        canvas.pack(side="left", anchor="w")

        self._typing_row = row
        self._typing_canvas = canvas
        self._typing_text_id = text_id
        self._typing_frame_idx = 0
        self._animate_typing()
        self._scroll_to_bottom()

    def _animate_typing(self):
        if self._typing_canvas is None:
            return
        frames = ["\u2022", "\u2022 \u2022", "\u2022 \u2022 \u2022"]
        self._typing_frame_idx = (self._typing_frame_idx + 1) % len(frames)
        self._typing_canvas.itemconfig(self._typing_text_id, text=frames[self._typing_frame_idx])
        self._typing_job = self.root.after(350, self._animate_typing)

    def _hide_typing(self):
        if self._typing_job is not None:
            self.root.after_cancel(self._typing_job)
            self._typing_job = None
        if self._typing_row is not None:
            self._typing_row.destroy()
            self._typing_row = None
            self._typing_canvas = None

    # ---- send / conversation ----
    def on_send(self):
        text = self.entry.get().strip()
        if not text:
            return
        self.entry.delete(0, "end")
        self._add_user_bubble(text)
        self._handle_message(text)

    def _handle_message(self, text):
        if is_reset(text):
            self._do_reset()
            return
        if is_more(text):
            self._do_more()
            return
        if is_why(text):
            self._do_why()
            return

        if self.state == "await_rating":
            self._handle_rating_answer(text)
            return
        if self.state == "await_runtime":
            self._handle_runtime_answer(text)
            return

        genre = self.recommender.extract_genre(text)
        if genre is None:
            self._add_bot_bubble(
                "I couldn't tell which genre you mean. Try mentioning a genre like "
                "Action, Comedy, or Horror, or a word like \"scary\" or \"funny\"."
            )
            return

        self.pending_genre = genre
        if mentions_anything(text):
            self._run_query(genre, min_rating=None, min_runtime=None, max_runtime=None)
            return

        self.state = "await_rating"
        self._add_bot_bubble(
            f"Great choice \u2014 {genre}! Any rating preference? "
            '(e.g. "highly rated", or say "anything")'
        )

    def _handle_rating_answer(self, text):
        self.pending_min_rating = parse_rating_preference(text)
        self.state = "await_runtime"
        self._add_bot_bubble('Got it. How about runtime \u2014 short, long, or anything goes?')

    def _handle_runtime_answer(self, text):
        min_runtime, max_runtime = parse_runtime_preference(text)
        genre = self.pending_genre
        min_rating = self.pending_min_rating
        self.state = "idle"
        self._run_query(genre, min_rating, min_runtime, max_runtime)

    def _run_query(self, genre, min_rating, min_runtime, max_runtime):
        self.last_query = dict(genre=genre, min_rating=min_rating,
                                min_runtime=min_runtime, max_runtime=max_runtime)
        self.last_offset = 0
        self._show_typing()
        self.root.after(THINK_DELAY_MS, lambda: self._deliver_results(offset=0, append=False))

    def _do_more(self):
        if not self.last_query:
            self._add_bot_bubble("I don't have a previous search yet \u2014 tell me a genre first!")
            return
        self._show_typing()
        new_offset = self.last_offset + TOP_N
        self.root.after(THINK_DELAY_MS, lambda: self._deliver_results(offset=new_offset, append=True))

    def _do_why(self):
        if not self.last_results:
            self._add_bot_bubble("I haven't recommended anything yet \u2014 ask me for a genre first!")
            return
        top = self.last_results[0]
        genre = self.last_query["genre"] if self.last_query else "that genre"
        self._add_bot_bubble(
            f"I ranked these using genre-match confidence, audience rating, and popularity. "
            f"My top pick, \"{top['title']}\", is a {round(top['match'] * 100)}% match for "
            f"{genre}, rated {top['rating']:.1f}/10."
        )

    def _do_reset(self):
        self.state = "idle"
        self.pending_genre = None
        self.pending_min_rating = None
        self.last_query = None
        self.last_offset = 0
        self.last_results = []
        self._clear_chat()
        self._add_bot_bubble(
            "All reset! Tell me what kind of movie you're in the mood for, or tap a genre below."
        )

    def _deliver_results(self, offset, append):
        query = self.last_query
        results, has_more, _total = self.recommender.query_movies(
            query["genre"], query["min_rating"], query["min_runtime"], query["max_runtime"],
            offset=offset, top_n=TOP_N,
        )
        self._hide_typing()

        if not results:
            if append:
                self._add_bot_bubble("That's all I've got for this search!")
            else:
                self._add_bot_bubble(
                    f"I couldn't find any {query['genre']} movies matching those preferences. "
                    'Try "reset" to start over.'
                )
            return

        self.last_offset = offset
        if append:
            self.last_results = self.last_results + results
            self._add_bot_bubble("Here are a few more:")
        else:
            self.last_results = results
            self._add_bot_bubble(f"Here are some {query['genre']} movies you might like:")

        self._add_cards(results)

        if has_more:
            self._add_bot_bubble('Say "more" for more picks, or "why?" to see why I picked these.')
        else:
            self._add_bot_bubble('That\'s all I found for this search! Say "reset" to start a new one.')

    def _on_close(self):
        if self._typing_job is not None:
            self.root.after_cancel(self._typing_job)
        self.root.destroy()


def main():
    root = tk.Tk()
    MovieApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
