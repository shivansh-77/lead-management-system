# Advanced Lead Management (Flask + MySQL)

A simple but functional **Lead Management System** built with **Flask**, **SQLAlchemy**, and **MySQL (XAMPP/Apache)**.  
It helps track contacts, auto-create followups, and maintain a history of every followup update.

---

## ✨ Features

- **Contacts CRUD**
  - Add new contacts with details like company, person, lead priority, etc.
  - Automatically creates a followup entry on new contact creation.
- **Followups**
  - Update followups with next date/time, status, amounts, and notes.
  - Every update is **saved into history**.
- **Followup History**
  - Full log of all updates (date, time, status, notes).
- **UI**
  - Sidebar navigation
  - Bootstrap 5 responsive design
  - Action icons (info, edit, delete, update)

---

## Quick Start

1. **Create DB in XAMPP**  
   Start Apache & MySQL in XAMPP. Open `http://localhost/phpmyadmin` and create a database named `lead_management` (or your choice).

2. **Configure environment**  
   Copy `.env.example` to `.env` and set your local MySQL creds:

```
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=lead_management
SECRET_KEY=change-me
```

3. **Install & run**

```bash
python -m venv venv
# Windows PowerShell
.\venv\Scripts\Activate.ps1

# or Command Prompt
venv\Scripts\activate

pip install -r requirements.txt
python app.py
```

Then open: http://127.0.0.1:5000

> On first run, tables are created automatically.

---

## 📸 Screenshots

Below are a few previews of the app in action.  
All screenshots are from the live local Flask app running with MySQL (XAMPP) in Apache Server.

| Page                                   | Screenshot                                         |
| -------------------------------------- | -------------------------------------------------- |
| 🧾 **All Contacts**                    | ![Contacts Page](static/Contact_Page.png)          |
| ➕ **Add New Contact**                 | ![Add Contact](static/Contact_add_page.png)        |
| ✏️ **Update Contact / Edit Lead**      | ![Contact Update](static/Contact_update.png)       |
| 📅 **Followups Overview**              | ![Followups](static/Followups.png)                 |
| 🔄 **Followup Update Form**            | ![Followup Update](static/Followup_Updates.png)    |
| 🗒️ **Reporting Details / History Log** | ![Reporting Details](static/Reporting_Details.png) |

_Built with ❤️ using Flask and MySQL._ by Shivansh

