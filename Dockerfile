FROM python:3.9-slim

WORKDIR /court_district_api

COPY requirements.txt .
RUN pip3 install --upgrade pip -r requirements.txt
COPY . .
EXPOSE 5000
