FROM python:3.11-slim

# Evitar que Python genere archivos .pyc y habilitar logs sin buffer
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# Instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto de la aplicación
COPY . .

# Cloud Run escucha en el puerto 8080 por defecto
EXPOSE 8080

# Usuario no-root para seguridad
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# Comando de ejecución
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]