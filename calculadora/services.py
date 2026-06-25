import math
import re

# ─────────────────────────────────────────────────────────────────────────────
# Configuración (portada fielmente del CONFIG del HTML sistema4.html)
# ─────────────────────────────────────────────────────────────────────────────
CONFIG = {
    'LONG_MONTANTE': 2.6,
    'AREA_PLACA_240': 2.88,
    'AREA_PLACA_260': 3.12,
    'AREA_PLACA_300': 3.6,
    'FACTOR_CINTA': 1.05 * 2,
    'FACTOR_MASILLA': 0.8 * 2,
    'MULTIPLO_TORNILLOS': 50,
}


def ceil(x):
    return math.ceil(x)


def round50(x):
    return ceil(x / CONFIG['MULTIPLO_TORNILLOS']) * CONFIG['MULTIPLO_TORNILLOS']


def optimizar_envases(litros, envases):
    """Optimización genérica de envases (portada del HTML).
    envases: lista de dicts {cod, desc, cap} ordenados de mayor a menor capacidad.
    Devuelve lista de {cod, desc, cant}.
    """
    restante = litros
    seleccion = []
    for e in envases:
        necesarios = math.floor(restante / e['cap'])
        if necesarios > 0:
            seleccion.append({'cod': e['cod'], 'desc': e['desc'], 'cant': necesarios})
            restante -= necesarios * e['cap']
    if restante > 0:
        # buscar el envase más chico que cubra el resto
        menor = None
        for e in reversed(envases):
            if e['cap'] >= restante:
                menor = e
                break
        if menor:
            existente = next((s for s in seleccion if s['cod'] == menor['cod']), None)
            if existente:
                existente['cant'] += 1
            else:
                seleccion.append({'cod': menor['cod'], 'desc': menor['desc'], 'cant': 1})
    return seleccion


# ─────────────────────────────────────────────────────────────────────────────
# Catálogos de opciones (sacados del HTML)
# ─────────────────────────────────────────────────────────────────────────────
SISTEMAS = [
    {'nombre': 'Tabique Común', 'alto_max': 3.00, 'separacion': 0.4,
     'double_placa': False, 'multiplier': 1, 'es_referencia': True},
    {'nombre': 'W111', 'alto_max': 3.33, 'separacion': None,
     'double_placa': False, 'multiplier': 1, 'es_referencia': False},
    {'nombre': 'W112', 'alto_max': 3.99, 'separacion': None,
     'double_placa': True, 'multiplier': 1, 'es_referencia': False},
    {'nombre': 'W115', 'alto_max': 6.08, 'separacion': None,
     'double_placa': True, 'multiplier': 2, 'es_referencia': False},
    {'nombre': 'W116', 'alto_max': 9.90, 'separacion': None,
     'double_placa': True, 'multiplier': 2, 'es_referencia': False},
]

OPCIONES_CATALOGO = {
    'cinta': ['papel', 'fibra'],
    'tarugo': ['1157', '357', '1158', '1162', '1163', '1166'],
    'placa': ['std240', 'std260', 'std300', 'rh240', 'rh260', 'rh300'],
    'pintura_linea': ['premium', 'econove'],
}

DEFAULT_OPCIONES = {
    'cinta': 'papel',
    'tarugo': '1157',
    'placa': 'std240',
    'perf99': False,
    'aislacion': False,
    'pintura': None,
}


