# Windows VS Code Setup Guide

## Complete Windows Setup Guide for IC Chamber Project

This guide will help you download, set up, and run the IC Chamber Django project on Windows using VS Code without any errors.

## Prerequisites

Before starting, ensure you have:
- Windows 10 or Windows 11
- Administrative privileges on your computer
- Stable internet connection

## Step 1: Install Required Software

### 1.1 Install Python 3.11

1. Go to [Python.org](https://www.python.org/downloads/)
2. Download Python 3.11.x (latest stable version)
3. **IMPORTANT**: During installation, check "Add Python to PATH"
4. Click "Install Now"
5. Verify installation by opening Command Prompt and typing:
   ```cmd
   python --version
   ```

### 1.2 Install Git

1. Go to [Git-scm.com](https://git-scm.com/download/win)
2. Download Git for Windows
3. Install with default settings
4. Verify installation:
   ```cmd
   git --version
   ```

### 1.3 Install Node.js (for frontend assets)

1. Go to [Node.js.org](https://nodejs.org/)
2. Download the LTS version
3. Install with default settings
4. Verify installation:
   ```cmd
   node --version
   npm --version
   ```

### 1.4 Install VS Code

1. Go to [code.visualstudio.com](https://code.visualstudio.com/)
2. Download VS Code for Windows
3. Install with default settings

## Step 2: Install VS Code Extensions

Open VS Code and install these essential extensions:

1. **Python** (by Microsoft) - Python language support
2. **Django** (by Baptiste Darthenay) - Django template syntax highlighting
3. **GitLens** (by GitKraken) - Git integration
4. **HTML CSS Support** - Web development support
5. **JavaScript (ES6) code snippets** - JS development support
6. **Prettier - Code formatter** - Code formatting
7. **Auto Rename Tag** - HTML tag editing

## Step 3: Download the Project

### 3.1 Clone the Repository

1. Open Command Prompt or PowerShell
2. Navigate to where you want the project:
   ```cmd
   cd C:\Users\YourUsername\Desktop
   ```
3. Clone the repository:
   ```cmd
   git clone https://github.com/REVANSH-HACKER/IC-.git
   cd IC-
   ```

### 3.2 Open in VS Code

1. Open VS Code
2. File → Open Folder
3. Select the `IC-` folder you just cloned

## Step 4: Set Up Python Environment

### 4.1 Create Virtual Environment

Open VS Code terminal (Terminal → New Terminal) and run:

```cmd
# Navigate to the main Django project
cd main

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your command prompt.

### 4.2 Install Python Dependencies

```cmd
# Install all required packages
pip install django gunicorn pillow psycopg2-binary python-decouple whitenoise

# Or install from requirements file if available
pip install -r requirements.txt
```

## Step 5: Configure the Project

### 5.1 Environment Configuration

1. In the `main` folder, create a `.env` file:
   ```cmd
   type nul > .env
   ```

2. Edit the `.env` file in VS Code and add:
   ```env
   DEBUG=True
   SECRET_KEY=your-secret-key-here
   ALLOWED_HOSTS=localhost,127.0.0.1,*.replit.dev
   ```

### 5.2 Database Setup

```cmd
# Create database migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser
```

## Step 6: Run the Project

### 6.1 Start the Development Server

```cmd
# Make sure virtual environment is activated
venv\Scripts\activate

# Start Django server
python manage.py runserver 0.0.0.0:5000
```

### 6.2 Access the Website

1. Open your web browser
2. Go to: `http://localhost:5000`
3. You should see the IC Chamber website

## Step 7: VS Code Configuration

### 7.1 Configure Python Interpreter

1. Open Command Palette (Ctrl+Shift+P)
2. Type "Python: Select Interpreter"
3. Select the interpreter from your `venv` folder:
   ```
   .\main\venv\Scripts\python.exe
   ```

### 7.2 VS Code Settings

Create `.vscode/settings.json` in your project root:
```json
{
    "python.defaultInterpreterPath": "./main/venv/Scripts/python.exe",
    "python.terminal.activateEnvironment": true,
    "files.associations": {
        "*.html": "html"
    },
    "emmet.includeLanguages": {
        "django-html": "html"
    }
}
```

## Common Issues and Solutions

### Issue 1: Python not found
**Solution**: Reinstall Python and ensure "Add to PATH" is checked.

### Issue 2: Permission denied errors
**Solution**: Run Command Prompt as Administrator.

### Issue 3: Port already in use
**Solution**: Use a different port:
```cmd
python manage.py runserver 0.0.0.0:8000
```

### Issue 4: Module not found errors
**Solution**: Ensure virtual environment is activated:
```cmd
venv\Scripts\activate
```

### Issue 5: Static files not loading
**Solution**: Collect static files:
```cmd
python manage.py collectstatic
```

## Development Workflow

### Daily Development Process:

1. **Start Development**:
   ```cmd
   cd IC-/main
   venv\Scripts\activate
   python manage.py runserver 0.0.0.0:5000
   ```

2. **Make Changes**: Edit files in VS Code

3. **Apply Database Changes** (if you modify models):
   ```cmd
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Version Control**:
   ```cmd
   git add .
   git commit -m "Your commit message"
   git push
   ```

## Admin Panel Access

1. Create a superuser:
   ```cmd
   python manage.py createsuperuser
   ```

2. Access admin at: `http://localhost:5000/admin`

## Project Structure

```
IC-/
├── main/                 # Django project root
│   ├── manage.py        # Django management script
│   ├── core/            # Project settings
│   ├── app/             # Main application
│   ├── platforms/       # Platforms app
│   ├── events/          # Events app
│   ├── templates/       # HTML templates
│   ├── static/          # CSS, JS, images
│   └── venv/            # Virtual environment
└── README.md
```

## Support

If you encounter any issues:

1. Check the Django server logs in the terminal
2. Verify all dependencies are installed
3. Ensure your virtual environment is activated
4. Check that you're in the correct directory (`IC-/main`)

## Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [VS Code Python Tutorial](https://code.visualstudio.com/docs/python/python-tutorial)
- [Git Basics](https://git-scm.com/book/en/v2/Getting-Started-Git-Basics)

---

**Success!** Your IC Chamber Django project should now be running successfully on Windows with VS Code.