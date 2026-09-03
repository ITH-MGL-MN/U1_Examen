# =====================================================================
# CALIFICADOR + BANCO DE PREGUNTAS  (fuente — NO se publica)
# Este archivo contiene las RESPUESTAS. Se ofusca con profe/ofuscar.py
# y solo se sube el resultado grader_ofuscado.txt al repositorio.
# =====================================================================
import hashlib
import math
import builtins  # builtins reales (matlab_like sombrea abs/max/sum por numpy)

import numpy as np
from IPython.display import display, Markdown, Math

# =====================================================================
# CONFIGURACIÓN DE LA TAREA  <-- EDITAR
# =====================================================================
TAREA = 'U1_Examen'
APPS_SCRIPT_URL = 'https://script.google.com/macros/s/AKfycbzD5k2BVwJ6pHjBgbc3-f1pbV9zrX0AloZfPiCyHSrsRZ7Kfno6ZQOnqzEbTikVlO6lRQ/exec'  # tu URL /exec
WEBHOOK_TOKEN = '43f6f220-fc6e-4972-a69e-a11b54a629ec'  # token de tareas (Script Properties)
EXAMEN_TOKEN = 'a8549559-ad8f-487d-ab34-96c95d15a437'  # token del examen; déjalo igual o cámbialo y pon el mismo en Script Properties como EXAMEN_TOKEN
TOLERANCIA = 1e-6
MIN_APROBACION = 0.9        # calificación mínima (0..1) para poder enviar

# ---- Modo DEBUG (solo PC local con el NC del profesor) --------------------
# Con el NC de abajo en modo local (no Colab) se ignora la ventana de horario
# para poder probar a cualquier hora. DEBUG_FUERA_DE_HORA=True simula que NO
# es la hora del examen (para probar el bloqueo). Se puede cambiar en el
# cuaderno (ej. en una celda: DEBUG_FUERA_DE_HORA = True) antes de una pregunta.
DEBUG_NC = '16330887'          # NC del profesor que habilita el modo debug
DEBUG_FUERA_DE_HORA = False    # debug: True simula que NO es la hora del examen

# =====================================================================
# SEMILLA DETERMINISTA (estable entre sesiones y máquinas)
# =====================================================================
def semilla(*partes):
    texto = '|'.join(str(p) for p in partes)
    return int(hashlib.sha256(texto.encode('utf-8')).hexdigest(), 16) % (2 ** 32)


def extraer_nc(identificador):
    """Extrae el NC (número de control) del correo, en varios formatos:

    m{16330887}@hermosillo.tecnm.mx  ->  16330887
    16330887@hermosillo.tecnm.mx     ->  16330887
    m16330887@hermosillo.tecnm.mx    ->  16330887

    Si no encuentra ningún número, devuelve el valor tal cual.
    """
    import re
    s = (identificador or '').strip()

    # 1) Lo que está entre llaves (si las hay)
    m = re.search(r'\{([^}]+)\}', s)
    if m:
        return m.group(1).strip()

    # 2) El número (secuencia de dígitos) en la parte local del correo (antes de @)
    local = s.split('@')[0]
    d = re.search(r'\d{4,}', local)
    if d:
        return d.group(0)

    # 3) Sin números: devolver tal cual
    return s


def _es_modo_debug(nc):
    """Modo debug activo SOLO en PC local (no Colab) y con el NC del profesor.

    En este modo no se aplica la ventana de horario del examen, así puedes
    probar a cualquier hora. Se puede simular 'fuera de horario' poniendo
    DEBUG_FUERA_DE_HORA = True.
    """
    es_local = not globals().get('ES_COLAB', True)
    return bool(es_local) and str(nc) == str(DEBUG_NC)



# =====================================================================
# BANCO DE PREGUNTAS
# Tipos soportados (campo 'tipo' de cada pregunta):
#   'simple'  -> r_i es un número; se compara con tolerancia.
#   'opcion'  -> r_i es el índice (entero) de la opción correcta.
#   'parejas' -> r_i es una lista de índices (permutación).
#   'funcion' -> el alumno define una función; se prueba con casos ocultos.
# Cada pregunta es una función que recibe un rng y devuelve
# (enunciado: dict, solución). Con RNG (semilla = NC) a cada alumno
# le tocan valores distintos.
# =====================================================================

# --- 1.1 Pregunta 1: opción múltiple sobre punto flotante -------------
def _p_float_01(rng):
    return ({'titulo': 'Números de punto flotante', 'tipo': 'opcion',
             'texto': '¿Qué imprime la expresión `0.1 + 0.2 == 0.3`?',
             'opciones': ['a) True', 'b) False', 'c) Error']}, 1)


def _p_float_02(rng):
    return ({'titulo': 'Números de punto flotante', 'tipo': 'opcion',
             'texto': '¿Qué imprime la expresión `0.3 - 0.1 == 0.2`?',
             'opciones': ['a) True', 'b) False', 'c) Error']}, 1)


def _p_float_03(rng):
    return ({'titulo': 'Números de punto flotante', 'tipo': 'opcion',
             'texto': '¿Qué imprime la expresión `0.1 * 3 == 0.3`?',
             'opciones': ['a) True', 'b) False', 'c) Error']}, 1)


