FROM python:3.11-slim
WORKDIR /app

# Install requirements from the environment folder
COPY environment/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy application sources from the environment directory into the image
COPY environment/ .

# Run with gunicorn on port 10000
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:10000"]
