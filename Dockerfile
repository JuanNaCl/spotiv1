# Usa una imagen base de Python oficial
FROM python:3.13-slim

# Establece el directorio de trabajo dentro del contenedor
WORKDIR /

# Copia el archivo de dependencias y las instala
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia el resto del código de la aplicación
COPY ./app /app

# Expone el puerto que usará la aplicación
EXPOSE 8000

# Comando para correr la aplicación con Uvicorn
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]