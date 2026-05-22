import os
import pandas as pd
import plotly.express as px
from typing import Tuple, List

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

# Mapeo de tipos de línea por irradiancia
lineStyleMap = {
    'GHI': 'solid',        # Línea continua
    'GTI_Lat': 'dash',     # Línea discontinua
    'GTI_Opt': 'dot'       # Línea punteada
}

# ============================================================================
#                                   FUNCIONES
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

def loadAndProcessData(folderPath: str, fileName: str, indexCols: str | List[str]) -> pd.DataFrame:
    '''Carga un CSV y lo transforma a formato pivote.
    
    Args:
        folderPath: Ruta del resultado
        fileName: Nombre del archivo CSV
        indexCols: Columna(s) a usar como índice en el pivot
        
    Returns:
        DataFrame procesado
    '''
    filePath = os.path.join(folderPath, fileName)
    df = pd.read_csv(filePath)
    df = df.pivot(index=indexCols, columns='Component', values='Irradiance')
    df = df.reset_index()
    return df

def mergeMultipleDataFrames(dfs: List[Tuple[pd.DataFrame, str]], 
                            onCols: str | List[str], 
                            dfNames: List[str]) -> pd.DataFrame:
    '''Fusiona múltiples DataFrames con sufijo solo para GTI_Opt.
    
    Args:
        dfs: Lista de DataFrames a fusionar
        onCols: Columna(s) para hacer el merge
        dfNames: Nombres de los DataFrames (ej: ['GHI', 'GTI_Lat', 'GTI_Opt'])
        
    Returns:
        DataFrame fusionado
    '''
    result = dfs[0]
    for i, df in enumerate(dfs[1:], 1):
        suffix = ('', '') if i == 1 else ('', '_Opt')
        result = pd.merge(result, df, on=onCols, how='inner', suffixes=suffix)
    return result

def applyLineStyles(fig: object, df: pd.DataFrame, colorColumn: str) -> object:
    '''Aplica diferentes tipos de línea según el componente (GHI, GTI_Lat, GTI_Opt).
    
    Args:
        fig: Figura de Plotly
        df: DataFrame con los datos
        colorColumn: Nombre de la columna usada para el color
        
    Returns:
        Figura con estilos de línea aplicados
    '''
    uniqueComponents = df[colorColumn].unique()
    
    for trace in fig.data:
        componentName = trace.name
        # Determinar el tipo de irradiancia base (antes de sufijos)
        for irradianceType, lineStyle in lineStyleMap.items():
            if irradianceType in componentName:
                fig.update_traces(
                    line_dash=lineStyle,
                    selector=dict(name=componentName)
                )
                break
    
    return fig

def plotIrradiance(graphicsPath: str, hourlyAvg: pd.DataFrame) -> None:
    '''Crea gráficas de irradiancia horaria con estilos de línea diferenciados.'''
    
    print('\n' + '='*80)
    print('CREANDO GRÁFICAS: Irradiancia promedio horaria')
    print('='*80)

    filePath = os.path.join(graphicsPath, 'hourlyAvg.png')
    
    fig = createLinePlot(hourlyAvg, 'Hour', 'Irradiance', 'Component', 'Hora del día', 'W/m²')
    fig = applyLineStyles(fig, hourlyAvg, 'Component')
    savePlot(fig, filePath)

def plotMonthlyIrradiance(graphicsPath: str, monthly: pd.DataFrame) -> None:
    '''Crea gráficas de irradiancia mensual con estilos de línea diferenciados.'''
    
    print('\n' + '='*80)
    print('CREANDO GRÁFICAS: Irradiancia promedio mensual')
    print('='*80)

    filePath = os.path.join(graphicsPath, 'monthlyAvg.png')
    
    monthly['Irradiance'] = monthly['Irradiance']/1000

    fig = createLinePlot(monthly, 'MonthName', 'Irradiance', 'Component', 'Mes', 'Wh/m²-día')
    fig = applyLineStyles(fig, monthly, 'Component')
    savePlot(fig, filePath)

# ============================================================================
# PROGRAMA PRINCIPAL
# ============================================================================

def main():

    path = os.path.dirname(__file__)
    resultsPath = os.path.join(path, 'results')
    graphicsFolderPath = os.path.join(path, 'graphics')
    
    # ===== PROCESAR IRRADIANCIA HORARIA =====
    print('\n' + '='*80)
    print('PROCESANDO: Irradiancia Horaria Promedio')
    print('='*80)
    
    foldersToProcess = ['GHI', 'GTI', 'GTI (opt)']
    dfNames = ['GHI', 'GTI_Lat', 'GTI_Opt']
    
    hourlyData = [
        loadAndProcessData(os.path.join(resultsPath, folder), 
                          'hourlyAverageIrradiance.csv', 'Hour')
        for folder in foldersToProcess
    ]
    
    hourlyMerged = mergeMultipleDataFrames(hourlyData, 'Hour', dfNames)
    hourlyMerged = hourlyMerged.melt(id_vars=['Hour'], var_name='Component', value_name='Irradiance')
    
    plotIrradiance(graphicsFolderPath, hourlyMerged)
    
    # ===== PROCESAR RADIACIÓN MENSUAL =====
    print('\n' + '='*80)
    print('PROCESANDO: Radiación Mensual')
    print('='*80)
    
    monthlyData = [
        loadAndProcessData(os.path.join(resultsPath, folder), 
                          'monthlyRadiation.csv', ['Month', 'MonthName'])
        for folder in foldersToProcess
    ]
    
    monthlyMerged = mergeMultipleDataFrames(monthlyData, ['Month', 'MonthName'], dfNames)
    monthlyMerged = monthlyMerged.melt(id_vars=['Month', 'MonthName'], 
                                       var_name='Component', value_name='Irradiance')
    
    saveData(monthlyMerged, os.path.join(resultsPath, 'monthlyRadiation.csv'))

    plotMonthlyIrradiance(graphicsFolderPath, monthlyMerged)
    
    print('\n' + '='*80)
    print('✓ Procesamiento completado')
    print('='*80)

if __name__ == '__main__':
    results = main()