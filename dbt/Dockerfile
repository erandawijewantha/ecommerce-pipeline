FROM python:3.11-slim

WORKDIR /usr/app

RUN pip install dbt-core dbt-postgres

COPY . .

CMD ["dbt", "debug"]