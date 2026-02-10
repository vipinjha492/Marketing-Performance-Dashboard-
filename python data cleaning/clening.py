import pandas as pd
import numpy as np
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# ================================
# DATA CLEANING FUNCTION
# ================================
def clean_data(df):
    # 1. Remove duplicates
    df = df.drop_duplicates()

    # 2. Standardize column names
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # 3. Handle missing values
    for col in df.columns:
        if df[col].dtype == "object":
            df[col] = df[col].fillna("Unknown")
        else:
            df[col] = df[col].fillna(df[col].median())

    # 4. Date columns auto-detect
    for col in df.columns:
        if "date" in col:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # 5. Trim text columns
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    return df


# ================================
# MAIN PROCESS FUNCTION
# ================================
def process_folder():
    folder_path = folder_var.get()

    if not folder_path:
        messagebox.showerror("Error", "Please select a folder!")
        return

    output_folder = os.path.join(folder_path, "cleaned_data")
    os.makedirs(output_folder, exist_ok=True)

    files = [f for f in os.listdir(folder_path) if f.endswith(".csv")]

    if not files:
        messagebox.showerror("Error", "No CSV files found in selected folder!")
        return

    progress["maximum"] = len(files)
    progress["value"] = 0
    status_label.config(text="Processing started...")

    for file in files:
        try:
            file_path = os.path.join(folder_path, file)
            df = pd.read_csv(file_path)

            cleaned_df = clean_data(df)

            # Save CSV
            cleaned_csv = os.path.join(
                output_folder, file.replace(".csv", "_cleaned.csv")
            )
            cleaned_df.to_csv(cleaned_csv, index=False)

            # Save Excel
            cleaned_excel = os.path.join(
                output_folder, file.replace(".csv", "_cleaned.xlsx")
            )
            cleaned_df.to_excel(cleaned_excel, index=False)

        except Exception as e:
            messagebox.showerror("Error", f"Error in file {file}\n{e}")
            return

        progress["value"] += 1
        root.update_idletasks()

    status_label.config(text="✅ All files cleaned successfully!")
    messagebox.showinfo(
        "Success",
        f"Cleaning completed!\n\nFiles saved in:\n{output_folder}"
    )


# ================================
# FOLDER SELECTION
# ================================
def browse_folder():
    folder_selected = filedialog.askdirectory()
    folder_var.set(folder_selected)


# ================================
# GUI SETUP
# ================================
root = tk.Tk()
root.title("CSV Data Cleaning Tool")
root.geometry("520x300")
root.resizable(False, False)

tk.Label(root, text="CSV Data Cleaning & Conversion Tool",
         font=("Arial", 14, "bold")).pack(pady=10)

frame = tk.Frame(root)
frame.pack(pady=10)

folder_var = tk.StringVar()

tk.Entry(frame, textvariable=folder_var, width=45).grid(row=0, column=0, padx=5)
tk.Button(frame, text="Browse", command=browse_folder).grid(row=0, column=1)

tk.Button(
    root,
    text="Start Data Cleaning",
    font=("Arial", 11, "bold"),
    bg="#4CAF50",
    fg="white",
    padx=10,
    pady=5,
    command=process_folder
).pack(pady=15)

progress = ttk.Progressbar(root, length=400, mode="determinate")
progress.pack(pady=10)

status_label = tk.Label(root, text="Waiting for input...", fg="blue")
status_label.pack(pady=5)

tk.Label(
    root,
    text="✔ Removes duplicates | ✔ Fixes columns | ✔ Handles missing data\n✔ Converts CSV to Excel",
    font=("Arial", 9),
    fg="gray"
).pack(pady=10)

root.mainloop()
