# 🎓 Attendance Management System

> A GUI-based Attendance Management System built with Python 3, Tkinter, and SQLite3 as a B.Tech CSE semester project.

---

## 📌 Project Overview

This Attendance Management System allows college administrators to:

- Manage student records (Add / Edit / Delete / Search)
- Mark and update daily attendance
- Generate attendance reports and statistics
- Identify students below the 75% attendance threshold (defaulters)
- Export reports to CSV files
- Visualize attendance data with charts (requires matplotlib)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 Admin Login | Secure login with SHA-256 hashed password |
| 👥 Student Management | Full CRUD operations on student records |
| ✅ Mark Attendance | Mark Present/Absent for all students by date |
| 📊 Reports | Per-student statistics with color-coded alerts |
| 📁 CSV Export | Summary, detailed, and defaulters reports |
| 📈 Charts | Pie chart and bar chart using Matplotlib |
| 🏠 Dashboard | Live statistics cards for quick overview |

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core programming language |
| Tkinter | GUI framework (built into Python) |
| SQLite3 | Lightweight embedded database |
| CSV module | Export reports |
| hashlib | Password hashing (SHA-256) |
| Matplotlib | Charts (optional) |
| tkcalendar | Date picker widget (optional) |

---

## 📂 Folder Structure

```
attendance_management_system/
│
├── main.py          # Entry point – run this file
├── login.py         # Login window
├── dashboard.py     # Dashboard with stats cards
├── student.py       # Student management tab
├── attendance.py    # Mark Attendance tab
├── reports.py       # Reports and charts tab
├── export.py        # CSV export tab
├── database.py      # DB init, connection, helpers
├── utils.py         # Constants, validation, utilities
│
├── requirements.txt # Python dependencies
├── README.md        # This file
│
├── assets/          # Images / logo (optional)
├── exports/         # Saved CSV reports
└── screenshots/     # UI screenshots
```

---

## 🗃️ Database Schema

### `students` table

| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Auto-increment |
| student_id | TEXT UNIQUE | e.g. STU001 |
| name | TEXT | Full name |
| roll_number | TEXT UNIQUE | e.g. CS21001 |
| branch | TEXT | CSE / ECE / ME … |
| semester | TEXT | 1st – 8th |
| section | TEXT | A / B / C / D |
| email | TEXT | Optional |
| phone | TEXT | 10-digit, optional |

### `attendance` table

| Column | Type | Description |
|---|---|---|
| id | INTEGER PK | Auto-increment |
| student_id | TEXT | FK → students |
| date | TEXT | YYYY-MM-DD |
| status | TEXT | Present / Absent |
| UNIQUE | (student_id, date) | No duplicates |

### `admin` table

| Column | Type | Description |
|---|---|---|
| username | TEXT PK | Admin username |
| password | TEXT | SHA-256 hashed |

---

## ⚙️ Installation & Setup

### 1. Prerequisites

- Python 3.8 or higher installed  
- Check: `python --version`

### 2. Clone / Download the project

```bash
cd attendance_management_system
```

### 3. Install optional dependencies

```bash
pip install -r requirements.txt
```

> Core functionality works without extra packages. Only charts and the date picker need them.

### 4. Run the application

```bash
python main.py
```

---

## 🔑 Default Login Credentials

| Field | Value |
|---|---|
| Username | admin |
| Password | admin123 |

---

## 🚀 How to Use

1. **Login** with admin credentials.
2. Navigate to **Students** → click **Add Student** to add students.
3. Go to **Mark Attendance** → select a date → mark Present/Absent → click **Save Attendance**.
4. Visit **Reports** to see per-student statistics and charts.
5. Use the **Export** tab to download CSV reports.

---

## 🔮 Future Enhancements

- Role-based access (Teacher / Admin / HOD)
- SMS / email notifications to defaulters
- Face recognition-based automatic attendance
- Dark mode toggle
- Mobile companion app
- Cloud database integration (PostgreSQL / Firebase)
- Barcode / QR code student ID scanning

---

## 👤 Author

**[Your Name]**  
B.Tech Computer Science Engineering  
[Your College Name] | [Year]

---

## 📄 License

This project is developed for educational purposes as a semester project.
