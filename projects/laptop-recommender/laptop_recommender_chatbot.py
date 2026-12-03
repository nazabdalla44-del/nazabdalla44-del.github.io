import tkinter as tk
from tkinter import scrolledtext, messagebox, filedialog
import joblib
import pandas as pd
import numpy as np
import os

class LaptopChatbot(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Laptop Recommendation AI Chatbot")
        self.geometry("700x650")
        self.configure(bg="#f0f0f0")

        self.model_pipeline = None
        self.current_question_index = 0
        self.user_responses = {}
        
        # Define questions and their corresponding internal feature names
        self.questions = [
            ("What brand of laptop are you looking for? (e.g., Apple, Dell, HP, Lenovo, ASUS, Acer, MSI, Razer, Microsoft)", "Brand"),
            ("What is your preferred processor brand? (e.g., Intel, AMD, Apple)", "Processor_Brand"),
            ("What is the processor model? (e.g., Core i5, Ryzen 7, M2)", "Processor_Model"),
            ("How much RAM do you need? (in GB, e.g., 8, 16, 32, 64)", "RAM_GB"),
            ("How much storage do you need? (in GB, e.g., 256, 512, 1024, 2048)", "Storage_GB"),
            ("What type of GPU are you looking for? (e.g., Integrated, NVIDIA RTX 3060, Apple GPU)", "GPU"),
            ("What screen size do you prefer? (in inches, e.g., 13.3, 15.6, 17.3)", "Screen_Size_Inches"),
            ("What screen resolution do you prefer? (e.g., 1920x1080, 2560x1440, 3840x2160)", "Resolution"),
            ("What is your preferred laptop weight? (in kg, e.g., 1.5, 2.2)", "Weight_kg"),
            ("How many hours of battery life do you need? (e.g., 8, 12, 15)", "Battery_Life_Hours"),
            ("What operating system do you prefer? (e.g., Windows 11, macOS, Linux)", "OS"),
            ("What is your budget for the laptop? (in USD, e.g., 1200)", "Price_USD")
        ]

        self.create_widgets()
        self.display_message("Bot", "Hello! I am your AI Laptop Assistant. I will help you find the best recommendation based on your needs.")
        self.display_message("Bot", "First, please click 'Load Model' to select your trained '.joblib' model file.")

    def create_widgets(self):
        # Header
        header = tk.Label(self, text="Laptop Recommendation Chatbot", font=("Helvetica", 16, "bold"), bg="#2c3e50", fg="white", pady=10)
        header.pack(fill=tk.X)

        # Chat display area
        self.chat_history = scrolledtext.ScrolledText(self, state='disabled', wrap=tk.WORD, font=("Segoe UI", 11), bg="white")
        self.chat_history.pack(padx=15, pady=15, fill=tk.BOTH, expand=True)
        
        # Tag colors for Chat
        self.chat_history.tag_configure("Bot", foreground="#2980b9", font=("Segoe UI", 11, "bold"))
        self.chat_history.tag_configure("You", foreground="#27ae60", font=("Segoe UI", 11, "bold"))
        self.chat_history.tag_configure("System", foreground="#7f8c8d", font=("Segoe UI", 10, "italic"))

        # Input field
        self.input_frame = tk.Frame(self, bg="#f0f0f0")
        self.input_frame.pack(padx=15, pady=5, fill=tk.X)

        self.user_input = tk.Entry(self.input_frame, font=("Segoe UI", 12))
        self.user_input.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        self.user_input.bind("<Return>", lambda e: self.process_input())

        self.send_button = tk.Button(self.input_frame, text="Send", command=self.process_input, width=10, bg="#3498db", fg="white", font=("Segoe UI", 10, "bold"))
        self.send_button.pack(side=tk.RIGHT, padx=5)

        # Bottom control buttons
        control_frame = tk.Frame(self, bg="#f0f0f0")
        control_frame.pack(padx=15, pady=10, fill=tk.X)

        self.load_btn = tk.Button(control_frame, text="📂 Load Model", command=self.load_model, bg="#95a5a6", font=("Segoe UI", 9))
        self.load_btn.pack(side=tk.LEFT, padx=5)

        self.reset_btn = tk.Button(control_frame, text="🔄 Reset Chat", command=self.reset_chat, state=tk.DISABLED, bg="#95a5a6", font=("Segoe UI", 9))
        self.reset_btn.pack(side=tk.LEFT, padx=5)

    def display_message(self, sender, text):
        self.chat_history.config(state='normal')
        self.chat_history.insert(tk.END, f"{sender}: ", sender)
        self.chat_history.insert(tk.END, f"{text}\n\n")
        self.chat_history.config(state='disabled')
        self.chat_history.see(tk.END)

    def load_model(self):
        path = filedialog.askopenfilename(title="Select Laptop Recommender Model", filetypes=[("Joblib Files", "*.joblib")])
        if path:
            try:
                self.model_pipeline = joblib.load(path)
                self.display_message("System", f"Successfully loaded model: {os.path.basename(path)}")
                self.reset_btn.config(state=tk.NORMAL)
                self.start_conversation()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load model: {e}")

    def start_conversation(self):
        self.user_responses = {}
        self.current_question_index = 0
        self.display_message("Bot", self.questions[0][0])

    def process_input(self):
        user_text = self.user_input.get().strip()
        if not user_text:
            return
        
        if self.model_pipeline is None:
            self.display_message("Bot", "Please load the model file first.")
            return

        self.user_input.delete(0, tk.END)
        self.display_message("You", user_text)

        # Process the current answer
        feature_name = self.questions[self.current_question_index][1]
        
        # Validation for numeric fields
        numeric_fields = ["RAM_GB", "Storage_GB", "Screen_Size_Inches", "Weight_kg", "Battery_Life_Hours", "Price_USD"]
        if feature_name in numeric_fields:
            try:
                # Convert to float/int
                val = float(user_text)
                self.user_responses[feature_name] = val
            except ValueError:
                self.display_message("Bot", f"I'm sorry, '{user_text}' is not a valid number. Please enter a numerical value for {feature_name.replace('_', ' ')}.")
                return
        else:
            self.user_responses[feature_name] = user_text

        # Move to next question or predict
        self.current_question_index += 1
        if self.current_question_index < len(self.questions):
            self.display_message("Bot", self.questions[self.current_question_index][0])
        else:
            self.generate_recommendation()

    def generate_recommendation(self):
        self.display_message("Bot", "Analyzing your preferences...")
        try:
            # Prepare data for prediction
            input_data = pd.DataFrame([self.user_responses])
            
            # Predict
            prediction = self.model_pipeline.predict(input_data)[0]
            
            # Show Result
            result_text = f"Based on the AI analysis, the best laptop category for you is: **{prediction}**"
            self.display_message("Bot", result_text)
            self.display_message("Bot", "You can click 'Reset Chat' if you want to try again with different specs!")
            
        except Exception as e:
            self.display_message("Bot", f"Oops! Something went wrong during prediction: {e}")
            print(f"Prediction Error: {e}")

    def reset_chat(self):
        self.chat_history.config(state='normal')
        self.chat_history.delete(1.0, tk.END)
        self.chat_history.config(state='disabled')
        self.start_conversation()

if __name__ == "__main__":
    app = LaptopChatbot()
    app.mainloop()