# ─────────────────────────────────────────────────────────────────────────────
# Presentación de datos — config técnica de cada sistema (portada del HTML)
# ─────────────────────────────────────────────────────────────────────────────
PRESENTACION_DATOS = {
    'Tabique Común': {
        'es_referencia': True,
        'perfilerias': {
            0.4: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/40 cm',
                'capas': [['placa', 12.5], ['estructura', 70], ['placa', 12.5]],
                'espesor_txt': '12,5 + 70 + 12,5 = 95 mm',
                'espesor_total': 95,
            },
            0.6: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/60 cm',
                'capas': [['placa', 12.5], ['estructura', 70], ['placa', 12.5]],
                'espesor_txt': '12,5 + 70 + 12,5 = 95 mm',
                'espesor_total': 95,
            },
        },
        'placas': '1 m² DE placa de yeso STD 12,5 mm por cada cara',
    },
    'W111': {
        'perfilerias': {
            0.4: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/40 cm',
                'capas': [['placa', 12.5], ['estructura', 70], ['placa', 12.5]],
                'espesor_txt': '12,5 + 70 + 12,5 = 95 mm',
                'espesor_total': 95,
            },
            0.6: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/60 cm',
                'capas': [['placa', 12.5], ['estructura', 70], ['placa', 12.5]],
                'espesor_txt': '12,5 + 70 + 12,5 = 95 mm',
                'espesor_total': 95,
            },
        },
        'placas': '1 m² DE placa de yeso STD 12,5 mm por cada cara',
    },
    'W112': {
        'perfilerias': {
            0.4: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/40 cm',
                'capas': [['placa', 12.5], ['placa', 12.5], ['estructura', 70],
                          ['placa', 12.5], ['placa', 12.5]],
                'espesor_txt': '12,5 + 12,5 + 70 + 12,5 + 12,5 = 120 mm',
                'espesor_total': 120,
            },
            0.6: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/60 cm',
                'capas': [['placa', 12.5], ['placa', 12.5], ['estructura', 70],
                          ['placa', 12.5], ['placa', 12.5]],
                'espesor_txt': '12,5 + 12,5 + 70 + 12,5 + 12,5 = 120 mm',
                'espesor_total': 120,
            },
        },
        'placas': '2 m² DE placa de yeso STD 12,5 mm por cada cara',
    },
    'W115': {
        'perfilerias': {
            0.4: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/40 cm',
                'capas': [['placa', 12.5], ['placa', 12.5], ['estructura', 70],
                          ['estructura', 70], ['placa', 12.5], ['placa', 12.5]],
                'espesor_txt': '12,5 + 12,5 + 70 + 70 + 12,5 + 12,5 = 190 mm',
                'espesor_total': 190,
            },
            0.6: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/60 cm',
                'capas': [['placa', 12.5], ['placa', 12.5], ['estructura', 70],
                          ['estructura', 70], ['placa', 12.5], ['placa', 12.5]],
                'espesor_txt': '12,5 + 12,5 + 70 + 70 + 12,5 + 12,5 = 190 mm',
                'espesor_total': 190,
            },
        },
        'placas': '2 m² DE placa de yeso STD 12,5 mm por cada cara',
    },
    'W116': {
        'perfilerias': {
            0.4: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/40 cm',
                'capas': [['placa', 12.5], ['placa', 12.5], ['estructura', 70],
                          ['estructura', 160], ['estructura', 70],
                          ['placa', 12.5], ['placa', 12.5]],
                'espesor_txt': '12,5 + 12,5 + 70 + 160 + 70 + 12,5 + 12,5 = 350 mm',
                'espesor_total': 350,
            },
            0.6: {
                'texto': 'Montante 70 mm + Solera 70 mm separados c/60 cm',
                'capas': [['placa', 12.5], ['placa', 12.5], ['estructura', 70],
                          ['estructura', 160], ['estructura', 70],
                          ['placa', 12.5], ['placa', 12.5]],
                'espesor_txt': '12,5 + 12,5 + 70 + 160 + 70 + 12,5 + 12,5 = 350 mm',
                'espesor_total': 350,
            },
        },
        'placas': '2 m² DE placa de yeso STD 12,5 mm por cada cara',
    },
}


def presentacion_datos(sistema, separacion):
    """Devuelve la config técnica de presentación para un sistema y separación."""
    config = PRESENTACION_DATOS.get(sistema)
    if not config:
        return None
    sep_key = round(separacion * 10) / 10
    perfileria = config['perfilerias'].get(sep_key)
    if not perfileria:
        return None
    return {
        'sistema': sistema,
        'separacion': separacion,
        'separacion_cm': round(separacion * 100),
        'perfileria': perfileria['texto'],
        'capas': perfileria['capas'],
        'espesor_txt': perfileria['espesor_txt'],
        'espesor_total': perfileria['espesor_total'],
        'placas': config['placas'],
        'es_referencia': config.get('es_referencia', False),
    }