BANCO_FLOAT = [_p_float_01, _p_float_02, _p_float_03]


# --- 1.1 Pregunta 2: escribir un algoritmo (función) ------------------
def _p_suma_cuadrados(rng):
    n = int(rng.integers(4, 9))
    casos = [(3, 14.0), (n, float(builtins.sum(i * i for i in range(1, n + 1))))]
    return ({'titulo': 'Escribe un algoritmo (función)', 'tipo': 'funcion',
             'texto': 'Define la función `suma_cuadrados(n)` que regrese '
                      r'$\sum_{i=1}^{n} i^2$ usando un bucle `for`.',
             'funcion': 'suma_cuadrados', 'casos': casos}, None)


BANCO_SUMA = [_p_suma_cuadrados]


# --- 1.1 Pregunta 3: relacionar conceptos (con aleatorización real) ----
def _p_parejas_conceptos(rng):
    col_a = ['Algoritmo', 'Aproximación', 'Variable', 'Bucle']
    col_b_original = [
        'Guarda un valor',                         # índice 0
        'Secuencia finita y ordenada de pasos',    # índice 1
        'Repite código varias veces',             # índice 2
        'Representación con dígitos finitos'      # índice 3
    ]
    
    respuestas_correctas_texto = [
        col_b_original[1],
        col_b_original[3],
        col_b_original[0],
        col_b_original[2]
    ]
    
    col_b_shuffled = col_b_original.copy()
    rng.shuffle(col_b_shuffled)
    solucion_indices = [col_b_shuffled.index(texto) for texto in respuestas_correctas_texto]

    return ({
        'titulo': 'Relaciona conceptos',
        'tipo': 'parejas',
        'texto': 'Relaciona cada concepto de la izquierda con su definición de la derecha.',
        'col_a': col_a,
        'col_b': col_b_shuffled
    }, solucion_indices)


BANCO_PAREJAS = [_p_parejas_conceptos]


# --- 1.2 Pregunta 4: error absoluto (numérico) ------------------------
def _p_eabs(rng):
    xv = float(rng.integers(10, 100)) / 10.0          # 1.0 .. 9.9
    dx = float(rng.integers(1, 50)) / 100.0           # 0.01 .. 0.49
    xa = xv + dx
    return ({'titulo': 'Error absoluto', 'tipo': 'simple',
             'texto': rf'Con $x_v={xv:g}$ y $x_a={xa:g}$, calcula el error absoluto $E_a=|x_v-x_a|$.',
             }, dx)


BANCO_EABS = [_p_eabs]


# --- 1.2 Pregunta 5: reusar una función (error relativo) ---------------
def _p_erel(rng):
    a = float(rng.integers(10, 99)) / 10.0
    b = float(rng.integers(10, 99)) / 10.0
    if builtins.abs(a - b) < 1e-9:
        b = a + 0.5
    casos = [((a, b), builtins.abs(a - b) / builtins.abs(a))]

    c = float(rng.integers(10, 99)) / 10.0
    d = float(rng.integers(10, 99)) / 10.0
    if builtins.abs(c - d) < 1e-9:
        d = c + 0.5
    casos.append(((c, d), builtins.abs(c - d) / builtins.abs(c)))

    return ({'titulo': 'Reusa una función: error relativo', 'tipo': 'funcion',
             'texto': 'Define la función `error_rel(x_v, x_a)` que regrese '
                      r'$E_r = E_a / |x_v|$. Puedes reusar dentro la fórmula del error absoluto.',
             'funcion': 'error_rel', 'casos': casos}, None)


BANCO_EREL = [_p_erel]


# --- 1.2 Pregunta 6: redondeo vs truncamiento (dinámica) -----------------
def _p_redondeo(rng):
    n = int(rng.integers(3, 6))                 # cantidad de decimales (3..5)
    pedir_redondeo = bool(rng.choice([True, False]))  # decide aleatoriamente qué pedir
    
    red_val = round(math.pi, n)
    trunc_val = int(math.pi * 10 ** n) / 10 ** n
    
    red_str = f'{red_val:.{n}f}'
    trunc_str = f'{trunc_val:.{n}f}'
    otro_str = f'{round(math.pi, n - 2):.{n}f}' 

    if pedir_redondeo:
        operacion = "redondeado"
        correcta_str = red_str
        distractor_str = f'{(trunc_val + 10**(-n)):.{n}f}' if red_str == trunc_str else trunc_str
    else:
        operacion = "truncado"
        correcta_str = trunc_str
        distractor_str = f'{(red_val + 10**(-n)):.{n}f}' if red_str == trunc_str else red_str

    opciones = [correcta_str, distractor_str, otro_str]
    rng.shuffle(opciones)
    idx_correcto = opciones.index(correcta_str)

    return ({
        'titulo': 'Redondeo vs truncamiento',
        'tipo': 'opcion',
        'texto': rf'¿Cuál es el valor de $\pi$ **{operacion}** a {n} decimales?',
        'opciones': opciones
    }, idx_correcto)


BANCO_REDONDEO = [_p_redondeo]


