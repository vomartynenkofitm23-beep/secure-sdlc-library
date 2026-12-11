FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
ENV FLASK_APP=src/app.py DB_PATH=/data/library.sqlite3
RUN mkdir /data
EXPOSE 5000
RUN useradd -r -u 10001 app && chown app /data
USER app
CMD ["sh", "-c", "python src/db.py && waitress-serve --listen=0.0.0.0:5000 --app-dir=src app:app"]
