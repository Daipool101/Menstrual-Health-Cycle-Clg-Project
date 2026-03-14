# Menstrual Health Cycle Tracker

A web-based application for tracking menstrual cycles, moods, symptoms, and predictions. Built with Flask, SQLAlchemy, and a modern UI.

## Features

- User authentication (login/signup)
- Period date tracking with cycle length
- Next period prediction
- Mood and symptoms logging
- Calendar view with period highlights
- Health tips page
- Local SQLite database (no external dependencies)

## Prerequisites

- Python 3.8 or higher installed on your system
- Internet connection for initial package installation

## Setup Instructions

Follow these steps to run the application on your local machine:

### 1. Download and Extract
- Download the project zip file and extract it to a folder on your computer.
- Open a terminal/command prompt and navigate to the extracted folder (where `app.py` is located).

### 2. Create a Virtual Environment (Recommended)
This keeps dependencies isolated and prevents conflicts.

```bash
# On Windows (PowerShell)
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
With the virtual environment activated:

```bash
pip install -r requirements.txt
```

This will install all required packages (Flask, SQLAlchemy, etc.).

### 4. Run the Application
Start the development server:

```bash
python app.py
```

### 5. Access the Application
- Open your web browser
- Go to: `http://127.0.0.1:5000/`
- Create an account or log in
- Start tracking your cycles!

## Database

- The app uses SQLite (file-based database)
- Database file (`menstrual_cycle.db`) is created automatically on first run
- All data is stored locally on your machine

## Troubleshooting

### Common Issues

**"python command not found"**
- Ensure Python 3.8+ is installed and added to your PATH
- On Windows, use `python` instead of `python3`

**"Permission denied" on Windows**
- Run your terminal as Administrator, or use PowerShell

**Port 5000 already in use**
- The app runs on port 5000 by default
- If blocked, close other apps or modify `app.py` to use a different port

**Import errors after installation**
- Ensure you're in the virtual environment (`venv` activated)
- Try reinstalling: `pip install -r requirements.txt`

### Getting Help

If you encounter issues:
1. Check that all steps were followed exactly
2. Ensure Python version is 3.8 or higher
3. Try running without virtual environment (though not recommended)

## Project Structure

```
menstrual_health_cycle/
├── app.py                 # Main Flask application
├── models.py              # Database models (SQLAlchemy)
├── requirements.txt       # Python dependencies
├── static/
│   └── style.css          # CSS styles
└── templates/             # HTML templates
    ├── layout.html
    ├── login.html
    ├── signup.html
    ├── dashboard.html
    └── tips.html
```

## Security Notes

- Passwords are hashed using Werkzeug
- All data is stored locally (no cloud sync)
- For production use, consider additional security measures

## License

This project is for personal use. Modify and distribute as needed.