def catalogo_opciones():
    """Devuelve el catálogo completo de opciones válidas para la API."""
    return {
        'cinta': [
            {'value': 'papel', 'label': 'Papel (estándar)'},
            {'value': 'fibra', 'label': 'Fibra de vidrio'},
        ],
        'tarugo': [
            {'value': '1157', 'label': '1157 - 6 mm sin tope'},
            {'value': '357', 'label': '357 - 6 mm con tope'},
            {'value': '1158', 'label': '1158 - 8 mm con tope'},
            {'value': '1162', 'label': '1162 - 8 mm sin tope'},
            {'value': '1163', 'label': '1163 - ladrillo hueco 6 mm'},
            {'value': '1166', 'label': '1166 - ladrillo hueco 8 mm'},
        ],
        'placa': [
            {'value': 'std240', 'label': 'STD 2.40 m'},
            {'value': 'std260', 'label': 'STD 2.60 m'},
            {'value': 'std300', 'label': 'STD 3.00 m'},
            {'value': 'rh240', 'label': 'RH 2.40 m'},
            {'value': 'rh260', 'label': 'RH 2.60 m'},
            {'value': 'rh300', 'label': 'RH 3.00 m'},
        ],
        'pintura_linea': [
            {'value': 'premium', 'label': 'Premium'},
            {'value': 'econove', 'label': 'Econove'},
        ],
        'perf99': [False, True],
        'aislacion': [False, True],
        'modo': ['separate', 'grouped'],
    }


def catalogo_sistemas():
    """Lista de sistemas válidos y rangos de altura."""
    return [
        {'nombre': 'Tabique Común', 'alto_min': 0, 'alto_max': 3.00,
         'separacion': 0.4, 'double_placa': False, 'es_referencia': True,
         'descripcion': 'Cálculo de referencia (1 capa x 2 lados)'},
        {'nombre': 'W111', 'alto_min': 3.00, 'alto_max': 3.33,
         'separacion': '0.6 si alto<=3.01 sino 0.4', 'double_placa': False,
         'es_referencia': False, 'descripcion': '1 capa x 2 lados'},
        {'nombre': 'W112', 'alto_min': 3.33, 'alto_max': 3.99,
         'separacion': '0.6 si alto<=3.61 sino 0.4', 'double_placa': True,
         'es_referencia': False, 'descripcion': '2 capas x 2 lados'},
        {'nombre': 'W115', 'alto_min': 3.99, 'alto_max': 6.08,
         'separacion': '0.6 si alto<=5.49 sino 0.4', 'double_placa': True,
         'es_referencia': False, 'descripcion': '2 capas x 2 lados, montantes/soleras x2'},
        {'nombre': 'W116', 'alto_min': 6.08, 'alto_max': 9.90,
         'separacion': '0.6 si alto<=8.95 sino 0.4', 'double_placa': True,
         'es_referencia': False, 'descripcion': '2 capas x 2 lados, montantes/soleras x2'},
    ]


# ─────────────────────────────────────────────────────────────────────────────
# Parser de medidas (portada de parsearMedidas)
# ─────────────────────────────────────────────────────────────────────────────
_RE_MULTI = re.compile(r'^([\d.,]+)[x*/]([\d.,]+)$', re.IGNORECASE)


def parsear_medidas(input_str):
    """Portada de parsearMedidas del HTML. Devuelve lista de dicts o None."""
    if input_str is None:
        return None
    s = input_str.strip().replace(' ', '').replace('\t', '')
    if not s:
        return None

    # múltiples tabiques separados por + o -
    if re.search(r'[+\-]', s) and not s.startswith('-'):
        partes = [p for p in re.split(r'[+\-]', s) if p]
        resultados = []
        for p in partes:
            r = parsear_medidas(p)
            if r:
                resultados.extend(r)
        return resultados if resultados else None

    m = _RE_MULTI.match(s)
    if not m:
        return None
    a = float(m.group(1).replace(',', '.'))
    b = float(m.group(2).replace(',', '.'))
    if math.isnan(a) or math.isnan(b) or a <= 0 or b <= 0 or a > 50 or b > 50:
        return None
    largo = max(a, b)
    alto = min(a, b)
    return [{
        'largo': round(largo, 2),
        'alto': round(alto, 2),
        'original': f'{largo:.2f} × {alto:.2f} m',
    }]


