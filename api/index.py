import os
import sys
import traceback
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ngo_cms.settings')

import django
from django.core.management import call_command
from django.core.wsgi import get_wsgi_application

django.setup()

if os.environ.get('VERCEL_AUTO_MIGRATE', '0') == '1':
    try:
        call_command('migrate', interactive=False, run_syncdb=True, verbosity=0)
    except Exception:
        print('Vercel auto-migrate failed:', file=sys.stderr)
        traceback.print_exc()

if os.environ.get('VERCEL_COLLECTSTATIC', '1') == '1':
    try:
        static_root = os.environ.get('STATIC_ROOT', '/tmp/staticfiles')
        os.makedirs(static_root, exist_ok=True)
        call_command('collectstatic', interactive=False, verbosity=0)
    except Exception:
        print('Vercel collectstatic failed:', file=sys.stderr)
        traceback.print_exc()

app = get_wsgi_application()
