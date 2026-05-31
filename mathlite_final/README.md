# MathLite IDE

Intérprete web para el DSL MathLite — Proyecto Final Lenguajes Formales 2026-1

## Estructura
```
mathlite_web/
├── app.py                  ← Backend Flask (endpoints)
├── requirements.txt
├── render.yaml             ← Configuración despliegue en Render
├── static/
│   └── index.html          ← Interfaz web completa (5 pestañas)
├── lexer/
├── parser/
├── semantic/
└── interpreter/
```

## Correr localmente
```bash
pip install -r requirements.txt
python app.py
# Abrir http://localhost:5000
```

## Endpoints
- `POST /ejecutar`           → recibe código, devuelve tokens+AST+errores+salida
- `GET  /pruebas`            → lista los 25 casos
- `POST /pruebas/ejecutar/N` → ejecuta el caso N individualmente
- `GET  /historial`          → últimos registros de Firebase

## Firebase (opcional)
1. Crear proyecto en https://console.firebase.google.com
2. Generar credenciales de servicio (JSON)
3. Guardar como `firebase_credentials.json` en la raíz
4. O configurar variable de entorno `FIREBASE_CREDENTIALS` en Render

## Desplegar en Render
1. Subir el proyecto a GitHub
2. Conectar repositorio en https://render.com
3. Build command: `pip install -r requirements.txt`
4. Start command: `python app.py`
5. Agregar variable de entorno `FIREBASE_CREDENTIALS` con la ruta del JSON
