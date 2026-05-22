'''
Plot Results - Generador de Gráficas desde Datos Guardados
Lee los datos ya calculados en la carpeta 'results' y crea las gráficas
sin necesidad de recalcular todo el pipeline
'''

import os
import pandas as pd
import plotly.express as px
from typing import Tuple

# ============================================================================
# CONSTANTES Y CONFIGURACIÓN
# ============================================================================

plotConfig = {
    'showline': True,
    'linewidth': 0.5,
    'linecolor': 'Gray',
    'mirror': True,
    'gridwidth': 0.5,
    'gridcolor': 'Gray'
}

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================
    
def savePlot(fig, filePath: str) -> bool:
    '''Guarda figura Plotly solo si el archivo no existe.
    
    Args:
        fig: Figura de Plotly
        filePath: Ruta del archivo PNG
        
    Returns:
        True si se guardó, False si ya existe
    '''
    if not os.path.exists(filePath):
        fig.write_image(filePath)
        print(f'✓ Gráfica creada: {filePath}')
        return True
    else:
        print(f'⊘ Gráfica ya existe: {filePath}')
        return False


def createLinePlot(df: pd.DataFrame, x: str, y: str, color: str,
                     xTitle: str, yTitle: str) -> object:
    '''Crea gráfica de líneas con formato estandarizado.'''
    fig = px.line(df, x=x, y=y, color=color)
    
    fig.update_xaxes(
        title=xTitle,
        showgrid=True,
        **{k: v for k, v in plotConfig.items() if k != 'gridwidth'}
    )
    fig.update_yaxes(
        title=yTitle,
        showgrid=True,
        **{k: v for k, v in plotConfig.items() if k != 'gridwidth'}
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(255, 255, 255, 1)',
        paper_bgcolor='rgba(255, 255, 255, 1)',
        hovermode='x unified',
        legend_title=None
    )
    
    return fig


def createLinePlotWithValues(df: pd.DataFrame, x: str, y: str, color: str,
                                yTitle: str = None) -> object:
    '''Crea gráfica de barras con etiquetas de valores.'''
    fig = px.line(df, x=x, y=y, color=color, text=y)
    
    fig.update_traces(
        texttemplate='%{y:.2f}',
        textposition='bottom center',
        textfont=dict(size=11, color='black')
    )
    
    fig.update_xaxes(
        title=None,
        showgrid=False,
        **plotConfig
    )
    
    fig.update_yaxes(
        title=yTitle or 'Valor',
        showline=False,
        showgrid=False,
        showticklabels=False,
        ticks=''
    )
    
    fig.update_layout(
        legend_title=None,
        plot_bgcolor='rgba(255, 255, 255, 1)',
        paper_bgcolor='rgba(255, 255, 255, 1)',
        hovermode='x unified',
    )
    
    return fig


# ============================================================================
# FUNCIONES DE CARGA DE DATOS
# ============================================================================

def loadHourlyIrradiance(folderPath: str) -> pd.DataFrame:
    '''Carga datos de irradiancia horaria.'''

    filePath = os.path.join(folderPath, 'hourlyIrradiance.csv')
    
    if not os.path.exists(filePath):
            raise FileNotFoundError(f'Archivo no encontrado: {filePath}')
    
    df = pd.read_csv(filePath)

    df = df.pivot(
        index=['MonthName', 'Hour'], 
        columns='Component', 
        values='Irradiance')
    
    df = df.reset_index()    

    return df

def loadHourlyAverageIrradiance(folderPath: str) -> pd.DataFrame:
    '''Carga datos de irradiancia horaria.'''

    filePath = os.path.join(folderPath, 'hourlyAverageIrradiance.csv')
    
    if not os.path.exists(filePath):
            raise FileNotFoundError(f'Archivo no encontrado: {filePath}')
    
    return pd.read_csv(filePath)

def loadDailyRadiation(folderPath: str) -> pd.DataFrame:
    '''Carga datos de radiación diaria.'''
    filePath = os.path.join(folderPath, 'dailyRadiation.csv')
    
    if not os.path.exists(filePath):
        raise FileNotFoundError(f'Archivo no encontrado: {filePath}')
    
    return pd.read_csv(filePath)

def loadMonthlyRadiation(folderPath: str) -> pd.DataFrame:
    '''Carga datos de radiación mensual.'''
    filePath = os.path.join(folderPath, 'monthlyRadiation.csv')
    
    if not os.path.exists(filePath):
        raise FileNotFoundError(f'Archivo no encontrado: {filePath}')
    
    return pd.read_csv(filePath)

# ============================================================================
# SECCIÓN 1: GRÁFICAS
# ============================================================================

