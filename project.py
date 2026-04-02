import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import smtplib
from email.message import EmailMessage

# ---------- EMAIL FUNCTION ----------
def send_email(student_email, teacher_email, name, percentage, absents):
    sender_email = "25dipcs03@aiet.org.in"
    sender_password = "iaysifvlkyxmuyvj"  # Use Gmail App Password

    subject = "Attendance Alert"
    body = f"""
Dear {name},

Your current attendance is {percentage:.2f}%.
You have been absent for {absents} day(s).

Please attend regularly to avoid disciplinary action.

Regards,
Attendance Management System
"""

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = student_email
    msg["Cc"] = teacher_email
    msg.set_content(body)

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender_email, sender_password)
            smtp.send_message(msg)
        print(f"✅ Email sent to {name}")
    except Exception as e:
        print(f"❌ Error sending email to {name}: {e}")

# ---------- PROCESS ATTENDANCE ----------
def process_attendance():
    try:
        threshold = 75
        student_data = []

        for index, row in df.iterrows():
            name = row["Name"]
            student_email = row["Email"]
            teacher_email = row["Teacher_Email"]

            # Extract only columns with daily marks (P/A)
            attendance_marks = row[3:]  # from 4th column onward
            total_days = len(attendance_marks)
            present_days = (attendance_marks == "P").sum()
            absent_days = total_days - present_days
            percentage = (present_days / total_days) * 100 if total_days > 0 else 0

            student_data.append([name, total_days, present_days, absent_days, f"{percentage:.2f}%"])

            if percentage < threshold:
                send_email(student_email, teacher_email, name, percentage, absent_days)

        # Show summary in GUI
        summary_df = pd.DataFrame(student_data, columns=["Name", "Total_Days", "Present", "Absent", "Attendance%"])
        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, summary_df.to_string(index=False))

        messagebox.showinfo("Done", "Attendance processed and notifications sent!")
    except Exception as e:
        messagebox.showerror("Error", str(e))

# ---------- LOAD EXCEL ----------
def load_excel():
    global df
    file_path = filedialog.askopenfilename(
        title="Select Attendance Excel File",
        filetypes=[("Excel Files", "*.xlsx *.xls")]
    )
    if file_path:
        df = pd.read_excel(file_path)
        text_box.delete("1.0", tk.END)
        text_box.insert(tk.END, df.to_string(index=False))
        process_button.config(state="normal")

# ---------- GUI ----------
root = tk.Tk()
root.title("📊 Daily Attendance Tracker (Auto Count + Gmail Notification)")
root.geometry("900x600")

tk.Label(root, text="Daily Attendance Tracker", font=("Arial", 20, "bold")).pack(pady=10)

load_button = tk.Button(root, text="📂 Load Excel File", font=("Arial", 14), command=load_excel)
load_button.pack(pady=10)

text_box = tk.Text(root, height=20, width=100)
text_box.pack(pady=10)

process_button = tk.Button(root, text="✉️ Send Notifications", font=("Arial", 14),
                           command=process_attendance, state="disabled")
process_button.pack(pady=10)

root.mainloop()


