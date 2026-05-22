"""
================================================================================
Dimensionamiento de un sistema solar térmico para ACS en un hotel
Método F-Chart
================================================================================
Descripción:
    Este script dimensiona un sistema solar térmico para producción de Agua
    Caliente Sanitaria (ACS) en un hotel, utilizando el método F-Chart.
    El método estima la fracción solar anual (f) mediante correlaciones
    empíricas basadas en dos parámetros adimensionales (D1 y D2).

Dependencias:
    - numpy
    - pandas
    - scipy (opcional, para cargar archivos .mat)
================================================================================
"""

import os
import numpy as np
import pandas as pd


# ==============================================================================
# FUNCIONES
# ==============================================================================

def printSection(title, separator="="):
    """Imprime un encabezado de sección visible."""
    width = 80
    if separator == "=":
        print("\n" + "="*width)
        print(f"  {title}")
        print("="*width)
    else:
        print(f"\n► {title}")
        print("-"*width)

def calcularFraccionSolar(Ac):
    """
    Calcula la fracción solar anual para un área de captación dada.
    Vectorizado para todo el año.
    """
    # Parámetros adimensionales (vectorizados para todos los meses)
    D1 = (n0 * HTmes * Ac) / Qm
    D2 = (a1Mes * Ac * (tempSum - Tamb)) / Qm
    
    # Fracción solar mensual (correlación F-Chart)
    fm = 1 - np.exp(-(a*D1 + b*D2 + c*D1**2 + d*D2**2 + e*D1*D2))
    
    # Energías (vectorizadas)
    Qu   = Qm * fm       # Energía solar útil
    Qaux = Qm - Qu       # Energía auxiliar
    
    # Fracción solar anual
    f = np.sum(Qu) / np.sum(Qm)
    
    return f, fm, Qu, Qaux, D1, D2

def calcularParametrosMes(idxMes, Ac, fobjVar):
    """
    Calcula los parámetros D1, D2 y fracción solar (fm) para un mes específico.
    
    Args:
        idxMes: Índice del mes
        Ac: Área de captación (m²)
        fobjVar: Fracción solar objetivo
    
    Returns:
        Diccionario con todos los parámetros del mes
    """
    HT = HTmes[idxMes]
    mes = meses[idxMes]
    Qm_mes = Qm[idxMes]
    Tamb_mes = Tamb[idxMes]
    a1_mes = a1Mes[idxMes]
    
    # Calcular Ac si es necesario (cuando fobjVar != None)
    if fobjVar is not None:
        Ac_calc = (fobjVar * Qm_mes) / (nSys * HT)
    else:
        Ac_calc = Ac
    
    # Parámetros adimensionales
    D1 = (n0 * HT * Ac_calc) / Qm_mes
    D2 = (a1_mes * Ac_calc * (tempSum - Tamb_mes)) / Qm_mes
    
    # Fracción solar mensual
    fm = 1 - np.exp(-(a*D1 + b*D2 + c*D1**2 + d*D2**2 + e*D1*D2))
    
    return {
        'mes': mes,
        'HT': HT,
        'Tamb': Tamb_mes,
        'Qm': Qm_mes,
        'Ac': Ac_calc,
        'D1': D1,
        'D2': D2,
        'fm': fm,
        'fobj': fobjVar if fobjVar is not None else fobj
    }

def cargarDatosClimaticos(dataPath):
    """
    Carga radiación y temperatura desde archivos CSV.
    
    Returns:
        Tupla (HTdia, Tamb) con arrays de 12 elementos
    """
    dfGTI = pd.read_csv(os.path.join(dataPath, r'GTI (opt)/monthlyRadiation.csv'))
    HTdia = (dfGTI[dfGTI['Component'] == 'GTI']['Irradiance'].to_numpy()) / 1000

    dfTemp = pd.read_csv(os.path.join(dataPath, r'GHI/irradiance.csv'))
    Tamb = dfTemp.groupby('Month')['Temperature'].mean().to_numpy()
    
    return HTdia, Tamb

def procesarParametrosMes(indices, Ac=None):
    """
    Procesa parámetros con grupos de índices para análisis comparativo.
    Útil para generar resúmenes multi-mes.
    
    Args:
        indices: Lista de índices a procesar
        Ac: Área de captación (usa Ac0 si es None)
    
    Returns:
        Diccionario con arreglos de parámetros
    """
    if Ac is None:
        Ac = Ac0
    
    indices = np.atleast_1d(indices)
    HTs = HTmes[indices]
    meses_list = meses[indices]
    Qms = Qm[indices]
    Tambs = Tamb[indices]
    
    D1s = (n0 * HTs * Ac) / Qms
    D2s = (a1Mes[indices] * Ac * (tempSum - Tambs)) / Qms
    fms = 1 - np.exp(-(a*D1s + b*D2s + c*D1s**2 + d*D2s**2 + e*D1s*D2s))
    
    return {
        'meses': meses_list,
        'HT': HTs,
        'Tamb': Tambs,
        'Qm': Qms,
        'D1': D1s,
        'D2': D2s,
        'fm': fms
    }

