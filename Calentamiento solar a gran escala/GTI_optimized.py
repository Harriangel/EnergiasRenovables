"""
GTI Calculator - Irradiancia Global Inclinada (Versión Optimizada)
Calcula la radiación solar global en paneles inclinados (GTI)
a partir de datos TMY y posición solar

Mejoras:
- Funciones reutilizables que eliminan código repetitivo
- Estructura clara y fácil de mantener
- Mejor legibilidad con docstrings y comentarios
- Procesamiento modular en secciones lógicas
"""

import os
import pandas as pd
import numpy as np
import plotly.express as px
from typing import Tuple

# ============================================================================
# CONSTANTES Y CONFIGURACIÓN
# ============================================================================

monthsDf = pd.DataFrame({
    'Month': range(1, 13),
    'MonthName': ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
                  'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'],
    'MonthDays': [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
})

# ============================================================================
# FUNCIONES AUXILIARES - FILE I/O
# ============================================================================

def saveData(df: pd.DataFrame, filePath: str) -> bool:
    """Guarda DataFrame a CSV solo si el archivo no existe.
    
    Args:
        df: DataFrame a guardar
        filePath: Ruta del archivo CSV
        
    Returns:
        True si se guardó, False si ya existe
    """
    if not os.path.exists(filePath):
        df.to_csv(filePath, index=False)
        print(f"✓ Guardado: {filePath}")
        return True
    else:
        print(f"⊘ Archivo ya existe: {filePath}")
        return False


def saveDataFiles(outPath: str, dataFrames: dict) -> None:
    """Guarda todos los datos de irradiancia procesados.
    
    Args:
        path: Ruta base del proyecto
        irradiance, hourly, daily, monthly: DataFrames a guardar
    """    
    for name, dataFrame in dataFrames.items():
        saveData(dataFrame, os.path.join(outPath, f"{name}.csv"))

# ============================================================================
# FUNCIONES AUXILIARES - DATA PROCESSING
# ============================================================================

def formatColumns(df: pd.DataFrame, int_columns: list, 
                               float_columns: list = None) -> pd.DataFrame:
    """Convierte columnas a tipos numéricos.
    
    Args:
        df: DataFrame a convertir
        int_columns: Lista de columnas a convertir a int
        float_columns: Lista de columnas a convertir a float
        
    Returns:
        DataFrame con columnas convertidas
    """
    df = df.copy()
    
    for col in int_columns:
        if col in df.columns:
            df[col] = df[col].astype(int)
    
    if float_columns is None:
        float_columns = [col for col in df.columns if col not in int_columns]
    
    for col in float_columns:
        if col in df.columns:
            df[col] = df[col].astype(float)
    
    return df


def formatDates(df: pd.DataFrame, year: int) -> pd.DataFrame:
    """Formatea fechas a 'dd-mmm' en español.
    
    Args:
        df: DataFrame con columnas Month, Day
        year: Año para crear la fecha
        
    Returns:
        DataFrame con columna Date formateada
    """
    df = df.copy()
    
    df['Date'] = pd.to_datetime({
        'year': year,
        'month': df['Month'],
        'day': df['Day']
    }).dt.strftime('%d-%b')
    
    # Traducir meses al español
    translations = {
        'Jan': 'Ene', 'Apr': 'Abr', 'Aug': 'Ago',
        'Sep': 'Sep', 'Oct': 'Oct', 'Dec': 'Dic'
    }
    
    for en, es in translations.items():
        df['Date'] = df['Date'].str.replace(en, es)
    
    return df

# ============================================================================
# SECCIÓN 1: CARGAR Y PROCESAR DATOS TMY
# ============================================================================

def loadTMYdata(tmyPath: str) -> Tuple[pd.DataFrame, float, float]:
    """Carga el archivo TMY y extrae coordenadas.
    
    Args:
        tmyPath: Ruta del archivo TMY
        
    Returns:
        Tupla (DataFrame procesado, latitud, longitud)
    """
    print("\n" + "="*80)
    print("SECCIÓN 1: Cargando datos TMY")
    print("="*80)
    
    # Leer CSV
    df = pd.read_csv(tmyPath)
    
    # Extraer coordenadas
    latitude = float(df.iloc[0, 5])
    longitude = float(df.iloc[0, 6])
    print(f"Ubicación: Lat {latitude:.2f}°, Long {longitude:.2f}°")
    
    # Limpiar datos
    df.columns = df.iloc[1]
    df = df.iloc[2:].dropna(axis=1, how='all')
    
    # Convertir a tipos numéricos
    time_cols = df.columns.tolist()[:5]
    df = formatColumns(df, time_cols)
    
    return df, latitude, longitude