# --- 1.3 Pregunta 7: convergencia interactiva del gradiente ------------
def _p_gradiente(rng):
    etas_posibles = [0.1, 0.2, 0.4, 0.5]
    eta = float(rng.choice(etas_posibles))
    x0 = float(rng.choice([-2.0, -1.0, 0.0, 1.0]))
    
    x = x0
    iteraciones = 0
    while abs(x - 3.0) > 1e-4 and iteraciones < 100:
        x = x - eta * 2.0 * (x - 3.0)
        iteraciones += 1

    return ({
        'titulo': 'Convergencia interactiva del gradiente',
        'tipo': 'simple',
        'texto': (
            rf'Utiliza la gráfica interactiva de la sección 1.3 ajustando **Inicio $(x_0) = {x0:g}$** '
            rf'y el **Paso $(\eta) = {eta:g}$**.'
            r'<br><br>'
            rf'Presiona el botón **"Siguiente Iteración"** de la gráfica hasta llegar al mínimo ($x \approx 3.0$). '
            rf'¿Cuántas iteraciones te tomó alcanzar el mínimo?'
        )
    }, float(iteraciones))


BANCO_GRAD = [_p_gradiente]


# --- 1.3 Pregunta 8: convergencia / divergencia (opción) ---------------
def _p_divergencia(rng):
    eta_divergente = round(float(rng.uniform(1.05, 1.25)), 2)
    eta_convergente_1 = round(float(rng.uniform(0.10, 0.40)), 2)
    eta_convergente_2 = round(float(rng.uniform(0.50, 0.80)), 2)

    opciones = [
        f'η = {eta_convergente_1:g}',
        f'η = {eta_convergente_2:g}',
        f'η = {eta_divergente:g}'
    ]
    rng.shuffle(opciones)
    idx_correcto = opciones.index(f'η = {eta_divergente:g}')

    return ({
        'titulo': 'Comportamiento de divergencia',
        'tipo': 'opcion',
        'texto': (
            r'Utiliza el widget interactivo del descenso del gradiente. Prueba los siguientes '
            r'valores de paso ($\eta$) manteniendo $x_0 = -2.0$ y presiona varias veces **"Siguiente Iteración"**.'
            r'<br><br>'
            r'¿Con cuál de estos valores de $\eta$ el método **diverge** (el error crece sin control o se dispara la gráfica)?'
        ),
        'opciones': opciones
    }, idx_correcto)


BANCO_DIVERGENCIA = [_p_divergencia]


# --- Matriz: relacionar cada FILA con su COLUMNA (radio por fila) -------
def _p_matriz_errores(rng):
    filas = ['|x_v − x_a|', 'E_a / |x_v|', 'E_r × 100',
             'Redondear π a 3.1416', 'Cortar π en 3.1415']
    cat_fila = ['Error absoluto', 'Error relativo', 'Error porcentual',
                'Redondeo', 'Truncamiento']
    col_base = ['Error absoluto', 'Error relativo', 'Error porcentual',
                'Redondeo', 'Truncamiento']

    perm = list(range(len(col_base)))
    rng.shuffle(perm)
    columnas = [col_base[k] for k in perm]
    sol = [perm.index(col_base.index(cat)) for cat in cat_fila]

    return ({
        'titulo': 'Relaciona cada fórmula con su tipo de error',
        'tipo': 'matriz',
        'texto': ('Para cada **pregunta** (fórmula u operación), marca el **valor** de la '
                  'columna que corresponde a su tipo de error. Cada fila vale 1 punto.'),
        'filas': filas,
        'columnas': columnas,
    }, sol)


BANCO_MATRIZ = [_p_matriz_errores]


# --- Clasificar: cada ítem → su categoría -------------------------------
def _p_clasificar_error(rng):
    items = [
        'Redondear π a 2 decimales (3.14) en el código',
        'Truncar (cortar) π a 2 decimales (3.14) en el código',
        'Calcular e^x usando solo 3 términos de su serie de Taylor',
        'Calcular 0.1 + 0.2 y obtener 0.30000000000000004',
    ]
    # A unos alumnos la 4ª categoría les sale 'Punto flotante' y a otros
    # 'Ninguno de los anteriores'. El ítem de 0.1+0.2 corresponde a esa 4ª.
    cuarta = str(rng.choice(['Punto flotante', 'Ninguno de los anteriores']))
    categorias = [
        'Error de redondeo',
        'Error de truncamiento (dígitos)',
        'Error de truncamiento (algoritmo)',
        cuarta,
    ]
    sol = [0, 1, 2, 3]  # redondeo, trunc (dígitos), trunc (algoritmo), 4ª categoría
    return ({'titulo': 'Clasifica el origen del error', 'tipo': 'clasificar',
             'texto': 'Para cada situación, elige con el **desplegable** el tipo de error que la origina.'
                      ' Cada ítem vale 1 punto.',
             'items': items, 'categorias': categorias}, sol)


BANCO_CLASIFICAR = [_p_clasificar_error]


