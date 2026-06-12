# CV Generator

A lightweight Django application for creating, previewing, and downloading professional CVs as PDF files.

## Features

- Create a CV with personal details, summary, experience, education, and skills.
- Choose between three PDF templates:
  - `modern` — sidebar layout with accent color.
  - `classic` — professional two-column layout.
  - `minimal` — clean typography-focused layout.
- Generate downloadable PDFs using ReportLab.
- Manage CV records with create, detail, and delete views.

## Project structure

- `manage.py` — Django CLI entry point.
- `cv_generator/` — Django project configuration.
- `cvapp/` — main application:
  - `models.py` — CV, Experience, Education, Skill models.
  - `forms.py` — CV form and inline formsets for related sections.
  - `views.py` — home, create, detail, download, and delete views.
  - `pdf_generator.py` — PDF generation logic for templates.
  - `urls.py` — app routes.
- `templates/` — HTML templates.
- `static/` — static assets.
- `db.sqlite3` — local SQLite database.

## Installation

1. Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install django reportlab
```

3. Run migrations:

```bash
python manage.py migrate
```

## Running the app

Start the development server:

```bash
python manage.py runserver
```

Open the app in your browser:

```text
http://127.0.0.1:8000/
```

## Usage

- Use the home page to view recent CVs.
- Click `Create` to add a new CV and related sections.
- After saving, open the CV detail page to download the PDF.
- Use the delete option to remove an existing CV.

## Notes

- The app uses SQLite by default.
- PDF generation is handled by `cvapp/pdf_generator.py` with ReportLab.
- The `modern` template uses a stable Platypus API with a `onPage` callback to render the sidebar background.

## License

This project is provided as-is for demonstration and portfolio use.
