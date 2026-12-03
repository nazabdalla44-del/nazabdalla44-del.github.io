import os
import tempfile
import tkinter as tk
from tkinter import messagebox
from tkinter.ttk import Progressbar

import numpy as np
from PIL import Image, ImageDraw, ImageTk
from tensorflow import keras

from preprocessing import prepare_drawing


MODEL_PATH = "mnist_model.keras"


class MnistTkinterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MNIST Digit Predictor")
        self.root.geometry("1200x900")
        self.root.configure(bg="#f2f2f2")

        self.model = keras.models.load_model(MODEL_PATH)
        self._build_ui()

    def _build_ui(self):
        self.main_frame = tk.Frame(self.root, bg="#f2f2f2")
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=16, pady=16)

        self.left_frame = tk.Frame(self.main_frame, bg="#f2f2f2")
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 16))

        self.canvas = tk.Canvas(self.left_frame, width=280, height=280, bg="black", highlightthickness=2, highlightbackground="#333")
        self.canvas.pack(pady=(0, 10))
        self.canvas.bind("<Button-1>", self._start_draw)
        self.canvas.bind("<B1-Motion>", self._draw)
        self.canvas.bind("<ButtonRelease-1>", self._end_draw)

        self.button_frame = tk.Frame(self.left_frame, bg="#f2f2f2")
        self.button_frame.pack(fill=tk.X)
        tk.Button(self.button_frame, text="Predict", width=14, command=self._predict).pack(side=tk.LEFT, padx=(0, 8))
        tk.Button(self.button_frame, text="Clear", width=14, command=self._clear_canvas).pack(side=tk.LEFT)

        self.result_var = tk.StringVar(value="")
        self.confidence_var = tk.StringVar(value="")
        self.info_label = tk.Label(self.left_frame, textvariable=self.result_var, font=("Segoe UI", 16, "bold"), bg="#f2f2f2")
        self.info_label.pack(anchor=tk.W, pady=(12, 4))
        self.confidence_label = tk.Label(self.left_frame, textvariable=self.confidence_var, font=("Segoe UI", 12), bg="#f2f2f2")
        self.confidence_label.pack(anchor=tk.W)

        self.bar_frame = tk.Frame(self.left_frame, bg="#f2f2f2")
        self.bar_frame.pack(fill=tk.X, pady=(12, 0))
        self.bars = []
        for digit in range(10):
            row = tk.Frame(self.bar_frame, bg="#f2f2f2")
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=f"{digit}", width=2, anchor=tk.W, bg="#f2f2f2").pack(side=tk.LEFT)
            bar = Progressbar(row, orient=tk.HORIZONTAL, length=220, mode="determinate", maximum=100)
            bar.pack(side=tk.LEFT, padx=(6, 6))
            value_label = tk.Label(row, text="0.00%", width=8, anchor=tk.W, bg="#f2f2f2")
            value_label.pack(side=tk.LEFT)
            self.bars.append((bar, value_label))

        self.image_frame = tk.LabelFrame(self.main_frame, text="28x28 model input", bg="#f2f2f2", padx=10, pady=10)
        self.image_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.model_image_label = tk.Label(self.image_frame, bg="black")
        self.model_image_label.pack()

        self.network_frame = tk.LabelFrame(self.main_frame, text="Network view", bg="#f2f2f2", padx=10, pady=10)
        self.network_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(0, 8))
        self.network_canvas = tk.Canvas(self.network_frame, bg="white", highlightthickness=0)
        self.network_canvas.pack(fill=tk.BOTH, expand=True)

        self._clear_canvas()

    def _start_draw(self, event):
        self.last_x = event.x
        self.last_y = event.y
        self._draw_line(event.x, event.y, event.x, event.y)

    def _draw(self, event):
        self._draw_line(self.last_x, self.last_y, event.x, event.y)
        self.last_x = event.x
        self.last_y = event.y

    def _end_draw(self, event):
        self._draw_line(self.last_x, self.last_y, event.x, event.y)

    def _draw_line(self, x0, y0, x1, y1):
        self.canvas.create_line(x0, y0, x1, y1, width=18, fill="white", capstyle=tk.ROUND, smooth=True)

    def _clear_canvas(self):
        self.canvas.delete("all")
        self.canvas.create_rectangle(0, 0, 280, 280, fill="black")
        self.result_var.set("")
        self.confidence_var.set("")
        for bar, label in self.bars:
            bar['value'] = 0
            label.config(text="0.00%")
        self._reset_network()
        self._set_model_image(None)

    def _reset_network(self):
        self.network_canvas.delete("all")
        self.network_canvas.create_text(10, 10, anchor="nw", text="", fill="white")

    def _set_model_image(self, image_array):
        if image_array is None:
            self.model_image_label.config(image="")
            self.model_image_label.image = None
            return
        image = Image.fromarray((image_array[0] * 255).astype(np.uint8), mode="L")
        image = image.resize((224, 224), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(image)
        self.model_image_label.config(image=photo)
        self.model_image_label.image = photo

    def _capture_stroke_image(self):
        width, height = 280, 280
        image = Image.new("L", (width, height), 0)
        draw = ImageDraw.Draw(image)
        items = self.canvas.find_all()
        for item in items:
            if self.canvas.type(item) == "line":
                coords = self.canvas.coords(item)
                if len(coords) >= 4:
                    draw.line(coords, fill=255, width=18)
        return image

    def _predict(self):
        try:
            image = self._capture_stroke_image()
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                image.save(tmp.name)
                tmp_path = tmp.name

            try:
                prepared = prepare_drawing(tmp_path)
                logits = self.model.predict(prepared, verbose=0)[0]
                probs = np.exp(logits) / np.exp(logits).sum()
                pred_index = int(np.argmax(probs))
                confidence = float(probs[pred_index] * 100)

                self.result_var.set(f"Predicted digit: {pred_index}")
                self.confidence_var.set(f"Confidence: {confidence:.2f}%")
                for idx, (bar, label) in enumerate(self.bars):
                    bar['value'] = float(probs[idx] * 100)
                    label.config(text=f"{float(probs[idx] * 100):.2f}%")

                self._set_model_image(prepared)
                self._draw_network(prepared, probs, pred_index)
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
        except Exception as exc:
            messagebox.showerror("Prediction failed", str(exc))

    def _draw_network(self, prepared, probs, pred_index):
        self.network_canvas.delete("all")
        width = self.network_canvas.winfo_width() or 700
        height = self.network_canvas.winfo_height() or 700
        self.network_canvas.create_rectangle(0, 0, width, height, fill="white", outline="")

        columns = [
            ("INPUT", 784, 28, 28, 16),
            ("HIDDEN", 128, 28, 28, 12),
            ("OUTPUT", 10, 28, 28, 10),
        ]
        positions = []
        x_positions = [80, 360, 640]
        y_start = 80
        y_gap = (height - 140) / 12

        for col_index, (label, neuron_count, _, _, sample_count) in enumerate(columns):
            x = x_positions[col_index]
            y_positions = []
            for i in range(min(neuron_count, sample_count)):
                y = y_start + i * y_gap
                self.network_canvas.create_oval(x - 16, y - 16, x + 16, y + 16, fill="#dbeafe", outline="#2563eb")
                y_positions.append(y)
            positions.append(y_positions)

            self.network_canvas.create_text(x, 30, text=label, font=("Segoe UI", 12, "bold"))
            self.network_canvas.create_text(x, 50, text=f"{neuron_count} neurons", font=("Segoe UI", 10))

        for col in range(len(positions) - 1):
            for y0 in positions[col]:
                for y1 in positions[col + 1]:
                    self.network_canvas.create_line(x_positions[col] + 16, y0, x_positions[col + 1] - 16, y1, fill="#cbd5e1", width=1)

        if prepared is not None:
            flat = prepared.reshape(-1)
            dense_layer = self.model.layers[1]
            hidden = dense_layer(flat)
            hidden_values = np.array(hidden).reshape(-1)
            hidden_values = (hidden_values - hidden_values.min()) / (hidden_values.max() - hidden_values.min() + 1e-8)
            for idx, y in enumerate(positions[1][:len(hidden_values)]):
                radius = 7 + hidden_values[idx] * 10
                fill = f"#{int(180 + 70 * hidden_values[idx]):02x}{int(220 - 20 * hidden_values[idx]):02x}{int(255 - 20 * hidden_values[idx]):02x}"
                self.network_canvas.create_oval(x_positions[1] - radius, y - radius, x_positions[1] + radius, y + radius, fill=fill, outline="#2563eb")

            for idx, y in enumerate(positions[2][:10]):
                weight = float(probs[idx])
                radius = 8 + weight * 10
                fill = "#dcfce7" if idx == pred_index else "#fef3c7"
                outline = "#22c55e" if idx == pred_index else "#f59e0b"
                self.network_canvas.create_oval(x_positions[2] - radius, y - radius, x_positions[2] + radius, y + radius, fill=fill, outline=outline, width=3 if idx == pred_index else 1)
                self.network_canvas.create_text(x_positions[2], y, text=str(idx), font=("Segoe UI", 10, "bold"))


if __name__ == "__main__":
    root = tk.Tk()
    app = MnistTkinterApp(root)
    root.mainloop()