# ─────────────────────────────────────────────────────────────────────────────
# Determinación de sistema (portada de determinarSistema)
# ─────────────────────────────────────────────────────────────────────────────
def determinar_sistema(alto):
    if alto <= 3.00:
        return {'nombre': 'Tabique Común', 'separacion': 0.4, 'valido': True,
                'double_placa': False, 'multiplier': 1, 'es_referencia': True}
    if alto <= 3.33:
        return {'nombre': 'W111', 'separacion': 0.6 if alto <= 3.01 else 0.4,
                'valido': True, 'double_placa': False, 'multiplier': 1,
                'es_referencia': False}
    if alto <= 3.99:
        return {'nombre': 'W112', 'separacion': 0.6 if alto <= 3.61 else 0.4,
                'valido': True, 'double_placa': True, 'multiplier': 1,
                'es_referencia': False}
    if alto <= 6.08:
        return {'nombre': 'W115', 'separacion': 0.6 if alto <= 5.49 else 0.4,
                'valido': True, 'double_placa': True, 'multiplier': 2,
                'es_referencia': False}
    if alto <= 9.90:
        return {'nombre': 'W116', 'separacion': 0.6 if alto <= 8.95 else 0.4,
                'valido': True, 'double_placa': True, 'multiplier': 2,
                'es_referencia': False}
    return {'nombre': 'ERROR', 'separacion': 0.4, 'valido': False,
            'error': 'Altura excede límites (máx 9.90 m).'}