def plotHourlyIrradiance(graphicsPath: str, hourly: pd.DataFrame, components: list) -> None:
    '''Crea gráficas de irradiancia horaria.'''
    
    irradianceTypes = [
        (components[0], os.path.join(graphicsPath, components[0]+'.svg')),
        (components[1], os.path.join(graphicsPath, components[1]+'.svg')),
        (components[2], os.path.join(graphicsPath, components[2]+'.svg'))
    ]
    if len(components) > 3:
        irradianceTypes.append((components[3], os.path.join(graphicsPath, components[3]+'.svg')))
    
    for irrType, filePath in irradianceTypes:
        fig = createLinePlot(hourly, 'Hour', irrType, 'MonthName', 'Hora del día', 'W/m²')
        savePlot(fig, filePath)

def plotHourlyAverageIrradiance(graphicsPath: str, hourlyAvg: pd.DataFrame) -> None:
    '''Crea gráficas de irradiancia horaria.'''

    filePath = os.path.join(graphicsPath, 'hourlyAvg.svg')
    
    fig = createLinePlot(hourlyAvg, 'Hour', 'Irradiance', 'Component', 'Hora del día', 'W/m²')
    savePlot(fig, filePath)

def plotDailyRadiation(graphicsPath: str, daily: pd.DataFrame) -> None:
    '''Crea gráfica de radiación diaria.'''
    
    filePath = os.path.join(graphicsPath, 'daily.svg')
    
    # Transformar a formato largo y convertir a kWh/m²
    daily['Irradiance'] = daily['Irradiance'] / 1000
    
    fig = createLinePlot(daily, 'Date', 'Irradiance', 'Component',None, 'kWh/m²-día')
    
    savePlot(fig, filePath)

def plotMonthlyRadiation(graphicsPath: str, monthly: pd.DataFrame) -> None:
    '''Crea gráfica de radiación mensual con etiquetas.'''
    
    filePath = os.path.join(graphicsPath, 'monthly.svg')
    
    # Transformar a formato largo y convertir a kWh/m²
    monthly['Irradiance'] = monthly['Irradiance'] / 1000
    
    fig = createLinePlotWithValues(monthly, 'MonthName', 'Irradiance', 'Component', 'kWh/m²-día')
    
    savePlot(fig, filePath)

def plotTiltHTI(filePath: str, graphicsPath: str) -> None:
    '''Cargar datos de la optimización.'''
    filePath = os.path.join(filePath, 'tilt-HTI.csv')
    
    if not os.path.exists(filePath):
        raise FileNotFoundError(f'Archivo no encontrado: {filePath}')
    
    df = pd.read_csv(filePath)
    
    '''Crea gráfica de inclinación Vs radiación anual.'''
    
    graphicPath = os.path.join(graphicsPath, 'tiltVsHTI.svg')
    
    # Transformar a formato largo y convertir a kWh/m²
    df['HTI'] = df['HTI'] / 1000
    
    fig = createLinePlot(df, 'Tilt', 'HTI', None, 'Ángulo de inclinación (°)', 'kWh/m²-año')
    
    savePlot(fig, graphicPath)


# ============================================================================
# PROGRAMA PRINCIPAL
# ============================================================================

def main():
    '''Ejecuta la generación de todas las gráficas.'''
    
    print('\n')
    print('╔' + '='*78 + '╗')
    print('║' + ' '*78 + '║')
    print('║' + '  Plot Results - Generador de Gráficas'.center(78) + '║')
    print('║' + '  (Lee datos de "results" y crea gráficas)'.center(78) + '║')
    print('║' + ' '*78 + '║')
    print('╚' + '='*78 + '╝')
    
    # Configuración de rutas
    path = os.path.dirname(__file__)
    resultsPath = os.path.join(path, 'results')
    graphicsFolderPath = os.path.join(path, 'graphics') 
    
    folderNames = ['GHI', 'GTI', 'GTI (opt)']

    for folder in folderNames:
        print('\n' + '='*80)
        print(f'CREANDO GRÁFICAS DE: {folder}')
        print('='*80)

        folderPath = os.path.join(resultsPath, folder)
        graphicsPath = os.path.join(graphicsFolderPath, folder)    

        if folder == 'GHI':
            components = ['DNI', 'DHI', 'GHI']
        else:
            components = ['Gbi', 'Gri', 'Gdi', 'GTI']
        
        hourly = loadHourlyIrradiance(folderPath)
        plotHourlyIrradiance(graphicsPath, hourly, components)

        hourlyAvg = loadHourlyAverageIrradiance(folderPath)
        plotHourlyAverageIrradiance(graphicsPath, hourlyAvg)

        daily = loadDailyRadiation(folderPath)
        plotDailyRadiation(graphicsPath, daily)

        monthly = loadMonthlyRadiation(folderPath)
        plotMonthlyRadiation(graphicsPath, monthly)

    plotTiltHTI(resultsPath, graphicsFolderPath)

if __name__ == '__main__':
    results = main()
