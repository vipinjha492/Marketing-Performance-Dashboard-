import pandas as pd
import os
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk

# ------------------ DATA CLEANING LOGIC ------------------

def fill_missing_by_category(df, category_col, value_col, mode, method, specific_category=None):
    if category_col not in df.columns or value_col not in df.columns:
        return df

    df[value_col] = pd.to_numeric(df[value_col], errors="coerce")

    if mode == "all":
        stat = df.groupby(category_col)[value_col].transform(method)
        df[value_col] = df[value_col].fillna(stat)

    elif mode == "specific" and specific_category:
        mask = df[category_col] == specific_category
        value = getattr(df.loc[mask, value_col], method)()
        df.loc[mask & df[value_col].isna(), value_col] = value

    return df


def clean_dataframe(df):
    summary = {}

    # Null count
    summary["Null Values"] = df.isna().sum().sum()

    # Duplicate count
    summary["Duplicate Rows"] = df.duplicated().sum()

    if drop_duplicates_var.get():
        df = df.drop_duplicates()

    # Global numeric missing handling
    if global_fill_var.get():
        for col in df.select_dtypes(include="number"):
            if global_method_var.get() == "mean":
                df[col] = df[col].fillna(df[col].mean())
            elif global_method_var.get() == "median":
                df[col] = df[col].fillna(df[col].median())
            elif global_method_var.get() == "max":
                df[col] = df[col].fillna(df[col].max())

    # Category-based handling
    if category_fill_var.get():
        df = fill_missing_by_category(
            df,
            category_col=category_col_var.get(),
            value_col=value_col_var.get(),
            mode=category_mode_var.get(),
            method=category_method_var.get(),
            specific_category=specific_category_var.get()
        )

    return df, summary

# ------------------ FILE PROCESSING ------------------

def process_files():
    if not selected_files:
        messagebox.showerror("Error", "No files selected")
        return

    output_dir = filedialog.askdirectory(title="Select Output Folder")
    if not output_dir:
        return

    report = []

    for file in selected_files:
        try:
            df = pd.read_csv(file)
            cleaned_df, summary = clean_dataframe(df)

            filename = os.path.basename(file)
            name, ext = os.path.splitext(filename)

            if save_format_var.get() == "csv":
                out_file = os.path.join(output_dir, f"{name}_cleaned.csv")
                cleaned_df.to_csv(out_file, index=False)

            elif save_format_var.get() == "excel":
                out_file = os.path.join(output_dir, f"{name}_cleaned.xlsx")
                cleaned_df.to_excel(out_file, index=False)

            else:
                out_file = os.path.join(output_dir, f"{name}_cleaned{ext}")
                cleaned_df.to_csv(out_file, index=False)

            summary["File"] = filename
            report.append(summary)

        except Exception as e:
            messagebox.showerror("Error", f"Error in file {file}\n{str(e)}")

    messagebox.showinfo("Success", "Data cleaning completed successfully")

# ------------------ GUI ------------------

root = tk.Tk()
root.title("Data Cleaning Tool (Category Based)")
root.geometry("720x620")

selected_files = []

def select_files():
    files = filedialog.askopenfilenames(filetypes=[("CSV Files", "*.csv")])
    if files:
        selected_files.clear()
        selected_files.extend(files)
        file_label.config(text=f"{len(files)} files selected")

# ---- File Selection ----
tk.Button(root, text="Select CSV Files", command=select_files).pack(pady=10)
file_label = tk.Label(root, text="No files selected")
file_label.pack()

# ---- Checklist ----
tk.Label(root, text="Cleaning Checklist", font=("Arial", 12, "bold")).pack(pady=10)

drop_duplicates_var = tk.BooleanVar()
tk.Checkbutton(root, text="Remove Duplicate Rows", variable=drop_duplicates_var).pack(anchor="w")

global_fill_var = tk.BooleanVar()
tk.Checkbutton(root, text="Handle Missing Values (Global Numeric)", variable=global_fill_var).pack(anchor="w")

global_method_var = tk.StringVar(value="mean")
ttk.Combobox(root, values=["mean", "median", "max"], textvariable=global_method_var, width=10).pack(anchor="w")

# ---- Category Based ----
category_fill_var = tk.BooleanVar()
tk.Checkbutton(root, text="Category Based Missing Handling", variable=category_fill_var).pack(anchor="w", pady=5)

category_col_var = tk.StringVar()
value_col_var = tk.StringVar()
specific_category_var = tk.StringVar()

tk.Label(root, text="Category Column").pack(anchor="w")
tk.Entry(root, textvariable=category_col_var).pack(anchor="w")

tk.Label(root, text="Value Column").pack(anchor="w")
tk.Entry(root, textvariable=value_col_var).pack(anchor="w")

category_mode_var = tk.StringVar(value="all")
ttk.Combobox(root, values=["all", "specific"], textvariable=category_mode_var).pack(anchor="w")

category_method_var = tk.StringVar(value="mean")
ttk.Combobox(root, values=["mean", "median", "max"], textvariable=category_method_var).pack(anchor="w")

tk.Label(root, text="Specific Category (optional)").pack(anchor="w")
tk.Entry(root, textvariable=specific_category_var).pack(anchor="w")

# ---- Save Options ----
tk.Label(root, text="Save Format").pack(pady=10)
save_format_var = tk.StringVar(value="same")
ttk.Combobox(root, values=["same", "csv", "excel"], textvariable=save_format_var).pack()

# ---- Run ----
tk.Button(root, text="Run Data Cleaning", command=process_files, bg="green", fg="white").pack(pady=20)

root.mainloop()