# ─────────────────────────────────────────────────────────────────────────────
# Cálculo de un tabique (portada de calcularTabique)
# ─────────────────────────────────────────────────────────────────────────────
def calcular_tabique(medida, opciones=None):
    if opciones is None:
        opciones = {}
    largo = medida['largo']
    alto = medida['alto']
    sist = determinar_sistema(alto)
    if not sist['valido']:
        return None

    usar_perf99 = opciones.get('perf99', False) and sist['es_referencia']

    # Montantes y soleras
    factor_montantes = largo / sist['separacion']
    if float(factor_montantes).is_integer():
        factor_montantes = factor_montantes + 1
    else:
        factor_montantes = ceil(factor_montantes) + 1
    montantes = ceil((alto * factor_montantes) / CONFIG['LONG_MONTANTE'])
    if sist['nombre'] == 'W115':
        montantes *= 2

    soleras = ceil((largo * 2) / CONFIG['LONG_MONTANTE'])
    if sist['nombre'] == 'W115':
        soleras *= 2

    # Códigos según perfilería
    if usar_perf99:
        cod_montante, desc_montante = '604', 'MONTANTES 99×35 mm x 2,6 m'
        cod_solera, desc_solera = '1115', 'Soleras 100 x 35 mm x 2,6 m'
    else:
        cod_montante, desc_montante = '259', 'MONTANTES 69×35 mm x 2,6 m'
        cod_solera, desc_solera = '266', 'Soleras 70 x 35 mm x 2,6 m'

    # Placas según opción
    placa_sel = opciones.get('placa', 'std240')
    placas_map = {
        'std240': (2.88, '125240', 'PLACA KNAUF STD 12.5 MM X 2.40 X 1.20 MTS'),
        'std260': (3.12, '125260', 'PLACA KNAUF STD 12.5 MM X 2.60 X 1.20 MTS'),
        'std300': (3.60, '125300', 'PLACA KNAUF STD 12.5 MM X 3.00 X 1.20 MTS'),
        'rh240':  (2.88, '125240RH', 'PLACA KNAUF RH 12.5 MM X 2.40 X 1.20 MTS'),
        'rh260':  (3.12, '125260RH', 'PLACA KNAUF RH 12.5 MM X 2.60 X 1.20 MTS'),
        'rh300':  (3.60, '125300RH', 'PLACA KNAUF RH 12.5 MM X 3.00 X 1.20 MTS'),
    }
    area_placa, cod_placa, desc_placa = placas_map.get(
        placa_sel, placas_map['std240'])

    # Placas
    num_placas_factor = 4 if sist['double_placa'] else 2
    placas = ceil((largo * alto * num_placas_factor) / area_placa)
    if sist['multiplier'] == 2:
        placas = ceil(((largo * alto * 4) / area_placa) * 2)

    # Tornillos fijación
    tarugo_sel = opciones.get('tarugo', '1157')
    usa_tarugo_8mm = tarugo_sel in ['1158', '1162', '1166']
    cod_tornillo_fij = 't10' if usa_tarugo_8mm else 't8'
    desc_tornillo_fij = ('TORNILLO FIX 10x1.3/4' if usa_tarugo_8mm
                         else 'TORNILLO FIX 8x1x3/4')
    t_fij = round50(6 * soleras)

    # Tarugos
    desc_tarugo = {
        '1157': 'TARUGO 6 mm SIN TOPE',
        '357': 'TARUGO 6 mm CON TOPE',
        '1158': 'TARUGO 8 mm CON TOPE',
        '1162': 'TARUGO 8 mm SIN TOPE',
        '1163': 'TARUGO LADRILLO HUECO 6 mm',
        '1166': 'TARUGO LADRILLO HUECO 8 mm',
    }.get(tarugo_sel, 'TARUGO 6 mm SIN TOPE')
    tarugos = round50(6 * soleras)

    t1 = round50(6 * montantes)

    # m² de placa
    m2_placa = largo * alto * (4 if sist['double_placa'] else 2)
    if sist['nombre'] in ('W115', 'W116'):
        m2_placa = largo * alto * 4
    t2 = round50(m2_placa * (9 if sist['double_placa'] else 18))
    t3 = round50(m2_placa * 9) if sist['double_placa'] else 0

    # Cinta
    consumo_cinta = largo * alto * 1.05 * 2
    usa_fibra = opciones.get('cinta', 'papel') == 'fibra'
    if usa_fibra:
        if ceil(consumo_cinta / 20) <= 1:
            cinta = {'cod': '118', 'desc': 'Cinta fibra de vidrio 20 m', 'cant': 1}
        elif ceil(consumo_cinta / 45) <= 1:
            cinta = {'cod': '119', 'desc': 'Cinta fibra de vidrio 45 m', 'cant': 1}
        else:
            cinta = {'cod': '122', 'desc': 'Cinta fibra de vidrio 90 m',
                     'cant': ceil(consumo_cinta / 90)}
    else:
        if ceil(consumo_cinta / 23) <= 1:
            cinta = {'cod': '127', 'desc': 'Cinta de papel 23 m', 'cant': 1}
        elif ceil(consumo_cinta / 75) <= 1:
            cinta = {'cod': '129', 'desc': 'Cinta de papel 75 m', 'cant': 1}
        else:
            cinta = {'cod': '123', 'desc': 'Cinta de papel 150 m',
                     'cant': ceil(consumo_cinta / 150)}

    # Masilla
    consumo_masilla = largo * alto * 2 * 0.8
    if ceil(consumo_masilla / 1.8) <= 1:
        masilla = {'cod': 'ma1', 'desc': 'Masilla anclaflex x 1,8 kg', 'cant': 1}
    elif ceil(consumo_masilla / 7) <= 1:
        masilla = {'cod': 'ma7', 'desc': 'masilla anclaflex x 7 kg', 'cant': 1}
    elif ceil(consumo_masilla / 15) <= 1:
        masilla = {'cod': 'ma15', 'desc': 'masilla anclaflex x 15 kg', 'cant': 1}
    else:
        masilla = {'cod': 'ma32', 'desc': 'masilla anclaflex x 32 kg',
                   'cant': ceil(consumo_masilla / 32)}

    listado = [
        {'cod': cod_montante, 'desc': desc_montante, 'cant': montantes, 'u': 'barras'},
        {'cod': cod_solera, 'desc': desc_solera, 'cant': soleras, 'u': 'barras'},
        {'cod': cod_placa, 'desc': desc_placa, 'cant': placas, 'u': 'unidades'},
        {'cod': cod_tornillo_fij, 'desc': desc_tornillo_fij, 'cant': t_fij, 'u': 'unidades'},
        {'cod': tarugo_sel, 'desc': desc_tarugo, 'cant': tarugos, 'u': 'unidades'},
        {'cod': 't1', 'desc': 'TORNILLO T1 AGUJA 8x9/16', 'cant': t1, 'u': 'unidades'},
        {'cod': 't2', 'desc': 'TORNILLO T2 PUNTA AGUJA', 'cant': t2, 'u': 'unidades'},
    ]
    if t3 > 0:
        listado.append({'cod': 'T3', 'desc': 'TORNILLO T3 PUNTA AGUJA',
                        'cant': t3, 'u': 'unidades'})
    listado.append({'cod': cinta['cod'], 'desc': cinta['desc'],
                    'cant': cinta['cant'], 'u': 'unidades'})
    listado.append({'cod': masilla['cod'], 'desc': masilla['desc'],
                    'cant': masilla['cant'], 'u': 'unidades'})

    # Aislación opcional
    if opciones.get('aislacion'):
        area = largo * alto
        rollos_lana = ceil(area / 14.4)
        listado.append({'cod': '876911',
                        'desc': 'LANA KNAUF Earthwool 39 70MM (14.4m2 Rollo)',
                        'cant': rollos_lana, 'u': 'rollos'})
        banda_cant = ceil((soleras * CONFIG['LONG_MONTANTE']) / 30)
        listado.append({'cod': '75', 'desc': 'BANDA ACUSTICA 70 mm KNAUF X 30 mts',
                        'cant': banda_cant, 'u': 'rollos'})
        juntas = 4 * (largo + alto)
        rend_pomo, rend_balde = 3.4, 36
        if juntas <= rend_pomo:
            listado.append({'cod': '1050',
                            'desc': 'SELLADOR ACUSTICO FUGENDICHT POMO 300ml',
                            'cant': 1, 'u': 'unidades'})
        elif juntas <= rend_balde:
            listado.append({'cod': '1049',
                            'desc': 'SELLADOR ACUSTICO FUGENDICHT BALDE 5 KG',
                            'cant': 1, 'u': 'unidades'})
        else:
            listado.append({'cod': '1049',
                            'desc': 'SELLADOR ACUSTICO FUGENDICHT BALDE 5 KG',
                            'cant': ceil(juntas / rend_balde), 'u': 'unidades'})

    return {
        'sistema': sist['nombre'],
        'separacion': sist['separacion'],
        'es_referencia': sist['es_referencia'],
        'listado': listado,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Pintura (portada de aplicarPintura, aplicada al área total)
# ─────────────────────────────────────────────────────────────────────────────
def calcular_pintura(tabiques, linea):
    """Calcula envases de pintura y sellador para el área total de todos los tabiques.
    area_total_pintura = sum(largo * alto * 2)  (ambas caras)
    """
    area_total_pintura = sum(t['largo'] * t['alto'] * 2 for t in tabiques)
    litros_necesarios = area_total_pintura / 4

    envases = (
        [{'cod': '1199', 'desc': 'LATEX PREMIUM BLANCO 20 LTS', 'cap': 20},
         {'cod': '1201', 'desc': 'LATEX PREMIUM BLANCO 10 LTS', 'cap': 10},
         {'cod': '1200', 'desc': 'LATEX PREMIUM BLANCO 4 LTS', 'cap': 4}]
        if linea == 'premium' else
        [{'cod': '1204', 'desc': 'LATEX ECONOVE BLANCO 20 LTS', 'cap': 20},
         {'cod': '1203', 'desc': 'LATEX ECONOVE BLANCO 10 LTS', 'cap': 10},
         {'cod': '1202', 'desc': 'LATEX ECONOVE BLANCO 4 LTS', 'cap': 4}]
    )
    seleccion = optimizar_envases(litros_necesarios, envases)

    litros_sellador = area_total_pintura / 60
    envases_sellador = [
        {'cod': '288', 'desc': 'SELLADOR FIJADOR ANCLAFLEX 20 LT', 'cap': 20},
        {'cod': '287', 'desc': 'SELLADOR FIJADOR ANCLAFLEX 10 LT', 'cap': 10},
        {'cod': '289', 'desc': 'SELLADOR FIJADOR ANCLAFLEX 4 LT', 'cap': 4},
    ]
    seleccion_sellador = (optimizar_envases(litros_sellador, envases_sellador)
                          if litros_sellador > 0 else [])

    return {
        'linea': linea,
        'area_pintura_m2': round(area_total_pintura, 2),
        'litros_pintura': round(litros_necesarios, 2),
        'litros_sellador': round(litros_sellador, 2),
        'envases': seleccion,
        'sellador': seleccion_sellador,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Cálculo completo (orquesta todo)
# ─────────────────────────────────────────────────────────────────────────────
def calcular(medidas_input, modo='separate', opciones=None):
    """Punto de entrada principal. Devuelve dict con resultados."""
    if opciones is None:
        opciones = {}
    # completar con defaults
    opc = dict(DEFAULT_OPCIONES)
    opc.update(opciones)
    if opc.get('pintura') and isinstance(opc['pintura'], dict):
        # pintura viene como {"linea": "premium"} desde la API
        pass

    tabiques = parsear_medidas(medidas_input)
    if not tabiques:
        raise ValueError(
            'No se reconocen medidas válidas. Ejemplo: 8x3 o 8x3+5x2.6')

    area_total = sum(t['largo'] * t['alto'] for t in tabiques)

    # Cálculo individual por tabique
    tabiques_result = []
    for t in tabiques:
        res = calcular_tabique(t, opc)
        if res is None:
            tabiques_result.append({
                'medida': t['original'],
                'largo': t['largo'],
                'alto': t['alto'],
                'error': 'Altura excede límites (máx 9.90 m).',
            })
            continue
        tabiques_result.append({
            'medida': t['original'],
            'largo': t['largo'],
            'alto': t['alto'],
            'sistema': res['sistema'],
            'separacion': res['separacion'],
            'es_referencia': res['es_referencia'],
            'listado': res['listado'],
        })

    # Agrupado por sistema+separacion
    agrupado = None
    if modo == 'grouped':
        grupos = {}
        orden = []
        for t in tabiques:
            res = calcular_tabique(t, opc)
            if res is None:
                continue
            key = f"{res['sistema']}_{res['separacion']}"
            if key not in grupos:
                grupos[key] = {'sistema': res['sistema'],
                               'separacion': res['separacion'],
                               'items': {}, 'orden': []}
                orden.append(key)
            g = grupos[key]
            for item in res['listado']:
                if item['cod'] not in g['items']:
                    g['items'][item['cod']] = dict(item)
                    g['orden'].append(item['cod'])
                else:
                    g['items'][item['cod']]['cant'] += item['cant']
        agrupado = []
        for key in orden:
            g = grupos[key]
            agrupado.append({
                'sistema': g['sistema'],
                'separacion': g['separacion'],
                'listado': [g['items'][c] for c in g['orden']],
            })

    # Pintura (a nivel total)
    pintura = None
    if opc.get('pintura') and isinstance(opc['pintura'], dict) and opc['pintura'].get('linea'):
        pintura = calcular_pintura(tabiques, opc['pintura']['linea'])

    # Presentación de datos (dedupe por sistema+separación)
    seen = set()
    presentacion = []
    for t in tabiques_result:
        if 'sistema' not in t:
            continue
        key = f"{t['sistema']}|{t['separacion']}"
        if key in seen:
            continue
        seen.add(key)
        pd = presentacion_datos(t['sistema'], t['separacion'])
        if pd:
            presentacion.append(pd)

    return {
        'medidas_input': medidas_input,
        'modo': modo,
        'cantidad_tabiques': len(tabiques),
        'area_total_m2': round(area_total, 2),
        'opciones_usadas': {k: v for k, v in opc.items()},
        'tabiques': tabiques_result,
        'agrupado': agrupado,
        'pintura': pintura,
        'presentacion': presentacion,
    }
