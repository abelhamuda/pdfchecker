import os
import csv
import time
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
from PyPDF2 import PdfReader


def check_pdf(file_path):
    """
    Level 2 PDF checking — tries to read metadata and pages.
    """
    try:
        reader = PdfReader(file_path)
        _ = reader.pages  # Force page read
        return True, "OK"
    except Exception as e:
        return False, str(e)


def scan_pdfs(pdf_folder, report_folder, report_name, output_box, progress_bar, eta_label):
    start_time = time.time()
    results = []

    pdf_files = [f for f in os.listdir(pdf_folder) if f.lower().endswith(".pdf")]
    total_files = len(pdf_files)

    if total_files == 0:
        messagebox.showwarning("Warning", "No PDF files found in the folder.")
        return

    output_box.insert(tk.END, f"\nScanning folder: {pdf_folder}\n")
    output_box.insert(tk.END, f"Found {total_files} PDF files.\n\n")

    progress_bar["value"] = 0
    progress_bar["maximum"] = total_files

    for index, file in enumerate(pdf_files, start=1):
        file_path = os.path.join(pdf_folder, file)
        output_box.insert(tk.END, f"Checking: {file} ... ")

        ok, message = check_pdf(file_path)
        status = "OK" if ok else "BAD"
        results.append([file, status, message])

        output_box.insert(tk.END, f"{status}\n")

        # Update progress bar
        progress_bar["value"] = index

        # ETA calculation
        elapsed = time.time() - start_time
        avg_time = elapsed / index
        remaining = avg_time * (total_files - index)
        eta_label.config(text=f"Estimated time remaining: {remaining:.1f} seconds")

        output_box.see(tk.END)
        root.update_idletasks()

    # Ensure .csv extension
    if not report_name.lower().endswith(".csv"):
        report_name += ".csv"

    report_path = os.path.join(report_folder, report_name)

    # Save CSV report
    with open(report_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["File Name", "Status", "Message"])
        writer.writerows(results)

    total_time = time.time() - start_time
    eta_label.config(text=f"Completed in {total_time:.2f} seconds")

    output_box.insert(tk.END, f"\nReport saved to: {report_path}\n")
    messagebox.showinfo("Completed", f"PDF scan completed!\nReport saved:\n{report_path}")


def choose_pdf_folder():
    folder = filedialog.askdirectory()
    if folder:
        pdf_folder_label.config(text=folder)
        enable_start_button()


def choose_report_folder():
    folder = filedialog.askdirectory()
    if folder:
        report_folder_label.config(text=folder)
        enable_start_button()


def enable_start_button():
    if (pdf_folder_label.cget("text") != "No folder selected" and
        report_folder_label.cget("text") != "No folder selected" and
        report_name_entry.get().strip() != ""):
        start_button.config(state="normal")
    else:
        start_button.config(state="disabled")


def start_scan():
    pdf_folder = pdf_folder_label.cget("text")
    report_folder = report_folder_label.cget("text")
    report_name = report_name_entry.get().strip()

    output_box.delete(1.0, tk.END)

    if report_name == "":
        messagebox.showerror("Error", "Please enter a report name.")
        return

    scan_pdfs(pdf_folder, report_folder, report_name, output_box, progress_bar, eta_label)


# -----------------------
# GUI SETUP
# -----------------------

root = tk.Tk()
root.title("PDF Checker Tool")
root.geometry("780x700")

# --- PDF Folder ---
tk.Label(root, text="Select the folder containing PDF files:", font=("Arial", 12)).pack(pady=5)
pdf_folder_label = tk.Label(root, text="No folder selected", fg="red", font=("Arial", 10))
pdf_folder_label.pack()
tk.Button(root, text="Choose PDF Folder", command=choose_pdf_folder, width=30).pack(pady=5)

# --- Report Folder ---
tk.Label(root, text="Select where to save the report:", font=("Arial", 12)).pack(pady=10)
report_folder_label = tk.Label(root, text="No folder selected", fg="red", font=("Arial", 10))
report_folder_label.pack()
tk.Button(root, text="Choose Report Folder", command=choose_report_folder, width=30).pack(pady=5)

# --- Report Name Input ---
tk.Label(root, text="Enter report file name (without extension):", font=("Arial", 12)).pack(pady=10)
report_name_entry = tk.Entry(root, width=40, font=("Arial", 12))
report_name_entry.insert(0, "pdf_check_report")
report_name_entry.pack()
report_name_entry.bind("<KeyRelease>", lambda event: enable_start_button())

# --- Start Button ---
start_button = tk.Button(root, text="Start Checking", command=start_scan, width=25, state="disabled")
start_button.pack(pady=20)

# --- Progress Bar ---
progress_bar = ttk.Progressbar(root, length=500, mode="determinate")
progress_bar.pack(pady=10)

# --- ETA Label ---
eta_label = tk.Label(root, text="Estimated time remaining: -", font=("Arial", 10))
eta_label.pack(pady=5)

# --- Output Log ---
output_box = scrolledtext.ScrolledText(root, width=90, height=20)
output_box.pack(pady=10)

root.mainloop()