# --- Ordenar: asignar posición a cada paso -----------------------------
def _p_ordenar_promedio(rng):
    items = ['Dividir la suma entre el número de datos',
             'Acumular cada valor en la suma',
             'Contar cuántos valores hay',
             'Inicializar la suma en 0']
    pos = ['1º', '2º', '3º', '4º']
    sol = [3, 1, 2, 0]  # Dividir=4º, Acumular=2º, Contar=3º, Inicializar=1º
    return ({'titulo': 'Ordena el algoritmo del promedio', 'tipo': 'ordenar',
             'texto': 'Asigna a cada paso su posición (1º a 4º) en el algoritmo del promedio.'
                      ' Cada paso vale 1 punto.',
             'items': items, 'opciones': pos}, sol)


BANCO_ORDENAR = [_p_ordenar_promedio]


# --- Completa (fill-the-blanks) en un fragmento de código --------------
def _p_completa_error(rng):
    texto = ('Completa los **dos huecos** del código para calcular el error relativo:\n\n'
             '```python\n'
             'Ea = abs(x_v -  <H1> )\n'
             'Er = Ea /  <H2> \n'
             '```')
    sol = [['x_a', 'xa'], ['abs(x_v)', 'abs(xv)']]
    return ({'titulo': 'Completa el código del error relativo', 'tipo': 'completa',
             'texto': texto, 'huecos': ['H1', 'H2']}, sol)


BANCO_COMPLETA = [_p_completa_error]


# --- Slider: elegir un valor numérico ----------------------------------
def _p_slider_iteraciones(rng):
    return ({'titulo': 'Iteraciones para reducir el error', 'tipo': 'slider',
             'texto': ('Un método numérico reduce el error a la **mitad** en cada iteración. '
                       'Empieza con un error de 0.8. Usa el slider para indicar cuántas iteraciones '
                       'se necesitan para que el error quede **menor a 0.05**.'),
             'min': 1, 'max': 10, 'step': 1}, 5)


BANCO_SLIDER = [_p_slider_iteraciones]


# =====================================================================
# SLOTS DEL EXAMEN: cada entrada = {'banco': [variantes], 'peso': puntos}
# El peso va en la POSICIÓN (no en la variante), para que a todos los
# alumnos la misma pregunta valga lo mismo aunque les toquen variantes
# distintas por la semilla.
# =====================================================================
TIPOS = [
    {'banco': BANCO_FLOAT,      'peso': 1},   # 1.1 opción (punto flotante)
    {'banco': BANCO_SUMA,       'peso': 2},   # 1.1 función (algoritmo)
    {'banco': BANCO_PAREJAS,    'peso': 4},   # 1.1 parejas (4 conceptos, 1 pt por relación)
    {'banco': BANCO_EABS,       'peso': 1},   # 1.2 simple (error absoluto)
    {'banco': BANCO_EREL,       'peso': 2},   # 1.2 función (error relativo)
    {'banco': BANCO_REDONDEO,   'peso': 1},   # 1.2 opción (redondeo)
    {'banco': BANCO_GRAD,       'peso': 2},   # 1.3 simple (iteración gradiente)
    {'banco': BANCO_DIVERGENCIA, 'peso': 1},  # 1.3 opción (divergencia)
    {'banco': BANCO_MATRIZ,     'peso': 5},   # matriz: relacionar filas (1 pt por fila)
    {'banco': BANCO_CLASIFICAR, 'peso': 4},  # clasificar (1 pt por ítem)
    {'banco': BANCO_ORDENAR,    'peso': 4},  # ordenar (1 pt por paso)
    {'banco': BANCO_COMPLETA,   'peso': 2},  # completa (fill-the-blanks)
    {'banco': BANCO_SLIDER,     'peso': 1},  # slider (valor numérico)
]


def _render_pregunta(i, p, peso=None, total=None):
    display(Markdown(f"#### Pregunta {i}: {p['titulo']}"))
    if peso is not None and total:
        display(Markdown(rf'**Valor:** $\frac{{{peso:g}}}{{{total:g}}}$ puntos'))
    display(Markdown(p['texto']))
    t = p['tipo']
    if t == 'funcion':
        display(Markdown(f"Define la función `{p['funcion']}` en una celda de código y ejecútala."))


