# Imagen reproducible para ejecutar la API en Azure Container Apps.
FROM python:3.11-slim

# Directorio de trabajo estable para rutas relativas como data/compras.db.
WORKDIR /app

# Evita escribir bytecode y hace las ejecuciones menos ruidosas en contenedores.
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Instala primero el paquete y las dependencias HTTP necesarias.
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir -e .

# Copia datos semilla y código que no forman parte del paquete editable.
COPY data ./data

# La base se genera al construir o arrancar para tener datos ficticios reproducibles.
RUN python data/seed/generate_data.py

# Expone la API del contenedor y arranca el servidor síncrono en el puerto requerido.
EXPOSE 8000
CMD ["uvicorn", "agente.api:app", "--host", "0.0.0.0", "--port", "8000"]