def procesarCaso(idxMes, Ac, fobjVar, nombreCaso, criterio):
    """
    Procesa un caso específico e imprime resultados.
    
    Args:
        idxMes: Índice del mes a usar
        Ac: Área de captación (m²)
        fobjVar: Fracción solar objetivo (None si se mantiene Ac)
        nombreCaso: Nombre descriptivo del caso
        criterio: Descripción de las suposiciones
    
    Returns:
        Diccionario con parámetros del caso
    """
    print(f"\n {nombreCaso}")
    print(f"Suposiciones: {criterio}\n")
    
    params = calcularParametrosMes(idxMes, Ac, fobjVar)
    
    print(f"  Mes: {params['mes']}")
    print(f"  Parámetros mensuales: HT={params['HT']:.2f} kWh/m²·mes, " +
          f"Tamb={params['Tamb']:.1f}°C, Qm={params['Qm']:.2f} kWh/mes, " +
          f"Ac={params['Ac']:.2f} m²")
    print(f"  Parámetros adimensionales: D1={params['D1']:.4f}, D2={params['D2']:.4f}")
    print(f"  Fracción solar mensual (f): {params['fm']:.4f}")
    
    return params

# ==============================================================================
# SECCIÓN 1: DATOS DE ENTRADA
# ==============================================================================

printSection("SECCIÓN 1: DATOS DE ENTRADA")

# --- Ocupación ---
habs = 30           # Número de habitaciones
ocupProm = 2        # Promedio de personas por habitación
usuDia = habs * ocupProm  # Usuarios al día
print(f"  Ocupación: {habs} hab × {ocupProm} person/hab = {usuDia} usuarios/día")

# --- Demanda de ACS ---
demACS = 50        # Litros por persona por día (L/persona·día)
demDiaACS = demACS * usuDia  # Demanda diaria total (L/día)
tempSum = 45       # Temperatura de suministro (°C)
tempEnt = 15       # Temperatura de entrada del agua en red (°C)
print(f"  Demanda ACS: {demACS} L/person·día = {demDiaACS} L/día a {tempSum}°C")

# --- Condiciones climáticas (valores de referencia anuales) ---
HTpromRef = 5.5    # Radiación solar inclinada media anual (kWh/m²·día)
TambProm  = 18     # Temperatura ambiente promedio anual (°C)

# --- Características del colector solar ---
Ab = 2              # Área bruta del colector (m²)
n0 = 0.75           # Eficiencia óptica (adimensional)
a1 = 4.5            # Coeficiente de pérdidas térmicas (W/m²·K)
beta = 20           # Ángulo de inclinación del colector (°)
print(f"  Colector: Área={Ab}m², η₀={n0}, a₁={a1} W/m²K, β={beta}°")


# ==============================================================================
# SECCIÓN 2: ENERGÍA TÉRMICA REQUERIDA
# ==============================================================================

printSection("SECCIÓN 2: ENERGÍA TÉRMICA REQUERIDA")

rho     = 1.0                   # Densidad del agua (kg/L)
calEsp = 4184 / 3.6e6          # Calor específico del agua (kWh/kg·°C)
masaACS = rho * demDiaACS    # Masa de agua calentada por día (kg/día)

# Energía diaria requerida (kWh/día)
Qd = masaACS * calEsp * (tempSum - tempEnt)
print(f"  Energía diaria: {Qd:.4f} kWh/día")

# --- Datos mensuales ---
meses    = np.array(["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
                      "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"])
