# Comandos sencillos para instalar, generar datos, probar y ejecutar el proyecto.
# Las recetas mantienen un único punto de entrada tanto en Windows como en CI.

.PHONY: install seed test run tf-validate

# Instala el paquete editable junto con las dependencias necesarias para ejecutar tests.
install:
	pip install -e ".[dev]"

# Crea la base SQLite ficticia con los casos dorados y los datos de relleno.
seed:
	python data/seed/generate_data.py

# Ejecuta toda la suite de pruebas del proyecto.
test:
	pytest -q

# Arranca la API local con recarga automática durante el desarrollo.
run:
	uvicorn agente.api:app --reload

# Comprueba el formato y la validez sintáctica de la infraestructura Terraform.
tf-validate:
	cd infra/terraform && terraform fmt -check -recursive && terraform init -backend=false && terraform validate
