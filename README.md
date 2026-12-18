# VibeKart

**Good vibes. Great products.**

A full-stack e-commerce web application built as a developer portfolio and résumé project, designed to provide a clean and intuitive online shopping experience.

[Live Demo](https://vibekart-ecommerce-website.vercel.app/) · [Source Repository](https://github.com/afthahmm/vibekart-ecommerce) · [Contact](mailto:afthahbinrafi.official@gmail.com)

## Project overview

VibeKart is a general-purpose online store covering fashion, electronics, beauty, home & living, watches and accessories. The project combines a Django backend with a custom storefront and cloud-based data and media storage.

## Screenshots

<table>
<tr>
<td width="50%"><img src="./Screenshot%202026-12-18%20195551.png" alt="VibeKart homepage" width="100%"><br><b>Homepage</b></td>
<td width="50%"><img src="./Screenshot%202026-12-18%20195626.png" alt="Shopping cart" width="100%"><br><b>Shopping cart</b></td>
</tr>
<tr>
<td width="50%"><img src="./Screenshot%202026-12-18%20195640.png" alt="Store footer" width="100%"><br><b>Store footer</b></td>
<td width="50%"><img src="./Screenshot%202026-12-18%20195702.png" alt="Customer account login" width="100%"><br><b>Customer account</b></td>
</tr>
</table>

## Features

- Branded storefront with product categories and promotional imagery
- Product browsing and shopping cart interface
- Customer login and registration interface
- Order navigation and customer account experience
- Django backend and administration
- Cloud database and product media storage
- Custom HTML templates and CSS styling

## Technology stack

| Layer | Technology |
| --- | --- |
| Frontend | HTML, CSS, Django templates |
| Backend | Python 3.14, Django 6.0.4 |
| Database | Supabase PostgreSQL; SQLite for local development |
| Media storage | Supabase Storage, django-storages, boto3 |
| Static files | WhiteNoise |
| Image processing | Pillow |
| Deployment | Vercel |
| Version control | Git and GitHub |

## Architecture

```text
Customer browser
       |
Django templates and application views
       |
       +-- Supabase PostgreSQL (application data)
       +-- Supabase Storage (product media)
       +-- WhiteNoise (static assets)
```

## Local development

Requirements: Python 3.14, Git and access to the repository. Configure the database and storage environment variables according to the Django settings before using cloud services. Never commit credentials.

Windows CMD:

```bat
git clone https://github.com/afthahmm/vibekart-ecommerce.git
cd vibekart-ecommerce
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser. The repository may require authorised access.

## Deployment

The application is hosted on Vercel. GitHub Pages is not the application runtime because it only hosts static content and cannot execute the Django backend.

- Production demo: https://vibekart-ecommerce-website.vercel.app/
- GitHub Pages (not a working application demo): https://afthahmm.github.io/vibekart-ecommerce/

## Development credits

**Developer:** Afthah MM (Afthah Bin Rafi)

- Backend: fully human-developed by the developer.
- UI     : manually designed with AI assistance.
- Purpose: e-commerce selling website and full-stack résumé/portfolio project.

**Email:** [afthahbinrafi.official@gmail.com](mailto:afthahbinrafi.official@gmail.com)

## Project status

Portfolio project with a deployed storefront. Payment processing, production security and complete end-to-end checkout are not claimed as verified here.
