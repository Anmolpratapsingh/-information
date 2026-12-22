import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import threading
from processor import process_files

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def shorten_name(path, max_len=38):
    name = os.path.basename(path)
    if len(name) <= max_len:
        return name
    return name[:18] + "..." + name[-12:]


def is_excel(path):
    return path.lower().endswith((".xlsx", ".xls"))


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Flight Data Processing Engine")
        self.geometry("760x650")
        self.resizable(False, False)

        self.gt_file = ""
        self.raw_file = ""
        self.output_file = ""
        self.processing = False

        # ===== HERO =====
        title = ctk.CTkLabel(
            self,
            text="✈️ Flight Data Processing Engine",
            font=("SF Pro Display", 34, "bold"),
        )
        title.pack(pady=(25, 6))

        subtitle = ctk.CTkLabel(
            self,
            text="📊 Convert sensor stream data into structured flight intelligence",
            text_color="gray",
            font=("SF Pro Display", 14),
        )
        subtitle.pack(pady=(0, 20))

        # ===== CARD =====
        self.card = ctk.CTkFrame(self, corner_radius=18)
        self.card.pack(padx=40, pady=10, fill="both", expand=True)

        # ===== FLIGHT REFERENCE FILE =====
        self.gt_btn = ctk.CTkButton(
            self.card,
            text="📂 Select Flight Reference Data",
            height=52,
            corner_radius=14,
            font=("SF Pro Display", 15, "bold"),
            command=self.select_gt,
        )
        self.gt_btn.pack(pady=(25, 6), padx=50, fill="x")

        self.gt_status = ctk.CTkLabel(self.card, text="No file selected", text_color="gray")
        self.gt_status.pack()

        # ===== SENSOR DATA FILE =====
        self.raw_btn = ctk.CTkButton(
            self.card,
            text="🛰 Select Sensor Stream Data",
            height=52,
            corner_radius=14,
            font=("SF Pro Display", 15, "bold"),
            command=self.select_raw,
        )
        self.raw_btn.pack(pady=(18, 6), padx=50, fill="x")

        self.raw_status = ctk.CTkLabel(self.card, text="No file selected", text_color="gray")
        self.raw_status.pack()

        # ===== SAVE LOCATION =====
        self.save_btn = ctk.CTkButton(
            self.card,
            text="💾 Select Output Location",
            height=52,
            corner_radius=14,
            font=("SF Pro Display", 15, "bold"),
            command=self.select_save_location,
        )
        self.save_btn.pack(pady=(18, 6), padx=50, fill="x")

        self.save_status = ctk.CTkLabel(
            self.card,
            text="Default: same folder as reference file",
            text_color="gray"
        )
        self.save_status.pack()

        # ===== PROGRESS =====
        self.progress = ctk.CTkProgressBar(self.card, height=16)
        self.progress.set(0)
        self.progress.pack(pady=22, padx=80, fill="x")

        self.status_label = ctk.CTkLabel(
            self.card,
            text="",
            text_color="#00C2FF",
            font=("SF Pro Display", 13, "bold")
        )
        self.status_label.pack()

        # ===== BUTTON ROW =====
        self.button_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.button_frame.pack(pady=25, padx=60, fill="x")

        self.process_btn = ctk.CTkButton(
            self.button_frame,
            text="🚀 Process Data",
            height=60,
            corner_radius=18,
            font=("SF Pro Display", 18, "bold"),
            fg_color="#00A86B",
            hover_color="#007F5F",
            command=self.start_processing,
        )
        self.process_btn.pack(side="left", expand=True, fill="x", padx=(0, 10))

        self.reset_btn = ctk.CTkButton(
            self.button_frame,
            text="🔄 Reset",
            height=60,
            corner_radius=18,
            font=("SF Pro Display", 16, "bold"),
            fg_color="#444444",
            hover_color="#666666",
            command=self.reset_ui,
        )
        self.reset_btn.pack(side="right", expand=True, fill="x")

        # ===== FOOTER =====
        footer = ctk.CTkLabel(
            self.card,
            text="⚡ High-speed flight data parsing & transformation engine",
            text_color="gray"
        )
        footer.pack(pady=(0, 20))

    # ===== FILE SELECT =====

    def select_gt(self):
        file = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if file and is_excel(file):
            self.gt_file = file
            self.gt_status.configure(text="✅ " + shorten_name(file), text_color="white")

            if not self.output_file:
                self.output_file = os.path.join(os.path.dirname(file), "processed_flight_data.xlsx")

        elif file:
            messagebox.showerror("Invalid file", "Please select an Excel file")

    def select_raw(self):
        file = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if file and is_excel(file):
            self.raw_file = file
            self.raw_status.configure(text="✅ " + shorten_name(file), text_color="white")
        elif file:
            messagebox.showerror("Invalid file", "Please select an Excel file")

    def select_save_location(self):
        file = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            initialfile="processed_flight_data.xlsx",
            filetypes=[("Excel files", "*.xlsx")]
        )

        if file:
            self.output_file = file
            self.save_status.configure(text="💾 " + shorten_name(file), text_color="white")

    # ===== RESET =====

    def reset_ui(self):
        if self.processing:
            messagebox.showwarning("Busy", "Processing in progress!")
            return

        self.gt_file = ""
        self.raw_file = ""
        self.output_file = ""

        self.gt_status.configure(text="No file selected", text_color="gray")
        self.raw_status.configure(text="No file selected", text_color="gray")
        self.save_status.configure(text="Default: same folder as reference file", text_color="gray")

        self.progress.set(0)
        self.status_label.configure(text="")
        self.process_btn.configure(state="normal", text="🚀 Process Data")

    # ===== PROCESS START =====

    def start_processing(self):
        if self.processing:
            return

        if not self.gt_file or not self.raw_file:
            messagebox.showerror("Error", "Please select both input files")
            return

        if not self.output_file:
            self.output_file = os.path.join(os.path.dirname(self.gt_file), "processed_flight_data.xlsx")

        self.processing = True
        self.process_btn.configure(state="disabled", text="⏳ Processing...")

        thread = threading.Thread(target=self.run)
        thread.start()

    # ===== RUN ENGINE =====

    def run(self):
        self.progress.set(0.3)
        self.status_label.configure(text="🔄 Processing data streams...")

        try:
            count = process_files(self.gt_file, self.raw_file, self.output_file)

            self.progress.set(1)
            self.status_label.configure(text="✅ Completed successfully!")

            messagebox.showinfo(
                "Success",
                f"Generated {count} output sheets\n\nSaved at:\n{self.output_file}"
            )

        except Exception as e:
            self.status_label.configure(text="❌ Error occurred")
            messagebox.showerror("Processing Error", str(e))

        finally:
            self.processing = False
            self.process_btn.configure(state="normal", text="🚀 Process Data")


if __name__ == "__main__":
    app = App()
    app.mainloop()