def _crear_widget_respuesta(i, p, marco):
    """Crea y muestra el widget de respuesta; lo guarda como resp_i en el notebook."""
    import ipywidgets as widgets
    t = p['tipo']
    if t == 'opcion':
        w = widgets.RadioButtons(
            options=[(op, idx) for idx, op in enumerate(p['opciones'])],
            value=None,
            disabled=False,
        )
        marco.f_globals['resp_' + str(i)] = w
        display(w)
    elif t == 'parejas':
        ds = []
        for j, a in enumerate(p['col_a']):
            d = widgets.Dropdown(
                options=[(b, idx) for idx, b in enumerate(p['col_b'])],
                value=None,
                description=f'{a}:',
                style={'description_width': 'initial'},
                layout=widgets.Layout(width='450px')
            )
            ds.append(d)
        marco.f_globals['resp_' + str(i)] = ds
        display(widgets.VBox(ds))
    elif t == 'simple':
        w = widgets.FloatText(value=0.0, description='Respuesta:')
        marco.f_globals['resp_' + str(i)] = w
        display(w)
    elif t == 'matriz':
        # Cada FILA (fórmula/operación) arriba y, debajo, un desplegable con
        # la COLUMNA (tipo de error) que le corresponde. Igual que "clasificar".
        cols = p['columnas']
        ds = []
        hijos = []
        for fila_lbl in p['filas']:
            hijos.append(widgets.HTML(f'<div style="margin-top:8px;font-weight:bold">{fila_lbl}</div>'))
            d = widgets.Dropdown(
                options=[(c, k) for k, c in enumerate(cols)],
                value=None,
                description='Elige:',
                layout=widgets.Layout(width='540px'),
            )
            ds.append(d)
            hijos.append(d)
        marco.f_globals['resp_' + str(i)] = ds
        display(widgets.VBox(hijos))
    elif t in ('clasificar', 'ordenar'):
        # Un ítem por línea: el texto del ítem arriba y su desplegable abajo,
        # con ancho suficiente para que se lea la opción elegida.
        opcs = p.get('opciones') or p.get('categorias') or []
        ds = []
        hijos = []
        for it in p['items']:
            hijos.append(widgets.HTML(f'<div style="margin-top:8px;font-weight:bold">{it}</div>'))
            d = widgets.Dropdown(
                options=[(o, k) for k, o in enumerate(opcs)],
                value=None,
                description='Elige:',
                layout=widgets.Layout(width='540px'),
            )
            ds.append(d)
            hijos.append(d)
        marco.f_globals['resp_' + str(i)] = ds
        display(widgets.VBox(hijos))
    elif t == 'completa':
        txs = []
        for h in p['huecos']:
            tx = widgets.Text(value='', description=f'{h}:',
                              style={'description_width': 'initial'})
            txs.append(tx)
        marco.f_globals['resp_' + str(i)] = txs
        display(widgets.VBox(txs))
    elif t == 'slider':
        st = float(p.get('step', 1))
        if st < 1:
            w = widgets.FloatSlider(value=float(p.get('min', 0)), min=float(p.get('min', 0)),
                                    max=float(p.get('max', 10)), step=st, description='Valor:')
        else:
            w = widgets.IntSlider(value=int(p.get('min', 0)), min=int(p.get('min', 0)),
                                  max=int(p.get('max', 10)), step=int(st), description='Valor:')
        marco.f_globals['resp_' + str(i)] = w
        display(w)