def meltIrradiance (df: pd.DataFrame, dateCols: list, componentsCols: list) -> pd.DataFrame:
    """Unifica los componentes de irradiancia.
    
    Args:
        df: DataFrame con datos horarios
        dateCols: Lista con el nombre de las columnas de fecha
        componentCols: Lista con el nombre de las componentes de irradiancia
        
    Returns:
        DataFrame con irradiancia en formato largo (Date, Component, Irradiance)
    """
    unpivot = df.melt(
        id_vars = dateCols,
        value_vars = componentsCols,
        var_name='Component', 
        value_name='Irradiance')

    return unpivot

def calculateHourlyIrradiance(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula irradiancia horaria promedio por mes.
    
    Args:
        df: DataFrame con datos horarios
        
    Returns:
        DataFrame agregado por Hora y Mes
    """
    print("\nProcesando irradiancia horaria...")
    
    hourly = df.groupby(['Month', 'Hour', 'Component'])['Irradiance'].mean().reset_index()
    hourly = hourly.merge(monthsDf, on='Month')
    hourly = hourly[['Month', 'MonthName', 'Hour', 'Component', 'Irradiance']]  # Reorganizar columnas
    
    return hourly

def calculateAverageHourlyIrradiance(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula irradiancia promedio horaria.
    
    Args:
        df: DataFrame con datos horarios
        
    Returns:
        DataFrame agregado por Hora
    """
    print("\nProcesando irradiancia promedio horaria...")
    
    hourlyAvg = df.groupby(['Hour', 'Component'])['Irradiance'].mean().reset_index()
    
    return hourlyAvg


def calculateDailyRadiation(df: pd.DataFrame, year: int = 2024) -> pd.DataFrame:
    """Calcula radiación diaria.
    
    Args:
        df: DataFrame con datos horarios
        year: Año para las fechas
        
    Returns:
        DataFrame con radiación diaria
    """
    print("Procesando radiación diaria...")
    
    daily = df.groupby(['Month', 'Day', 'Component'])['Irradiance'].sum().reset_index()
    daily = formatDates(daily, year)
    daily = daily[['Month', 'Day', 'Date', 'Component', 'Irradiance']]  # Reorganizar columnas
    
    return daily


def calculateMonthlyRadiation(daily_df: pd.DataFrame) -> pd.DataFrame:
    """Calcula radiación mensual promedio.
    
    Args:
        daily_df: DataFrame con radiación diaria
        
    Returns:
        DataFrame con radiación mensual
    """
    print("Procesando radiación mensual...")
    
    monthly = daily_df.groupby(['Month', 'Component'])['Irradiance'].mean().reset_index()
    monthly = monthly.merge(monthsDf, on='Month')
    monthly = monthly[['Month', 'MonthName', 'Component', 'Irradiance']]  # Reorganizar columnas
    
    return monthly

# ============================================================================
# SECCIÓN 2: CARGAR Y PROCESAR DATOS SOLARES
# ============================================================================

def loadSolarAngles(azimuthPath: str) -> pd.DataFrame:
    """Carga y procesa datos de ángulos solares (azimut y elevación).
    
    Args:
        azimuthPath: Ruta del archivo de ángulos solares
        
    Returns:
        DataFrame procesado (formato largo)
    """
    print("\n" + "="*80)
    print("SECCIÓN 2: Cargando ángulos solares")
    print("="*80)
    
    # Leer CSV
    df = pd.read_csv(azimuthPath, delimiter=';')
    df = df.iloc[:-1]  # Eliminar última fila
    
    # Procesar columnas de fecha
    df.columns.values[0] = 'Date'
    df['Date'] = pd.to_datetime(df['Date'], format='%Y-%m-%d')
    df['Year'] = df['Date'].dt.year
    df['Month'] = df['Date'].dt.month
    df['Day'] = df['Date'].dt.day
    
    # Limpiar y convertir
    df = df.replace('--', 0).dropna(axis=1, how='all')
    
    time_cols = ['Date', 'Year', 'Month', 'Day']
    df = formatColumns(df, [], 
                                   [col for col in df.columns if col not in time_cols])
    
    # Transformar a formato largo
    df = df.melt(id_vars=time_cols, var_name='Columns', value_name='Value')
    
    # Extraer ángulo y hora
    df['Angles'] = df['Columns'].str.split(' ').str[0]
    df['Hour'] = df['Columns'].str.split(' ').str[1]
    
    df = df[time_cols + ['Hour', 'Angles', 'Value']]
    
    # Limpiar nombres
    df['Angles'] = df['Angles'].str.replace('E', 'Elevation').str.replace('A', 'Azimut')
    df['Hour'] = df['Hour'].str.replace(':00:00', '').astype(int)
    
    return df


def separateAngles(path: str, angles_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Separa azimut y elevación, y guarda en archivos.
    
    Args:
        path: Ruta base del proyecto
        angles_df: DataFrame con ángulos
        
    Returns:
        Tupla (DataFrame azimut, DataFrame elevación)
    """
    print("Separando azimut y elevación solar...")
    
    azimut = angles_df[angles_df['Angles'] == 'Azimut'].rename(columns={'Value': 'Azimut'})
    elevation = angles_df[angles_df['Angles'] == 'Elevation'].rename(columns={'Value': 'Elevation'})
    
    azimut = azimut.drop(columns=['Angles'])
    elevation = elevation.drop(columns=['Angles'])
    
    resultsPath = os.path.join(path, 'results')
    saveData(azimut, os.path.join(resultsPath, 'azimutData.csv'))
    saveData(elevation, os.path.join(resultsPath, 'elevationData.csv'))
    
    return azimut, elevation


def saveIrradianceData(df: pd.DataFrame, components: list, outputPath: str) -> dict:
    """Procesa y guarda datos de irradiancia en diferentes agregaciones.
    
    Args:
        df: DataFrame con datos de irradiancia (debe contener Month, Day, Hour)
        suffix: Sufijo para diferenciar nombres de archivos (ej: 'Tilted', 'Base')
        outputPath: Ruta de la carpeta donde guardar los archivos
        
    Returns:
        Diccionario con los DataFrames procesados
    """
    
    # Procesar datos
    unpivotIrradiance = meltIrradiance(df, ['Month', 'Day', 'Hour'], components)
    hourlyIrradiance = calculateHourlyIrradiance(unpivotIrradiance)
    hourlyAvgIrradiance = calculateAverageHourlyIrradiance(unpivotIrradiance)
    dailyIrradiance = calculateDailyRadiation(unpivotIrradiance)
    monthlyIrradiance = calculateMonthlyRadiation(dailyIrradiance)
    
    # Guardar archivos con sufijo dinámico
    saveDataFiles(outputPath, {
        'unpivotIrradiance': unpivotIrradiance,
        'hourlyIrradiance': hourlyIrradiance,
        'hourlyAverageIrradiance': hourlyAvgIrradiance,
        'dailyRadiation': dailyIrradiance,
        'monthlyRadiation': monthlyIrradiance
    })
    
    return {
        'unpivot': unpivotIrradiance,
        'hourly': hourlyIrradiance,
        'hourlyAverage': hourlyAvgIrradiance,
        'daily': dailyIrradiance,
        'monthly': monthlyIrradiance
    }


# ============================================================================
# SECCIÓN 3: CALCULAR IRRADIANCIA INCLINADA (GTI)
# ============================================================================

def calculateGTI(irradiance: pd.DataFrame, azimut: pd.DataFrame, 
                 latitude: float, panelTilt: float = None, 
                 panelAzimut: float = 180) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Calcula la irradiancia global inclinada (GTI) optimizando ángulo de inclinación.
    
    Args:
        irradiance: DataFrame con radiaciones directa/difusa/global
        azimut: DataFrame con ángulo de azimut solar
        latitude: Latitud del sitio
        panelTilt: Inclinación del panel (default: latitud + 23.5)
        panelAzimut: Azimut del panel (default: 180 - sur)
        
    Returns:
        Tupla (DataFrame con irradiancia inclinada, diccionario con GTI anual por ángulo)
    """
    print("\n" + "="*80)
    print("SECCIÓN 3: Calculando GTI (Irradiancia Global Inclinada)")
    print("="*80)

    # Unir datos base (sin modificar en el loop)
    GTIBase = pd.merge(irradiance, azimut, on=['Month', 'Day', 'Hour'], how='inner')
    GTIBase = GTIBase[['Month', 'Day', 'Hour', 'Solar Zenith Angle', 'Azimut', 
                    'Surface Albedo', 'DNI', 'DHI', 'GHI']]

    SZARad = np.radians(GTIBase['Solar Zenith Angle'])
    azimutRad = np.radians(GTIBase['Azimut'])
    azimutArrayRad = np.radians(panelAzimut)

    #----------------------------------------------------------------------------------
    #                           INCLINACIÓN = LATITUD + 23.5°
    #----------------------------------------------------------------------------------

    GTILat = GTIBase.copy()
    panelTilt = latitude + 23.5    

    tiltRad = np.radians(panelTilt) # Convertir a radianes

    AOIRad = np.arccos(
        np.cos(SZARad) * np.cos(tiltRad) +
        np.sin(SZARad) * np.sin(tiltRad) * np.cos(azimutRad - azimutArrayRad)
    )
    GTILat['AOI'] = np.degrees(AOIRad).clip(upper=90)
    AOIRad = np.radians(GTILat['AOI'])

    GTILat['Gbi'] = GTILat['DNI'] * np.cos(AOIRad)
    GTILat['Gdi'] = GTILat['DHI'] * ((1 + np.cos(tiltRad)) / 2)
    GTILat['Gri'] = GTILat['GHI'] * GTILat['Surface Albedo'] * ((1 - np.cos(tiltRad)) / 2)
    GTILat['GTI'] = GTILat['Gbi'] + GTILat['Gdi'] + GTILat['Gri']

    #----------------------------------------------------------------------------------
    #                           OPTIMIZACIÓN DE LA INCLINACIÓN
    #----------------------------------------------------------------------------------
    
    HTIRangeList = []
    tiltRange = range(0, 91) # Rango de inclinación para optimización (23° a 90°)

    # Calcular GTI para cada ángulo y guardar radiación anual
    for panelTilt in tiltRange:
        GTI = GTIBase.copy()  # ← Copia para no sobrescribir
        
        # Convertir a radianes
        tiltRad = np.radians(panelTilt)
        
        # Calcular AOI
        AOIRad = np.arccos(
            np.cos(SZARad) * np.cos(tiltRad) +
            np.sin(SZARad) * np.sin(tiltRad) * np.cos(azimutRad - azimutArrayRad)
        )
        GTI['AOI'] = np.degrees(AOIRad).clip(upper=90)
        AOIRad = np.radians(GTI['AOI'])
        
        # Componentes de irradiancia
        GTI['Gbi'] = GTI['DNI'] * np.cos(AOIRad)
        GTI['Gdi'] = GTI['DHI'] * ((1 + np.cos(tiltRad)) / 2)
        GTI['Gri'] = GTI['GHI'] * GTI['Surface Albedo'] * ((1 - np.cos(tiltRad)) / 2)
        
        # GTI total
        GTI['GTI'] = GTI['Gbi'] + GTI['Gdi'] + GTI['Gri']
        
        # Radiación anual para este ángulo
        annualGTI = GTI['GTI'].sum()
        HTIRangeList.append({'Tilt': panelTilt, 'HTI': annualGTI})

    # Convertir lista a DataFrame
    HTIRangeDF = pd.DataFrame(HTIRangeList)

    # Encontrar la inclinación óptima (máxima radiación anual)
    optimalIdx = HTIRangeDF['HTI'].idxmax()
    optimalTilt = HTIRangeDF.loc[optimalIdx, 'Tilt']
    maxAnnualGTI = HTIRangeDF.loc[optimalIdx, 'HTI']

    print(f"\nInclinación óptima encontrada: {optimalTilt}°")
    print(f"GTI anual máximo: {maxAnnualGTI:.2f} Wh/m²-año")

    # Recalcular GTI con el ángulo óptimo
    GTIOpt = GTIBase.copy()
    panelTilt = optimalTilt

    tiltRad = np.radians(panelTilt) # Convertir a radianes

    AOIRad = np.arccos(
        np.cos(SZARad) * np.cos(tiltRad) +
        np.sin(SZARad) * np.sin(tiltRad) * np.cos(azimutRad - azimutArrayRad)
    )
    GTIOpt['AOI'] = np.degrees(AOIRad).clip(upper=90)
    AOIRad = np.radians(GTIOpt['AOI'])

    GTIOpt['Gbi'] = GTIOpt['DNI'] * np.cos(AOIRad)
    GTIOpt['Gdi'] = GTIOpt['DHI'] * ((1 + np.cos(tiltRad)) / 2)
    GTIOpt['Gri'] = GTIOpt['GHI'] * GTIOpt['Surface Albedo'] * ((1 - np.cos(tiltRad)) / 2)
    GTIOpt['GTI'] = GTIOpt['Gbi'] + GTIOpt['Gdi'] + GTIOpt['Gri']

    # Estadísticas finales
    print(f"GTI promedio: {GTIOpt['GTI'].mean():.2f} Wh/m²-año")
    print(f"GTI máximo: {GTIOpt['GTI'].max():.2f} Wh/m²-año")
    
    return GTILat, GTIOpt, HTIRangeDF


# ============================================================================
# PROGRAMA PRINCIPAL
# ============================================================================

def main():
    """Ejecuta el pipeline completo de cálculo de GTI."""
    
    print("\n")
    print("╔" + "="*78 + "╗")
    print("║" + " "*78 + "║")
    print("║" + "  GTI Calculator - Cálculo de Irradiancia Global Inclinada".center(78) + "║")
    print("║" + " "*78 + "║")
    print("╚" + "="*78 + "╝")
    
    # Configuración de rutas
    path = os.path.dirname(__file__)
    dataPath = os.path.join(path, 'data')
    resultsPath = os.path.join(path, 'results')
    
    TMYpath = os.path.join(dataPath, '639946_19.45_-99.14_tmy-2024.csv')
    solarAnglesPath = os.path.join(dataPath, 'SunEarthTools_AnnualSunPath_2025_1772847943550.csv')
    
    # ========== SECCIÓN 1: Cargar irradiancia ==========
    irradiance, latitude, longitude = loadTMYdata(TMYpath)

    GHIPath = os.path.join(resultsPath, 'GHI')
    saveData(irradiance, os.path.join(GHIPath, 'irradiance.csv'))
    

    saveIrradianceData(irradiance, ['DNI', 'DHI', 'GHI'], GHIPath)
    
    # ========== SECCIÓN 2: Cargar ángulos solares ==========
    angles = loadSolarAngles(solarAnglesPath)
    azimut, elevation = separateAngles(path, angles)
    
    # ========== SECCIÓN 3: Calcular GTI ==========
    irradianceLat, irradianceOpt, HTIRangeDF = calculateGTI(irradiance, azimut, latitude)

    GTIPath = os.path.join(resultsPath, 'GTI')
    GTIOptPath = os.path.join(resultsPath, 'GTI (opt)')

    saveData(irradianceLat, os.path.join(GTIPath, 'irradiance.csv'))
    saveData(irradianceOpt, os.path.join(GTIOptPath, 'irradiance.csv'))
    saveData(HTIRangeDF, os.path.join(resultsPath, 'tilt-HTI.csv'))

    saveIrradianceData(irradianceLat, ['Gbi', 'Gdi', 'Gri', 'GTI'], GTIPath)
    saveIrradianceData(irradianceOpt, ['Gbi', 'Gdi', 'Gri', 'GTI'], GTIOptPath)
    
    print("\n" + "="*80)
    print("✓ Pipeline completado exitosamente")
    print("="*80 + "\n")
    
    return {
        'irradiance': irradiance,
        'tiltIrradiance': irradianceLat,
        'tiltIrradianceOpt': irradianceOpt,
        'HTIRangeDF': HTIRangeDF,
        'latitude': latitude,
        'longitude': longitude
    }


if __name__ == "__main__":
    results = main()
