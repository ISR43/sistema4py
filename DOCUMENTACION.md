# API Calculadora de Materiales Knauf — Documentación

Backend **Django + Django REST Framework** que calcula materiales para tabiques
Knauf (sistemas Tabique Común, W111, W112, W115, W116). La lógica fue portada
fielmente desde `sistema4.html`.

- **Sin base de datos** (stateless: solo calcula y responde).
- **CORS habilitado** (`CORS_ALLOW_ALL_ORIGINS = True`) para consumo desde el
  navegador / `sistema4.html`.
- Probador web en la raíz (`/`) para probar la API visualmente.

---

## 1. Instalación y ejecución

```bash
# (Opcional) crear y activar virtualenv
pip install -r requirements.txt

# Levantar el servidor de desarrollo
python manage.py runserver
# → http://127.0.0.1:8000/
```

No hace falta `migrate` (no se usa DB). Si querés cambiar el puerto:

```bash
python manage.py runserver 8765
```

---

## 2. Endpoints

| Método | URL                       | Descripción                                    |
|--------|---------------------------|------------------------------------------------|
| `POST` | `/api/calcular/`          | Cálculo principal (medidas + opciones + modo). |
| `POST` | `/api/calcular/agrupado/` | Igual pero fuerza `modo = grouped`.            |
| `GET`  | `/api/sistemas/`          | Lista de sistemas Knauf y rangos de altura.    |
| `GET`  | `/api/opciones/`          | Catálogo de opciones personalizables.         |
| `GET`  | `/`                       | Probador HTML interactivo.                     |

---

## 3. `POST /api/calcular/`

### Request (JSON)

| Campo       | Tipo     | Req | Default     | Descripción |
|-------------|----------|-----|-------------|-------------|
| `medidas`   | string   | Sí  | —           | Medidas en metros. Formatos: `8x3`, `8*3`, `8/3`, o múltiples `8x3+5x2.6`. Cada lado entre 0 y 50 m. |
| `modo`      | string   | No  | `separate`  | `separate` (desglose por tabique) o `grouped` (materiales agrupados por sistema). |
| `opciones`  | object   | No  | ver defaults | Datos personalizados (ver abajo). |

#### `opciones` (todas opcionales, con defaults del HTML)

| Campo       | Tipo    | Default | Valores válidos |
|-------------|---------|---------|-----------------|
| `cinta`     | string  | `papel`   | `papel`, `fibra` |
| `tarugo`    | string  | `1157`    | `1157`, `357`, `1158`, `1162`, `1163`, `1166` |
| `placa`     | string  | `std240`  | `std240`, `std260`, `std300`, `rh240`, `rh260`, `rh300` |
| `perf99`    | boolean | `false`   | `true` / `false` (solo aplica a Tabique Común) |
| `aislacion` | boolean | `false`   | `true` / `false` (lana + banda + sellador) |
| `pintura`   | object  | `null`    | `{"linea": "premium"}` o `{"linea": "econove"}` |

### Ejemplo mínimo

```bash
curl -X POST http://127.0.0.1:8000/api/calcular/ \
  -H "Content-Type: application/json" \
  -d '{"medidas": "8x3"}'
```

### Ejemplo con datos personalizados (JSON completo)

```bash
curl -X POST http://127.0.0.1:8000/api/calcular/ \
  -H "Content-Type: application/json" \
  -d '{
    "medidas": "8x3+5x2.6",
    "modo": "grouped",
    "opciones": {
      "cinta": "fibra",
      "tarugo": "1158",
      "placa": "std260",
      "perf99": false,
      "aislacion": true,
      "pintura": { "linea": "premium" }
    }
  }'
```

### Response (JSON) — `200 OK`