class Examen:
    def __init__(self, alumno_id):
        self.alumno_id = alumno_id
        self.nc = extraer_nc(alumno_id)  # NC real (sin el dominio del correo)
        self.rng = np.random.default_rng(semilla(self.nc, TAREA, _INTENTO))
        self.preguntas = []
        self.soluciones = []
        self.pesos = []

    def generar(self):
        self.preguntas = []
        self.soluciones = []
        self.pesos = []
        for slot in TIPOS:
            banco = slot['banco']
            idx = int(self.rng.integers(len(banco)))
            p, sol = banco[idx](self.rng)
            self.preguntas.append(p)
            self.soluciones.append(sol)
            self.pesos.append(slot['peso'])
        return self

    def mostrar(self):
        display(Markdown('## 📝 Tu examen personalizado'))
        total = builtins.sum(self.pesos)
        for i, (p, w) in enumerate(zip(self.preguntas, self.pesos), 1):
            _render_pregunta(i, p, w, total)
        return self

    def _correcta(self, tipo, val, sol):
        if tipo in ('simple', 'slider'):
            try:
                return builtins.abs(builtins.float(val) - sol) <= TOLERANCIA * builtins.max(1.0, builtins.abs(sol))
            except Exception:
                return False
        if tipo == 'opcion':
            try:
                return int(val) == sol
            except Exception:
                return False
        if tipo == 'parejas':
            try:
                return tuple(val) == tuple(sol)
            except Exception:
                return False
        return False

    def _calificar_funcion(self, i, p, peso, marco):
        fn = marco.f_globals.get(p['funcion']) if marco else None
        if fn is None:
            return {'i': i, 'estado': 'sin respuesta', 'puntos': 0.0, 'peso': peso, 'sol': p, 'val': None}
        casos = p.get('casos') or []
        if not casos:
            return {'i': i, 'estado': 'sin respuesta', 'puntos': 0.0, 'peso': peso, 'sol': p, 'val': None}
        aciertos = 0
        detalle = []
        for caso in casos:
            entrada, esperado = caso[0], caso[1]
            res = None
            ok = False
            try:
                res = fn(*entrada) if isinstance(entrada, tuple) else fn(entrada)
                ok = builtins.abs(builtins.float(res) - esperado) <= TOLERANCIA * builtins.max(1.0, builtins.abs(esperado))
            except Exception:
                ok = False
            if ok:
                aciertos += 1
            detalle.append((entrada, esperado, res, ok))
        puntos = peso * aciertos / builtins.len(casos)
        estado = 'correcta' if aciertos == builtins.len(casos) else ('parcial' if aciertos > 0 else 'incorrecta')
        return {'i': i, 'estado': estado, 'puntos': puntos, 'peso': peso, 'sol': p, 'val': detalle}

    def _calificar_matriz(self, i, p, sol, peso, val):
        # sol = lista de índices de columna (uno por fila). Crédito 1 punto por fila.
        if val is None:
            return {'i': i, 'estado': 'sin respuesta', 'puntos': 0.0, 'peso': peso, 'sol': sol, 'val': None}
        n = builtins.len(sol) if isinstance(sol, (list, tuple)) else 1
        if n == 0:
            return {'i': i, 'estado': 'sin respuesta', 'puntos': 0.0, 'peso': peso, 'sol': sol, 'val': val}
        aciertos = 0
        try:
            for j, s in enumerate(sol):
                if builtins.abs(int(val[j]) - int(s)) < 1e-12:
                    aciertos += 1
        except Exception:
            aciertos = 0
        puntos = peso * aciertos / n
        estado = 'correcta' if aciertos == n else ('parcial' if aciertos > 0 else 'incorrecta')
        return {'i': i, 'estado': estado, 'puntos': puntos, 'peso': peso, 'sol': sol, 'val': val}

    def _calificar_completa(self, i, p, sol, peso, val):
        # val = lista de textos; sol = lista de listas de respuestas aceptadas
        if val is None:
            return {'i': i, 'estado': 'sin respuesta', 'puntos': 0.0, 'peso': peso, 'sol': sol, 'val': None}
        n = builtins.len(sol)
        if n == 0:
            return {'i': i, 'estado': 'sin respuesta', 'puntos': 0.0, 'peso': peso, 'sol': sol, 'val': val}
        aciertos = 0
        try:
            for j, acept in enumerate(sol):
                acept_set = builtins.set(str(a).strip().lower() for a in (acept if isinstance(acept, (list, tuple, set)) else [acept]))
                if str(val[j]).strip().lower() in acept_set:
                    aciertos += 1
        except Exception:
            aciertos = 0
        puntos = peso * aciertos / n
        estado = 'correcta' if aciertos == n else ('parcial' if aciertos > 0 else 'incorrecta')
        return {'i': i, 'estado': estado, 'puntos': puntos, 'peso': peso, 'sol': sol, 'val': val}

    def calificar(self, respuestas, marco=None):
        filas = []
        for i, (p, sol) in enumerate(zip(self.preguntas, self.soluciones), 1):
            peso = self.pesos[i - 1]
            if p['tipo'] == 'funcion':
                filas.append(self._calificar_funcion(i, p, peso, marco))
                continue
            if p['tipo'] == 'matriz':
                filas.append(self._calificar_matriz(i, p, sol, peso, respuestas.get(i)))
                continue
            if p['tipo'] in ('parejas', 'clasificar', 'ordenar'):
                filas.append(self._calificar_matriz(i, p, sol, peso, respuestas.get(i)))
                continue
            if p['tipo'] == 'completa':
                filas.append(self._calificar_completa(i, p, sol, peso, respuestas.get(i)))
                continue
            val = respuestas.get(i)
            if val is None:
                filas.append({'i': i, 'estado': 'sin respuesta', 'puntos': 0.0, 'peso': peso, 'sol': sol, 'val': None})
                continue
            ok = self._correcta(p['tipo'], val, sol)
            filas.append({'i': i, 'estado': 'correcta' if ok else 'incorrecta',
                          'puntos': float(peso) if ok else 0.0, 'peso': peso, 'sol': sol, 'val': val})
        return filas


# =====================================================================
# FUNCIONES QUE USA EL ALUMNO (cero fricción: sin argumentos)
# =====================================================================
_EXAMEN = None
_INTENTO = 1            # número de intento actual (se lee del servidor)
_INTENTO_LEIDO = False  # evita volver a consultar en cada pregunta
_CORREGIR = False       # bandera: ya se dio la oportunidad de corregir en este intento
_BLOQUEADO = None       # si el servidor dice que no es hora del examen, guarda el motivo


def _sincronizar_intento(alumno, forzar=False):
    """Lee del servidor el intento actual (accion 'intento') para la semilla.

    Si la tarea tiene un examen activo, el servidor valida aquí la ventana de
    horario: fuera de la hora de clase marca _BLOQUEADO y no se puede ni
    empezar a responder. En modo DEBUG local (NC del profesor) se ignora esa
    ventana para poder probar a cualquier hora.
    """
    global _INTENTO, _INTENTO_LEIDO, _BLOQUEADO, _CORREGIR
    if _INTENTO_LEIDO and not forzar:
        return _INTENTO
    import requests
    nc = extraer_nc(alumno)
    debug = _es_modo_debug(nc)

    # Modo debug: simular que NO es la hora del examen (para probar el bloqueo)
    if debug and globals().get('DEBUG_FUERA_DE_HORA'):
        _BLOQUEADO = 'Modo debug: simulación de "no es la hora del examen".'
        print('🚫 (modo debug) No es el momento de hacer el examen.')
        print('   ', _BLOQUEADO)
        _INTENTO_LEIDO = True
        return _INTENTO

    try:
        r = requests.post(APPS_SCRIPT_URL, json={
            'accion': 'intento', 'token': WEBHOOK_TOKEN, 'NC': nc, 'tarea': TAREA
        }, timeout=20).json()
        if r.get('status') == 'ok':
            d = r.get('data') or {}
            _INTENTO = int(d.get('semilla') or d.get('intento') or 1)   # semilla = juego de preguntas
            _CORREGIR = (int(d.get('intento', 0) or 0) >= 1)            # intento >= 1 = usó corrección
            _BLOQUEADO = None
            linea = f'🎯 Semilla {_INTENTO} para NC {nc}'
            if d.get('estado'):
                linea += '  ·  ' + str(d.get('estado'))
            print(linea)
        elif debug:
            # En modo debug se ignora el error de ventana del servidor
            _BLOQUEADO = None
            print(f'🔧 Modo DEBUG (NC {nc}): se ignora la ventana y puedes probar a cualquier hora.')
            print(f'🎯 Semilla {_INTENTO} para NC {nc}')
        else:
            _BLOQUEADO = str(r.get('message') or 'no se pudo leer el intento')
            print('🚫 No es el momento de hacer el examen.')
            print('   ', _BLOQUEADO)
            _INTENTO_LEIDO = True
            return _INTENTO
    except Exception as e:
        if debug:
            _BLOQUEADO = None
            print(f'🔧 Modo DEBUG (NC {nc}): sin conexión al servidor; se continúa localmente.')
            print(f'🎯 Semilla {_INTENTO} para NC {nc}')
        else:
            print('⚠️ No se pudo conectar para leer tu intento (', e, '). Uso intento', _INTENTO)
    _INTENTO_LEIDO = True
    return _INTENTO


