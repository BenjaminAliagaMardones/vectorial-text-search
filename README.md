# Buscador Semántico Simple (Representación Vectorial de Texto)

## Cómo levantar el proyecto

### 1. Supabase
1. Crea un proyecto en [supabase.com](https://supabase.com).
2. En **SQL Editor**, ejecuta el contenido de [`supabase_setup.sql`](supabase_setup.sql).

### 2. Credenciales
```bash
cp .env.example .env
```
Rellena `SUPABASE_URL` y `SUPABASE_KEY` en el archivo `.env`.

### 3. Dependencias
```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Ejecutar (dos terminales, desde la raíz del proyecto)

**Backend:**
```bash
uvicorn app.backend.main:app --reload
```

**Frontend:**
```bash
streamlit run app/frontend/streamlit_app.py
```

La interfaz se abre en `http://localhost:8501`.