```json
{
  "medidas_input": "8x3+5x2.6",
  "modo": "grouped",
  "cantidad_tabiques": 2,
  "area_total_m2": 37.0,
  "opciones_usadas": {
    "cinta": "fibra",
    "tarugo": "1158",
    "placa": "std260",
    "perf99": false,
    "aislacion": true,
    "pintura": { "linea": "premium" }
  },
  "tabiques": [
    {
      "medida": "8.00 × 3.00 m",
      "largo": 8.0,
      "alto": 3.0,
      "sistema": "Tabique Común",
      "separacion": 0.4,
      "es_referencia": true,
      "listado": [
        { "cod": "259", "desc": "MONTANTES 69×35 mm x 2,6 m", "cant": 25, "u": "barras" },
        { "cod": "266", "desc": "Soleras 70 x 35 mm x 2,6 m", "cant": 7, "u": "barras" }
      ]
    }
  ],
  "agrupado": [
    {
      "sistema": "Tabique Común",
      "separacion": 0.4,
      "listado": [
        { "cod": "259", "desc": "MONTANTES 69×35 mm x 2,6 m", "cant": 39, "u": "barras" }
      ]
    }
  ],
  "pintura": {
    "linea": "premium",
    "area_pintura_m2": 74.0,
    "litros_pintura": 18.5,
    "litros_sellador": 1.23,
    "envases": [
      { "cod": "1201", "desc": "LATEX PREMIUM BLANCO 10 LTS", "cant": 1 },
      { "cod": "1200", "desc": "LATEX PREMIUM BLANCO 4 LTS", "cant": 3 }
    ],
    "sellador": [
      { "cod": "289", "desc": "SELLADOR FIJADOR ANCLAFLEX 4 LT", "cant": 1 }
    ]
  }
}
```

### Response de error — `400 Bad Request`

```json
{ "medidas": ["No se reconocen medidas válidas. Formatos: 8x3, 8*3, 8/3, o múltiples 8x3+5x2.6 (cada lado entre 0 y 50 m)."] }
```

---

## 4. `GET /api/sistemas/`

Lista los sistemas Knauf válidos y sus rangos de altura.

```bash
curl http://127.0.0.1:8000/api/sistemas/
```

```json
{
  "sistemas": [
    { "nombre": "Tabique Común", "alto_min": 0, "alto_max": 3.0, "separacion": 0.4, "double_placa": false, "es_referencia": true, "descripcion": "Cálculo de referencia (1 capa x 2 lados)" },
    { "nombre": "W111", "alto_min": 3.0, "alto_max": 3.33, "separacion": "0.6 si alto<=3.01 sino 0.4", "double_placa": false, "es_referencia": false, "descripcion": "1 capa x 2 lados" },
    { "nombre": "W112", "alto_min": 3.33, "alto_max": 3.99, "separacion": "0.6 si alto<=3.61 sino 0.4", "double_placa": true, "es_referencia": false, "descripcion": "2 capas x 2 lados" },
    { "nombre": "W115", "alto_min": 3.99, "alto_max": 6.08, "separacion": "0.6 si alto<=5.49 sino 0.4", "double_placa": true, "es_referencia": false, "descripcion": "2 capas x 2 lados, montantes/soleras x2" },
    { "nombre": "W116", "alto_min": 6.08, "alto_max": 9.90, "separacion": "0.6 si alto<=8.95 sino 0.4", "double_placa": true, "es_referencia": false, "descripcion": "2 capas x 2 lados, montantes/soleras x2" }
  ],
  "alturas_maximas": { "Tabique Común": "3.00 m", "W111": "3.33 m", "W112": "3.99 m", "W115": "6.08 m", "W116": "9.90 m" }
}
```

---

## 5. `GET /api/opciones/`

Catálogo de opciones personalizables con sus valores válidos y los defaults.

```bash
curl http://127.0.0.1:8000/api/opciones/
```

Devuelve los valores aceptados para `cinta`, `tarugo`, `placa`, `pintura.linea`,
`perf99`, `aislacion` y `modo`, más el objeto `defaults`.

---

## 6. Formato del campo `medidas`

- **Un tabique:** `8x3`, `8*3`, `8/3` (separador `x`, `*` o `/`).
- **Varios tabiques:** separados con `+` o `-`: `8x3+5x2.6`, `10x4-3x2.7`.
- Cada lado debe estar entre `0` y `50` metros.
- Se aceptan decimales con `.` o `,` (ej: `2.6` o `2,6`).
- El lado mayor siempre se toma como **largo** y el menor como **alto**.

---

## 7. Cómo se elige el sistema

Según la **altura** del tabique:

| Altura          | Sistema        | Capas×lados | Notas |
|-----------------|----------------|-------------|-------|
| ≤ 3.00 m        | Tabique Común  | 1 × 2       | Referencia, sep 40 cm |
| 3.00 – 3.33 m   | W111           | 1 × 2       | sep 60 si ≤3.01, sino 40 |
| 3.33 – 3.99 m   | W112           | 2 × 2       | sep 60 si ≤3.61, sino 40 |
| 3.99 – 6.08 m   | W115           | 2 × 2       | montantes y soleras ×2, sep 60 si ≤5.49 |
| 6.08 – 9.90 m   | W116           | 2 × 2       | montantes y soleras ×2, sep 60 si ≤8.95 |
| > 9.90 m        | ERROR          | —           | Altura excede límites |

---

## 8. Estructura del proyecto

```
sistema4/
├── sistema4.html            # frontend original (sin modificar)
├── test.html               # probador web interactivo (servido en /)
├── manage.py
├── requirements.txt
├── DOCUMENTACION.md        # este archivo
├── backend/
│   ├── settings.py         # INSTALLED_APPS: rest_framework, corsheaders, calculadora
│   ├── urls.py             # incluye calculadora.urls + test.html en /
│   ├── wsgi.py / asgi.py
└── calculadora/
    ├── services.py         # lógica portada del HTML (parsear, sistema, calcular)
    ├── serializers.py      # validación de input
    ├── views.py           # endpoints APIView
    └── urls.py
```

---

## 9. Tabla de códigos de materiales

| Código    | Descripción |
|-----------|-------------|
| `259`     | MONTANTES 69×35 mm x 2,6 m |
| `266`     | Soleras 70 x 35 mm x 2,6 m |
| `604`     | MONTANTES 99×35 mm x 2,6 m (opción perf99) |
| `1115`    | Soleras 100 x 35 mm x 2,6 m (opción perf99) |
| `125240`  | PLACA KNAUF STD 12.5 MM X 2.40 X 1.20 MTS |
| `125260`  | PLACA KNAUF STD 12.5 MM X 2.60 X 1.20 MTS |
| `125300`  | PLACA KNAUF STD 12.5 MM X 3.00 X 1.20 MTS |
| `125240RH`| PLACA KNAUF RH 12.5 MM X 2.40 X 1.20 MTS |
| `125260RH`| PLACA KNAUF RH 12.5 MM X 2.60 X 1.20 MTS |
| `125300RH`| PLACA KNAUF RH 12.5 MM X 3.00 X 1.20 MTS |
| `t8` / `t10` | Tornillo fijación (según tarugo 6/8 mm) |
| `t1`      | TORNILLO T1 AGUJA 8x9/16 |
| `t2`      | TORNILLO T2 PUNTA AGUJA |
| `T3`      | TORNILLO T3 PUNTA AGUJA (sistemas doble placa) |
| `1157`/`357`/`1158`/`1162`/`1163`/`1166` | Tarugos |
| `127`/`129`/`123` | Cinta de papel 23/75/150 m |
| `118`/`119`/`122` | Cinta fibra de vidrio 20/45/90 m |
| `ma1`/`ma7`/`ma15`/`ma32` | Masilla anclaflex 1.8/7/15/32 kg |
| `876911`  | LANA KNAUF Earthwool 39 70MM (aislación) |
| `75`      | BANDA ACUSTICA 70 mm (aislación) |
| `1050`/`1049` | Sellador acústico Fugendicht pomo/balde (aislación) |
| `1199`/`1201`/`1200` | LATEX PREMIUM 20/10/4 LTS (pintura) |
| `1204`/`1203`/`1202` | LATEX ECONOVE 20/10/4 LTS (pintura) |
| `288`/`287`/`289` | SELLADOR FIJADOR ANCLAFLEX 20/10/4 LT (pintura) |

---

## 10. Notas

- **Pintura** se calcula a nivel del área total de todos los tabiques (ambas
  caras) y se devuelve en el campo `pintura` (no se duplica por tabique).
- **Tornillería** siempre se redondea al múltiplo de 50 superior.
- **Sin optimización de cortes** (igual que el HTML original).
- `modo=grouped` agrupa materiales por `sistema + separación` y suma cantidades.
- La lógica de cálculo está en `calculadora/services.py` y replica exactamente
  las fórmulas del `sistema4.html` (`parsearMedidas`, `determinarSistema`,
  `calcularTabique`, `optimizarEnvases`, `aplicarPintura`).
