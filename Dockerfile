FROM python:3.10-alpine3.14

ENV DJANGO_SUPERUSER_PASSWORD=admin

RUN apk --no-cache add postgresql-libs postgresql-dev gcc python3-dev musl-dev git

WORKDIR /app
COPY ./ /app

RUN pip install -r requirements.txt

#RUN python manage.py makemigrations account --noinput && \
#    python manage.py makemigrations --noinput && \
#    python manage.py migrate account --noinput && \
#    python manage.py migrate --noinput && \
#    python manage.py generate_city && \
#    python manage.py createsuperuser --phone 09133456789 --noinput && \
#    python manage.py collectstatic --noinput;


EXPOSE 80
CMD ["sh", "./runserver.sh"]

#CMD python manage.py runserver 0.0.0.0:80
