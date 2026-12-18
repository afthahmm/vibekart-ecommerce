import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vibecart.settings')

# Vercel looks for a variable named 'app' by default
application = get_wsgi_application()
app = application 
