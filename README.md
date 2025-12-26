# Sistema de Gestión de Incidencias - Demo

## Descripción
Aplicación Django para registrar, gestionar y dar seguimiento a incidencias de una empresa de fabricación. 
Incluye:

- Registro de incidencias con categoría, prioridad y adjuntos.
- Asignación automática de responsables.
- Control de SLA con recordatorios y escalamiento.
- Exportación a CSV.
- Administración vía Django Admin.

## Requisitos
- Python 3.11+
- Django 5.2.9
- MySQL
- pip packages list en `requirements.txt`

## Instalación

```bash
git clone <repo-url>
cd incidencias

# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env  # configura tus variables
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```