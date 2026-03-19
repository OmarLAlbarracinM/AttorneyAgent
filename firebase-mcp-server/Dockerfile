# Usamos la imagen oficial de Python slim
FROM python:3.11-slim

# Configuramos variables de entorno para que Python no guarde bytecode y mande el output directo
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copiamos e instalamos los requerimientos
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el codigo fuente
COPY server.py .

# Exponemos el puerto 8080 (el que espera Cloud Run por defecto)
EXPOSE 8080

# Usamos ENTRYPOINT para ejecutar el servidor
ENTRYPOINT ["python", "server.py"]
