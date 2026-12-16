MYNTRA DJANGO PROJECT - ORGANIZED

Main URL file:
  myntra_config/urls.py

App URL file:
  shop/urls.py

Templates:
  templates/*.html

Static assets:
  static/css/*.css
  static/js/
  static/images/

Uploaded product media:
  media/products/

Important:
  Do not include myntra_config.urls inside shop/urls.py.
  Do not use links such as about.html or contact.html. Use Django {% url %} tags.

Run:
  python manage.py check
  python manage.py migrate
  python manage.py runserver