def leer_intento():
    """Consulta al servidor el número de intento actual (para la semilla)."""
    import inspect
    marco = inspect.currentframe().f_back
    alumno = marco.f_globals.get('alumno_id')
    if not alumno:
        print('Primero identifícate con tu correo institucional.')
        return 1
    return _sincronizar_intento(alumno, forzar=True)


def _marcar_correccion(alumno):
    """Registra en el servidor que el alumno ya usó su corrección (80-90)."""
    global _CORREGIR
    _CORREGIR = True
    import requests
    try:
        nc = extraer_nc(alumno)
        r = requests.post(APPS_SCRIPT_URL, json={
            'accion': 'corregir', 'token': EXAMEN_TOKEN, 'NC': nc, 'tarea': TAREA
        }, timeout=20).json()
        if r.get('status') != 'ok':
            print('   (no se pudo registrar la corrección en el servidor)')
    except Exception:
        pass


def _avanzar_intento(alumno):
    """Registra en el servidor un nuevo intento (accion 'avanzar') e invalida el examen."""
    global _EXAMEN, _INTENTO, _INTENTO_LEIDO, _CORREGIR
    import requests
    nc = extraer_nc(alumno)
    npreg = len(_EXAMEN.pesos) if _EXAMEN is not None else 13
    nuevo = None
    try:
        r = requests.post(APPS_SCRIPT_URL, json={
            'accion': 'avanzar', 'token': EXAMEN_TOKEN, 'NC': nc, 'tarea': TAREA,
            'nPreguntas': npreg
        }, timeout=20).json()
        if r.get('status') == 'ok':
            nuevo = int((r.get('data') or {}).get('semilla') or ((r.get('data') or {}).get('intento')) or 1)
        else:
            print('⚠️ No se pudo registrar la nueva semilla (', r.get('message'), ').')
    except Exception as e:
        print('⚠️ No se pudo conectar para registrar la nueva semilla (', e, ').')
    if nuevo is None:
        nuevo = _INTENTO + 1
    _INTENTO = nuevo
    _INTENTO_LEIDO = True
    _EXAMEN = None
    _CORREGIR = False
    print(f'🔄 Vuelve a ejecutar las celdas de las preguntas para generar tu nuevo examen.')
    return nuevo


def generar_examen(alumno_id):
    global _EXAMEN
    _EXAMEN = Examen(alumno_id).generar().mostrar()
    return None  # evita que se muestre el objeto Examen en la celda


def pregunta(numero):
    """Muestra UNA sola pregunta (1..N) de tu examen personalizado.

    La primera vez genera el examen a partir de tu correo (semilla) y las
    siguientes reutilizan el mismo examen, así las preguntas son estables.
    """
    import inspect
    global _EXAMEN
    marco0 = inspect.currentframe().f_back
    alumno0 = marco0.f_globals.get('alumno_id')
    debug = bool(alumno0) and _es_modo_debug(extraer_nc(alumno0))

    # Fuera de la ventana (solo aplica en modo normal, no en debug)
    if _BLOQUEADO and not debug:
        print('🚫 No es el momento de hacer el examen.')
        print('   ', _BLOQUEADO)
        return None
    if _EXAMEN is None:
        marco = inspect.currentframe().f_back
        alumno = marco.f_globals.get('alumno_id')
        if not alumno:
            print('Primero identifícate con tu correo institucional.')
            return None
        # En debug se re-evalúa cada vez (para que cambie DEBUG_FUERA_DE_HORA)
        _sincronizar_intento(alumno, forzar=debug)
        if _BLOQUEADO:
            print('🚫 No es el momento de hacer el examen.')
            print('   ', _BLOQUEADO)
            return None
        _EXAMEN = Examen(alumno).generar()
    if 1 <= numero <= len(_EXAMEN.preguntas):
        marco = inspect.currentframe().f_back
        p = _EXAMEN.preguntas[numero - 1]
        peso = _EXAMEN.pesos[numero - 1]
        total = builtins.sum(_EXAMEN.pesos)
        _render_pregunta(numero, p, peso, total)
        _crear_widget_respuesta(numero, p, marco)
    return None


