python manage.py makemigrations account --noinput
python manage.py makemigrations product --noinput
python manage.py makemigrations order --noinput
python manage.py makemigrations blog --noinput
python manage.py migrate
python manage.py migrate account --noinput
python manage.py migrate product --noinput
python manage.py migrate order --noinput
python manage.py migrate blog --noinput
python manage.py collectstatic --noinput
python manage.py generate_city
echo "from account.models import User; User.objects.create_superuser('09133456783', 'admin123')" | python manage.py shell
python manage.py runserver 0.0.0.0:80