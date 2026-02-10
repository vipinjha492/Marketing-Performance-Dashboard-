import pandas as pd
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

# ================================
# DATA CLEANING FUNCTION (CHECKLIST BASED)
# ================================
def clean_data(df, options):

    # 1. Standardize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # 2. Remove duplicates
    if options["duplicates"]:
        df = df.drop_duplicates()

    # 3. Trim spaces
    if options["trim"]:
        for col in df.select_dtypes(include=["object", "string"]).columns:
            df[col] = df[col].astype(str).str.strip()

    # 4. Convert numeric-like columns safely
    if options["numeric"]:
        for col in df.columns:
            converted = pd.to_numeric(df[col], errors="coerce")
            if converted.notna().sum() > 0:
                df[col] = converted

    # 5. Handle missing values
    if options["missing"]:
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                if df[col].notna().sum() > 0:
                    df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna("Unknown")

    # 6. Fix date columns
    if options["dates"]:
        for col in df.columns:
            if "date" in col:
                df[col] = pd.to_datetime(df[col], errors="coerce")

    # 🔴 THIS LINE IS MANDATORY
    return df

# ================================
# PROCESS FILE
# ================================
def process_file():
    file_path = file_var.get()

    if not file_path:
        messagebox.showerror("Error", "Please select a CSV file")
        return

    df = pd.read_csv(file_path)

    options = {
        "duplicates": dup_var.get(),
        "missing": miss_var.get(),
        "trim": trim_var.get(),
        "numeric": num_var.get(),
        "dates": date_var.get()
    }

    cleaned_df = clean_data(df, options)

    output_folder = os.path.join(os.path.dirname(file_path), "cleaned_data")
    os.makedirs(output_folder, exist_ok=True)

    base_name = os.path.basename(file_path).replace(".csv", "_cleaned")

    # Save CSV
    cleaned_csv = os.path.join(output_folder, base_name + ".csv")
    cleaned_df.to_csv(cleaned_csv, index=False)

    # Save Excel (optional)
    if excel_var.get():
        cleaned_excel = os.path.join(output_folder, base_name + ".xlsx")
        cleaned_df.to_excel(cleaned_excel, index=False)

    messagebox.showinfo(
        "Success",
        f"Cleaning completed!\n\nSaved in:\n{output_folder}"
    )


# ================================
# FILE BROWSER
# ================================
def browse_file():
    file_selected = filedialog.askopenfilename(
        filetypes=[("CSV Files", "*.csv")]
    )
    file_var.set(file_selected)


# ================================
# GUI SETUP
# ================================
root = tk.Tk()
root.title("Data Cleaning Tool with Checklist")
root.geometry("520x420")
root.resizable(False, False)

tk.Label(root, text="Data Cleaning Tool",
         font=("Arial", 15, "bold")).pack(pady=10)

# File selection
frame = tk.Frame(root)
frame.pack(pady=5)

file_var = tk.StringVar()

tk.Entry(frame, textvariable=file_var, width=45).grid(row=0, column=0, padx=5)
tk.Button(frame, text="Browse CSV", command=browse_file).grid(row=0, column=1)

# Checklist section
tk.Label(root, text="Select Data Cleaning Steps:",
         font=("Arial", 11, "bold")).pack(pady=10)

dup_var = tk.BooleanVar(value=True)
miss_var = tk.BooleanVar(value=True)
trim_var = tk.BooleanVar(value=True)
num_var = tk.BooleanVar(value=True)
date_var = tk.BooleanVar(value=True)

tk.Checkbutton(root, text="Remove duplicate rows", variable=dup_var).pack(anchor="w", padx=60)
tk.Checkbutton(root, text="Handle missing values", variable=miss_var).pack(anchor="w", padx=60)
tk.Checkbutton(root, text="Trim extra spaces (text)", variable=trim_var).pack(anchor="w", padx=60)
tk.Checkbutton(root, text="Convert numeric columns", variable=num_var).pack(anchor="w", padx=60)
tk.Checkbutton(root, text="Fix date columns", variable=date_var).pack(anchor="w", padx=60)

# Save options
tk.Label(root, text="Output Options:",
         font=("Arial", 11, "bold")).pack(pady=10)

excel_var = tk.BooleanVar()
tk.Checkbutton(root, text="Also convert to Excel (.xlsx)", variable=excel_var).pack()

# Action button
tk.Button(
    root,
    text="Clean & Save Data",
    bg="#4CAF50",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=10,
    pady=5,
    command=process_file
).pack(pady=20)

tk.Label(
    root,
    text="✔ Select data → ✔ Choose checklist → ✔ Clean → ✔ Save",
    fg="gray"
).pack()

root.mainloop()
