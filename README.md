# OpenHR

**OpenHR** is a lightweight, open-source Human Resource Management System built with Python, Flask and SQLite. It provides a simple starting point for teams that want to manage employee records, daily attendance and leave requests in one place.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.x-black.svg)

## Features

- **Dashboard:** Employee totals, active/on-leave counts, pending requests and department distribution.
- **Employee directory:** Add, search and delete employee records.
- **Attendance:** Record daily employee check-in and check-out times.
- **Leave management:** Submit leave requests and approve or reject pending requests.
- **Responsive interface:** Desktop and mobile-friendly layout.
- **Local database:** SQLite database is created automatically on first run.

## Screenshots

Add screenshots of your running application to a `screenshots/` folder and embed them here.

## Requirements

- Python 3.10 or newer
- pip

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/OpenHR.git
cd OpenHR
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run OpenHR

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

The `openhr.db` SQLite database is created automatically in the project directory and populated with sample employees on first run.

## Demo data

The first launch creates five sample employees so you can explore the dashboard and features immediately. You can delete these records and add your own.

## Project structure

```text
OpenHR/
├── app.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── employees.html
│   ├── attendance.html
│   └── leaves.html
└── static/
    └── css/
        └── style.css
```

## Important security notes

This repository is an educational/community starter application, not yet a production-ready HRIS.

Before deploying it for real employee data:

- Add authentication, secure password storage and role-based access control.
- Add CSRF protection to all state-changing forms.
- Replace the development secret key with a strong secret stored in an environment variable.
- Disable Flask debug mode and use a production WSGI server.
- Add input validation, audit logs, backups and data-retention controls.
- Use HTTPS and review applicable employment, privacy and data-protection requirements.
- Restrict access to sensitive employee information.

Do not use the demo version to store real or sensitive employee data.

## Contributing

Contributions are welcome!

1. Fork the repository.
2. Create a branch: `git checkout -b feature/your-feature`.
3. Commit your changes: `git commit -m "Add your feature"`.
4. Push the branch: `git push origin feature/your-feature`.
5. Open a pull request.

Please include a clear description of the change and test it locally before submitting.

## Roadmap

- [ ] User authentication and role-based permissions
- [ ] Employee profile editing
- [ ] Leave balances and configurable leave policies
- [ ] Attendance reports and CSV export
- [ ] Payroll preparation and payslip records
- [ ] Email notifications
- [ ] Automated tests and CI workflow
- [ ] Docker deployment

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for details.
