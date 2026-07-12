# Indrajit Ghosh - Professional Flask Portfolio & Services Website

A production-quality Flask web application that showcases the research and custom software engineering work of Indrajit Ghosh, Postdoc Researcher in Mathematics at IIT Kanpur.

This website uses the **Flask Application Factory pattern** with a modular blueprint architecture, secure forms with mathematical verification (Math CAPTCHA) to mitigate spam, robust email sending (via SMTP or a custom Hermes Email API), local logging of form entries to JSON (guaranteeing message delivery), and a premium dark cyber-academic CSS interface with glassmorphism effects.

---

## Features

1. **Academic-Professional Focus:** Showcases mathematical research at IIT Kanpur and ISI Bangalore alongside software engineering services.
2. **Modular Architecture:** Organized into clean, distinct modules for pages, contact forms, configurations, and data models.
3. **Spam Mitigation:** Custom mathematical CAPTCHA that aligns with Indrajit's academic background, verifying human interaction without heavy external widgets.
4. **Persistent Form Inquiries:** Contact requests are automatically backed up in a structured local file (`submissions.json`) in addition to triggering email alerts.
5. **Modern, Responsive Design:** Midnight theme with glowing gradients, glassmorphism headers, responsive navigation, hover micro-animations, and full compatibility with mobile devices.

---

## Directory Structure

```text
portfolio_website/
│
├── config.py                 # Application configuration (Dev, Prod, Test)
├── run.py                    # Application entry point
├── requirements.txt          # Package dependencies
├── .env                      # Local environment variables (git-ignored)
├── submissions.json          # File database logging contact submissions
│
├── app/                      # Application Package
│   ├── __init__.py           # Flask App Factory (create_app)
│   ├── models.py             # Data structures for Projects & Services
│   │
│   ├── main/                 # Main Blueprint (Home, About, Services, Portfolio)
│   │   ├── __init__.py
│   │   └── routes.py         # Route handlers for pages
│   │
│   ├── contact/              # Contact Blueprint
│   │   ├── __init__.py
│   │   ├── forms.py          # Flask-WTF Contact Form and validation logic
│   │   └── routes.py         # Form processing, captcha, & email routines
│   │
│   ├── static/               # Public assets
│   │   ├── css/
│   │   │   └── style.css     # Theme stylesheet (midnight base & glows)
│   │   ├── js/
│   │   │   └── main.js       # Navbar interactions & auto-fading flash banners
│   │   └── img/
│   │       └── profile.jpg   # Converted and optimized profile photo
│   │
│   └── templates/            # Jinja2 Layout Templates
│       ├── base.html         # Global template frame
│       ├── errors/           # Custom error pages
│       │   ├── 404.html      # 404 Page Not Found (Math-themed)
│       │   └── 500.html      # 500 Internal Error (Math-themed)
│       ├── main/             # General templates (index, about, etc.)
│       │   ├── index.html
│       │   ├── about.html
│       │   ├── services.html
│       │   └── portfolio.html
│       └── contact/
│           └── contact.html  # Contact form rendering page
│
└── utils/                    # Utility scripts
    └── convert_image.py      # Automated script to convert HEIC to optimized JPEG
```

---

## Setup & Running Locally

### 1. Create a Virtual Environment

Open PowerShell (Windows) or Terminal (Mac/Linux) in the project directory:

```bash
# Create the virtual environment folder
python -m venv .venv

# Activate the virtual environment
# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# On Windows (CMD):
.\.venv\Scripts\activate.bat
# On macOS/Linux:
source .venv/bin/activate
```

### 2. Install Dependencies

With the virtual environment active, run:

```bash
pip install -r requirements.txt
```

### 3. Setup Configuration (.env)

The local configurations are loaded from `.env`. The project comes pre-configured with a template `.env` file. You can adjust the parameters as needed:

* `SECRET_KEY`: Private cryptographic key for session verification (WTF CSRF protection).
* `CONTACT_RECIPIENT`: Email address where you want to receive notifications.
* `SUBMISSIONS_LOG_PATH`: Destination path for saving contact logs locally (defaults to `submissions.json`).

### 4. Running the Development Server

Execute the entrypoint:

```bash
python run.py
```

The server will initialize at `http://localhost:5000/`.

---

## Technical Specifications

### HEIC Profile Image Conversion
The application contains an automated utility script (`utils/convert_image.py`) that reads the file `~/Downloads/dp.heic`, registers a PIL decoder, converts the image color space to RGB, scales it to a max-resolution boundary (800x800 px) for optimal web performance, and writes it directly to the assets folder as `profile.jpg`.

### Contact Form Delivery Options
When a visitor completes the Contact form, the application acts as follows:
1. **Verifies Mathematical Riddle:** The solver's result must match the dynamically cached answer stored in the visitor's secure session.
2. **Local Backup Logging:** Saves the message body, sender info, ID, and a timestamp into `submissions.json`.
3. **Hermes API Forwarding (Option A):** If `HERMES_API_KEY` is set in the environment variables, the system executes an HTTP POST to forward the request through your custom Hermes Bot API.
4. **SMTP Forwarding (Option B):** If standard mail variables (`MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_SERVER`) are defined, the system connects via TLS to forward the notification email to the `CONTACT_RECIPIENT`.

---

## Deployment Recommendations

This project is fully ready for deployment on modern platforms.

### PythonAnywhere
Since several of Indrajit's existing tools (Slotify, ExpenseWise, MindCanvas, Hermes) are hosted on PythonAnywhere, it is a great choice:
1. Upload the code files (excluding `.venv` and `submissions.json`).
2. Set up a Web App pointing to the project folder.
3. Configure the Python version and configure the WSGI file:
   ```python
   import sys
   path = '/home/yourusername/portfolio_website'
   if path not in sys.path:
       sys.path.insert(0, path)
   from run import app as application
   ```
4. Set environment variables on PythonAnywhere using a `.env` file or within the WSGI script.

### Render
As the academic portfolio is currently hosted on Render:
1. Push this project to GitHub.
2. In the Render Dashboard, create a new **Web Service**.
3. Choose the repository and specify:
   * **Environment:** Python
   * **Build Command:** `pip install -r requirements.txt`
   * **Start Command:** `gunicorn run:app`
4. Set Environment Variables under the Render service settings (e.g. `FLASK_ENV=production`, `SECRET_KEY=your_secure_hash`).

---

## Future Improvements

1. **SQLite DB Migration:** Transition from the JSON logger to a SQLite backend with SQLAlchemy integration if custom database queries or administration panels are required.
2. **Admin Dashboard:** Implement a password-protected admin route `/admin/messages` to view, archive, or reply to contact messages directly from the website.
3. **Hermes API Dashboard Integration:** Embed live API request charts, showing dispatch rates for the Hermes API using a customized client panel.
4. **Dynamic Captcha Complexity:** Increase the CAPTCHA variation (e.g., simple algebraic equations like `2x = 8, solve for x` or basic matrix determinants) as a playful nod to Indrajit's research scope.
