# Tu web — Frontend + Backend

Estructura final del proyecto:

```
proyecto/
├── app.py                 ← Backend (Python + Flask + SQLite)
├── requirements.txt
├── database.db             ← se crea solo al iniciar (SQLite)
├── templates/
│   └── index.html          ← Frontend (HTML)
└── static/
    ├── css/
    │   └── style.css       ← Frontend (CSS)
    └── js/
        └── script.js       ← Frontend (JavaScript)
```

## Cómo correrlo

1. Instala Flask:
   ```
   pip install -r requirements.txt
   ```

2. Ejecuta el servidor:
   ```
   python app.py
   ```

3. Abre en el navegador:
   ```
   http://127.0.0.1:5000
   ```

Al arrancar, `app.py` crea automáticamente `database.db` con tres tablas:
- `productos`
- `pedidos`
- `pedido_items`

## Qué se hizo con tu archivo original

Tu `index.html` original tenía todo en un solo archivo (HTML + CSS + JS mezclados,
usando `localStorage` para el carrito, sin backend real). Se separó así:

- Todo el CSS (dentro de `<style>...</style>`) → `static/css/style.css`
- Todo el JavaScript (dentro de `<script>...</script>`, sin `src`) → `static/js/script.js`
- El HTML que queda en `templates/index.html` ahora carga esos archivos con
  `{{ url_for('static', filename=...) }}`, la sintaxis estándar de Flask para
  servir archivos estáticos.

## Nota importante

El carrito y las ofertas siguen usando `localStorage` en el navegador (igual que antes),
así que la web sigue funcionando visualmente igual. Ya dejé listas las rutas
`/api/productos` y `/api/pedidos` en `app.py` como punto de partida para que,
cuando quieras, migres esos datos de `localStorage` a SQLite de verdad
(por ejemplo, guardar los pedidos reales en la base de datos en vez de solo
en el navegador del cliente).
