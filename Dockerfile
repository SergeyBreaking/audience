FROM python:3.9
COPY . /app
WORKDIR /app
RUN apt-get update
RUN pip install -r requirements.txt
RUN chmod +x gunicorn.sh
ENTRYPOINT ["./gunicorn.sh"]