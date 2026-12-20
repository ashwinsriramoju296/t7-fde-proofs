FROM python:3.12-slim
WORKDIR /app
COPY service.py fetch_data.sh ./
RUN bash fetch_data.sh
CMD ["python", "service.py"]