diasMes = np.array([31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
Qm       = Qd * diasMes  # Energía mensual requerida (kWh/mes)

print(f"  Demanda anual: {np.sum(Qm):.2f} kWh/año")

# Tabla de demanda mensual
print("\n  Demanda mensual:")
dfDemand = pd.DataFrame({
    "Mes": meses,
    "Días": diasMes,
    "Qm (kWh)": np.round(Qm, 2)
})

print(dfDemand.to_string(index=False))

path = os.path.dirname(__file__)
resultsPath = os.path.join(path, r'results/F-Chart')
dfDemand.to_excel(os.path.join(resultsPath, 'energiaRequerida.xlsx'), index=False)

# ==============================================================================
# SECCIÓN 3: DATOS CLIMÁTICOS MENSUALES
# ==============================================================================

printSection("SECCIÓN 3: DATOS CLIMÁTICOS MENSUALES")

dataPath = os.path.join(path, 'results')

# Cargar datos climáticos con función
HTdia, Tamb = cargarDatosClimaticos(dataPath)

# Radiaciones (vectorizadas)
HTmes = HTdia * diasMes  # Radiación mensual (kWh/m²·mes)

# Tabla de datos climáticos
print("  Datos climáticos mensuales:")
dfMetData = pd.DataFrame({
    "Mes": meses,
    "HTdia (kWh/m²d)": np.round(HTdia, 3),
    "HTmes (kWh/m²m)": np.round(HTmes, 2),
    "Tamb (°C)": np.round(Tamb, 1)
})

print(dfMetData.to_string(index=False))
dfMetData.to_excel(os.path.join(resultsPath, 'datosClimaticos.xlsx'), index=False)


# ==============================================================================
# SECCIÓN 4: ÁREA DE CAPTACIÓN INICIAL
# ==============================================================================

printSection("SECCIÓN 4: DIMENSIONAMIENTO PRELIMINAR")

HTprom = np.mean(HTmes)   # Radiación mensual promedio (kWh/m²·mes)
Qprom  = np.mean(Qm)      # Energía requerida promedio (kWh/mes)

# Rango admitido de fracción solar objetivo
fobjMin = 0.6
fobjMax = 0.7
fobj  = (fobjMin + fobjMax) / 2   # Fracción solar objetivo (media del rango)
nSys = 0.45                         # Eficiencia estimada del sistema (global)

# Área de captación inicial (m²)
Ac0 = (fobj * Qprom) / (nSys * HTprom)
print(f"  Radiación promedio: {HTprom:.2f} kWh/m²·mes")
print(f"  Energía promedio: {Qprom:.2f} kWh/mes")
print(f"  Fracción objetivo: {fobjMin} - {fobjMax} (media: {fobj:.2f})")
print(f"  Área inicial estimada: {Ac0:.2f} m²")

# ==============================================================================
# SECCIÓN 5: MÉTODO F-CHART (OPTIMIZADO CON BÚSQUEDA BINARIA)
# ==============================================================================

printSection("SECCIÓN 5: CÁLCULO F-CHART")

# Conversión del coeficiente de pérdidas térmicas mensual (W/m²K a kWh/m²K)
horasMes = diasMes * 24  # Horas por mes
a1Mes = (a1 * horasMes)/1000     

# Constantes empíricas de la correlación F-Chart
a, b, c, d, e = 0.525, 0.352, 1.2008, 0.0127, -0.3319

# Área de captación inicial
Ac = Ac0  

# Procesar los tres casos de análisis
idxRep = np.argmin(np.abs(HTmes - HTprom))
paramsRep = procesarCaso(
    idxRep, 
    Ac0, 
    None,  # Mantener Ac0
    "-----SUBSECCIÓN 5.1: MES REPRESENTATIVO-----",
    "HT del mes más cercano al promedio manteniendo Ac0 y fobj"
)

idxSub = np.argmax(HTmes)
paramsSub = procesarCaso(
    idxSub,
    None,
    0.33,  # fobj bajo
    "-----SUBSECCIÓN 5.2: CASO SUBDIMENSIONADO-----",
    "fobj = 0.33, Ac recalculada, HT del mes con mayor radiación"
)

idxSob = np.argmin(HTmes)
paramsSob = procesarCaso(
    idxSob,
    None,
    1.0,  # fobj alto
    "-----SUBSECCIÓN 5.3: CASO SOBREDIMENSIONADO-----",
    "fobj = 1.0, Ac recalculada, HT del mes con menor radiación"
)

print("\n-----RESUMEN DE CASOS-----")
dfCasos = pd.DataFrame({
    'Caso': ['Representativo', 'Subdimensionado', 'Sobredimensionado'],
    'Mes': [paramsRep['mes'], paramsSub['mes'], paramsSob['mes']],
    'HT (kWh/m²·mes)': [paramsRep['HT'], paramsSub['HT'], paramsSob['HT']],
    'Tamb (°C)': [paramsRep['Tamb'], paramsSub['Tamb'], paramsSob['Tamb']],
    'Qm (kWh/mes)': [paramsRep['Qm'], paramsSub['Qm'], paramsSob['Qm']],
    'Ac (m²)': [paramsRep['Ac'], paramsSub['Ac'], paramsSob['Ac']],
    'fobjetivo': [paramsRep['fobj'], paramsSub['fobj'], paramsSob['fobj']],
    'D1': [paramsRep['D1'], paramsSub['D1'], paramsSob['D1']],
    'D2': [paramsRep['D2'], paramsSub['D2'], paramsSob['D2']],
    'f (fracción solar)': [paramsRep['fm'], paramsSub['fm'], paramsSob['fm']]
})

print(dfCasos.to_string(index=False))
dfCasos.to_excel(os.path.join(resultsPath, 'aplicacionF-Chart.xlsx'), index=False)

# Cálculo para todos los meses
print("\n-----SUBSECCIÓN 5.4: DIMENSIONAMIENTO ADECUADO-----")
iteracion = 0
maxIter = 1000

while iteracion < maxIter:
    iteracion += 1
    
    # Parámetros adimensionales
    D1 = (n0 * HTmes * Ac) / Qm
    D2 = (a1Mes * Ac * (tempSum - Tamb)) / Qm
    
    # Fracción solar mensual
    fm = 1 - np.exp(-(a*D1 + b*D2 + c*D1**2 + d*D2**2 + e*D1*D2))
    
    # Energía requerida y auxiliar
    Qu = Qm * fm
    Qaux = Qm - Qu
    
    # Fracción solar anual
    f = np.sum(Qu) / np.sum(Qm)
    
    if f < fobjMin:
        Ac += 0.1
    elif f > fobjMax:
        Ac -= 0.1
    else:
        break

if iteracion >= maxIter:
    print(f"⚠️ Advertencia: Alcanzado límite de {maxIter} iteraciones")

print(f"  ✓ Convergencia en {iteracion} iteraciones")
print(f"  Área final: {Ac:.2f} m² | Fracción solar anual: {f:.4f}")

# ==============================================================================
# SECCIÓN 6: RESULTADOS DETALLADOS
# ==============================================================================

printSection("SECCIÓN 6: RESULTADOS DETALLADOS")

# Tabla resumida general
print("\n  Resumen de diseño:")
dfResumen = pd.DataFrame({
    "Parámetro": ["Demanda energética anual", "Radiación promedio", "Fracción objetivo", 
                  "Eficiencia sistema", "Área inicial", "Área final", "Fracción solar real"],
    "Valor": [
        f"{np.sum(Qm):.1f} kWh/año",
        f"{HTprom:.2f} kWh/m²·mes",
        f"{fobj:.3f}",
        f"{nSys:.2%}",
        f"{Ac0:.2f} m²",
        f"{Ac:.2f} m²",
        f"{f:.4f}"
    ]
})
print(dfResumen.to_string(index=False, header=False))

# Tabla mensual completa (con todos los parámetros)
print("\n  Análisis mensual detallado:")
dfMensual = pd.DataFrame({
    "Mes": meses,
    "Días": diasMes,
    "HTmes": np.round(HTmes, 2),
    "Tamb": np.round(Tamb, 1),
    "Qm": np.round(Qm, 1),
    "D1": np.round(D1, 4),
    "D2": np.round(D2, 4),
    "fm": np.round(fm, 4),
    "Qu": np.round(Qu, 1),
    "Qaux": np.round(Qaux, 1)
})

# Renombrar columnas para que sean más legibles
dfMensual.columns = ["Mes", "d", "HT(m²/m)", "T(°C)", "Q(kWh)", "D₁", "D₂", "f", "Q_sol", "Q_aux"]
print(dfMensual.to_string(index=False))
dfMensual.to_excel(os.path.join(resultsPath, 'resultados.xlsx'), index=False)

# Energía anual
print(f"\n  Energía anual:")
print(f"    Total requerida: {np.sum(Qm):,.0f} kWh/año")
print(f"    Energía solar: {np.sum(Qu):,.0f} kWh/año ({f:.1%})")
print(f"    Energía auxiliar: {np.sum(Qaux):,.0f} kWh/año ({1-f:.1%})")


# ==============================================================================
# SECCIÓN 7: DIMENSIONAMIENTO DE COLECTORES
# ==============================================================================

printSection("SECCIÓN 7: ESPECIFICACIÓN TÉCNICA")

nCol = int(np.ceil(Ac / Ab))
print(f"  Número de colectores: {nCol} unidades")
print(f"  Especificación técnica:")
print(f"    • Área requerida: {Ac:.2f} m²")
print(f"    • Área por colector: {Ab} m²")
print(f"    • Colectores necesarios: {nCol} unidades")
print(f"    • Área total instalada: {nCol * Ab} m² ({(nCol*Ab - Ac):.2f} m² exceso)")
print(f"    • Fracción solar anual: {f:.2%}")

printSection("CÁLCULO COMPLETADO", separator="-")