def _leer_valor(marco, i):
    g = marco.f_globals
    w = g.get('resp_' + str(i))
    if w is not None:
        if isinstance(w, list):
            return [x.value for x in w]
        if hasattr(w, 'value'):
            return w.value
    return g.get('r' + str(i))


def _respuestas_del_cuaderno(marco):
    n = len(_EXAMEN.soluciones)
    respuestas = {}
    for i in range(1, n + 1):
        v = _leer_valor(marco, i)
        if v is not None:
            respuestas[i] = v
    return respuestas


def _imprimir_resultado(filas):
    total = builtins.sum(f['puntos'] for f in filas)
    maximo = builtins.sum(f['peso'] for f in filas)
    print(f'Calificación: {total:g}/{maximo:g}')
    for f in filas:
        i = f['i']
        estado = f['estado']
        p = f['puntos']
        w = f['peso']
        if estado == 'correcta':
            print(f'  Pregunta {i}: ✅ correcta     ({p:g}/{w:g})')
        elif estado == 'parcial':
            print(f'  Pregunta {i}: 🟡 parcial      ({p:g}/{w:g})')
        elif estado == 'sin respuesta':
            print(f'  Pregunta {i}: ⚠️ sin respuesta (0/{w:g})')
        else:
            print(f'  Pregunta {i}: ❌ incorrecta   ({p:g}/{w:g})')
    return total / builtins.max(1, maximo)


def calificar():
    """CALIFICAR Y ENVIAR (acción única).

    Muestra la calificación en % y, si es >= MIN_APROBACION, envía las
    respuestas automáticamente. En el rango [90, 100) avisa que aún se puede
    corregir para intentar llegar a 100 (con el riesgo que conlleva).
    """
    import inspect
    global _CORREGIR
    if _BLOQUEADO:
        print('🚫 No es el momento de hacer el examen.')
        print('   ', _BLOQUEADO)
        return 0.0
    if _EXAMEN is None:
        print('Primero ejecuta las celdas de las preguntas.')
        return 0.0
    marco = inspect.currentframe().f_back  # celda del cuaderno
    alumno = marco.f_globals.get('alumno_id')
    if not alumno:
        print('Primero selecciona tu nombre en la celda de identificación.')
        return 0.0
    respuestas = _respuestas_del_cuaderno(marco)
    filas = _EXAMEN.calificar(respuestas, marco)
    total = builtins.sum(f['puntos'] for f in filas)
    maximo = builtins.sum(f['peso'] for f in filas)
    calif = total / builtins.max(1, maximo)
    pct = calif * 100
    print(f'Calificación: {pct:.2f}%')

    if calif >= MIN_APROBACION:      # >= 90% → envía automáticamente
        _CORREGIR = False
        _enviar_respuestas(marco, alumno, filas, pct)
        return calif

    if pct >= 80.0 and not _CORREGIR:  # 80–90 primera vez: corregir una vez
        _marcar_correccion(alumno)
        print('🟡 Tu calificación está entre 80% y 90%, por lo que NO se envió.')
        print('   Puedes corregir tus respuestas UNA vez y volver a ejecutar esta celda.')
        return calif

    # <80 %, o 80–90 tras ya haber corregido → nuevo intento (preguntas nuevas)
    _avanzar_intento(alumno)
    return calif


def _enviar_respuestas(marco, alumno, filas, pct):
    import requests
    puntos = [f['puntos'] for f in filas]
    pesos = [f['peso'] for f in filas]
    nc_envio = extraer_nc(alumno)
    payload = {
        'accion': 'examen',
        'token': EXAMEN_TOKEN,
        'NC': nc_envio,
        'tarea': TAREA,
        'respuestas': puntos,
        'pesos': pesos,
        'maxPuntos': builtins.max(pesos) if pesos else 2,
    }
    try:
        r = requests.post(APPS_SCRIPT_URL, json=payload, timeout=20)
        data = r.json()
        if data.get('status') == 'ok':
            if pct >= 99.999:
                print('🎉 Se enviaron tus respuestas satisfactoriamente (100%).')
            else:
                print('✅ Se enviaron tus respuestas satisfactoriamente.')
                print('   Aún puedes corregir tus respuestas incorrectas, con el riesgo que conlleva.')
            d = data.get('data') or {}
            if d.get('ventana'):
                print('   Ventana:', d['ventana'].get('motivo', 'ok'))
            print(f"   Intento: {d.get('intento')} | Total: {d.get('total')}")
            return True
        else:
            print('⚠️ Ocurrió un problema al enviar tus respuestas.')
            print('   Si el problema se repite varias veces, contacta a tu profesor.')
            print('   Detalle:', data.get('message', data))
    except Exception as e:
        print('❌ Ocurrió un problema al enviar tus respuestas.')
        print('   Puede ser por una demora o timeout. Si el problema se repite varias veces, contacta a tu profesor.')
        print('   Detalle:', e)
    return False


def enviar():
    """(Compatible) En esta versión calificar ya envía; este es un alias."""
    return calificar()