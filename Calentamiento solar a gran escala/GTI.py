import os
import pandas as pd
import numpy as np
import plotly.express as px

# ============================================================================
# SECCIÓN 0: FUNCIONES
# ============================================================================

def makePlot(df, x, y, legend, legen_title,  xtitle, ytitle, outfile, kind="line", xGrid=True):
    if kind == "line":
        fig = px.line(df, x=x, y=y, color=legend)
    elif kind == "bar":
        fig = px.bar(df, x=x, y=y, color=legend)
    fig.update_xaxes(title=xtitle, showline=True, linewidth=0.5, linecolor='Gray', mirror=True, showgrid=xGrid, gridwidth=0.5, gridcolor='Gray')
    fig.update_yaxes(title=ytitle, showline=True, linewidth=0.5, linecolor='Gray', mirror=True, showgrid=True, gridwidth=0.5, gridcolor='Gray')
    fig.update_layout(
        title={'x': 0.5, 'y':0.9 , 'xanchor': 'center'},
        legend_title=legen_title,
        plot_bgcolor='rgba(255, 255, 255, 1)',
        paper_bgcolor='rgba(255, 255, 255, 1)')

    fig.write_image(outfile)

months = pd.DataFrame({
    'Month': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
    'MonthName': ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'],
    'MonthDays': [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
})

# ============================================================================
# SECCIÓN 1: CARGAR DATOS TMY (Radiación Solar Horaria)
# ============================================================================

# Obtener el directorio raíz del proyecto
path = os.path.dirname(__file__)
dataPath = os.path.join(path, 'data')

# Definir rutas de los archivos de datos
tmyPath = os.path.join(dataPath, '639946_19.45_-99.14_tmy-2024.csv')
azimutPath = os.path.join(dataPath, 'SunEarthTools_AnnualSunPath_2025_1772847943550.csv')

# Leer archivo CSV con datos TMY (Typical Meteorological Year)
df = pd.read_csv(tmyPath)

# Extraer latitud y longitud del archivo de datos
latitude = float(df.iloc[0, 5])
longitude = float(df.iloc[0,6])

# Usar la segunda fila como encabezados (headers) y eliminar filas de metadatos
df.columns = df.iloc[1]
df = df.iloc[2:]  # Eliminar primeras dos filas de información
df = df.dropna(axis=1, how='all')  # Eliminar columnas completamente vacías

# Obtener lista de todos los encabezados
headers = df.columns.tolist()
timeHeaders = headers[0:5]  # Primeras 5 columnas contienen información de fecha/hora

# Convertir datos a tipos numéricos apropiados
for header in headers:
    if header in timeHeaders:
        # Columnas de tiempo se convierten a enteros
        df[header] = df[header].astype(int)
    else:
        # Datos de irradiancia se convierten a decimales
        df[header] = df[header].astype(float)

# Guardar datos de irradiancia procesados
irradiance = df
irradiancePath = os.path.join(path, r'results/irradianceData.csv')
if not os.path.exists(irradiancePath):
    irradiance.to_csv(irradiancePath, index=False)
    print(f"✓ Guardado: {irradiancePath}")
else:
    print(f"⊘ Archivo ya existe: {irradiancePath}")

hourlyIrradiance = df.groupby(['Hour', 'Month'])[['DNI', 'DHI', 'GHI']].mean().reset_index()  # Promedio de irradiancia por hora
hourlyIrradiance = hourlyIrradiance.merge(months, left_on='Month', right_on='Month')  # Agregar nombres de meses
hourlyIrradiance = hourlyIrradiance[['MonthName', 'Month', 'Hour', 'DNI', 'DHI', 'GHI']]  # Reorganizar columnas
hourlyPath = os.path.join(path, r'results/hourlyIrradianceData.csv')
if not os.path.exists(hourlyPath):
    hourlyIrradiance.to_csv(hourlyPath, index=False)
    print(f"✓ Guardado: {hourlyPath}")
else:
    print(f"⊘ Archivo ya existe: {hourlyPath}")

# Crear gráficas de irradiancia horaria
dniPath = os.path.join(path, r'graphics/DNI.png')
if not os.path.exists(dniPath):
    makePlot(
        df = hourlyIrradiance, 
        x = "Hour", 
        y = "DNI", 
        legend = "MonthName", 
        legen_title = None,  
        xtitle = "Hora del día", 
        ytitle = "W/m²", 
        outfile = dniPath, 
        kind="line", 
        xGrid=True
    )
    print(f"✓ Gráfica creada: {dniPath}")
else:
    print(f"⊘ Gráfica ya existe: {dniPath}")

dhiPath = os.path.join(path, r'graphics/DHI.png')
if not os.path.exists(dhiPath):
    makePlot(
        df = hourlyIrradiance, 
        x = "Hour", 
        y = "DHI", 
        legend = "MonthName", 
        legen_title = None,    
        xtitle = "Hora del día", 
        ytitle = "W/m²", 
        outfile = dhiPath, 
        kind="line", 
        xGrid=True
    )
    print(f"✓ Gráfica creada: {dhiPath}")
else:
    print(f"⊘ Gráfica ya existe: {dhiPath}")

ghiPath = os.path.join(path, r'graphics/GHI.png')
if not os.path.exists(ghiPath):
    makePlot(
        df = hourlyIrradiance, 
        x = "Hour", 
        y = "GHI", 
        legend = "MonthName", 
        legen_title = None,  
        xtitle = "Hora del día", 
        ytitle = "W/m²", 
        outfile = ghiPath, 
        kind="line", 
        xGrid=True
    )
    print(f"✓ Gráfica creada: {ghiPath}")
else:
    print(f"⊘ Gráfica ya existe: {ghiPath}")

dailyRadiation = df.groupby(['Month', 'Day'])[['DNI', 'DHI', 'GHI']].sum().reset_index()  # Promedio de irradiancia por hora

dailyRadiation['Date'] = pd.to_datetime({'year': 2024,'month': dailyRadiation['Month'],'day': dailyRadiation['Day']})
dailyRadiation['Date'] = dailyRadiation['Date'].dt.strftime('%d-%b') # Formatear fecha como "día-mes" (ejemplo: "01-Jan")
dailyRadiation['Date'] = dailyRadiation['Date'].str.replace('Jan', 'Ene')  # Reemplazar abreviatura de mes
dailyRadiation['Date'] = dailyRadiation['Date'].str.replace('Dec', 'Dic')  # Reemplazar abreviatura de mes
dailyRadiation = dailyRadiation[['Date', 'Month', 'Day', 'DNI', 'DHI', 'GHI']]  # Reorganizar columnas

dailyDataPath = os.path.join(path, r'results/dailyRadiationData.csv')
if not os.path.exists(dailyDataPath):
    dailyRadiation.to_csv(dailyDataPath, index=False)
    print(f"✓ Guardado: {dailyDataPath}")
else:
    print(f"⊘ Archivo ya existe: {dailyDataPath}")

monthlyRadiation = dailyRadiation.groupby(['Month'])[['DNI', 'DHI', 'GHI']].mean().reset_index()  # Promedio de irradiancia por hora
monthlyRadiation = monthlyRadiation.merge(months, left_on='Month', right_on='Month')  # Agregar nombres de meses
monthlyRadiation = monthlyRadiation[['MonthName', 'Month', 'DNI', 'DHI', 'GHI']]  # Reorganizar columnas

monthlyDataPath = os.path.join(path, r'results/monthlyRadiationData.csv')
if not os.path.exists(monthlyDataPath):
    monthlyRadiation.to_csv(monthlyDataPath, index=False)
    print(f"✓ Guardado: {monthlyDataPath}")
else:
    print(f"⊘ Archivo ya existe: {monthlyDataPath}")


dailyRadiation = dailyRadiation.melt(
    id_vars=['Date', 'Month', 'Day'], 
    var_name= 'Component', 
    value_name='Irradiance')

monthlyRadiation = monthlyRadiation.melt(
    id_vars=['MonthName', 'Month'], 
    var_name= 'Component', 
    value_name='Irradiance')

dailyRadiation['Irradiance'] = dailyRadiation['Irradiance']/1000 # Convertir radiación de Wh/m2 a kWh/mw
monthlyRadiation['Irradiance'] = monthlyRadiation['Irradiance']/1000 # Convertir radiación de Wh/m2 a kWh/mw

# Gráfica de radiación diaria
dailyGrapPath = os.path.join(path, r'graphics/dailyRadiation.png')
if not os.path.exists(dailyGrapPath):
    makePlot(
        df = dailyRadiation, 
        x = "Date", 
        y = "Irradiance", 
        legend = "Component", 
        legen_title = None,  
        xtitle = None, 
        ytitle = "kWh/m²-día", 
        outfile = dailyGrapPath, 
        kind="line", 
        xGrid=True
    )
    print(f"✓ Gráfica creada: {dailyGrapPath}")
else:
    print(f"⊘ Gráfica ya existe: {dailyGrapPath}")

# ============================================================================
# GRÁFICA: Radiación Mensual con etiquetas de datos
# ============================================================================

# Crear gráfica de barras con Plotly
fig = px.line(
    monthlyRadiation, 
    x="MonthName", 
    y="Irradiance", 
    color="Component", 
    text="Irradiance"  # Agregar textos en las barras
)

# Formatear los textos de las barras a dos decimales
fig.update_traces(
    texttemplate="%{y:.2f}",  # Formato con dos decimales
    textposition="bottom center"  # Posición del texto fuera de las barras
)

# Configurar ejes
fig.update_xaxes(title=None, showline=True, linewidth=0.5, linecolor='Gray', mirror=True, showgrid=False, gridwidth=0.5, gridcolor='Gray')
fig.update_yaxes(title="kWh/m²-día", showline=False, showgrid=False, showticklabels=False, ticks='')  # Mostrar título pero ocultar línea, gridlines y etiquetas

# Configurar diseño
fig.update_layout(
    title={'x': 0.5, 'y': 0.9, 'xanchor': 'center'},
    legend_title=None,
    plot_bgcolor='rgba(255, 255, 255, 1)',
    paper_bgcolor='rgba(255, 255, 255, 1)'
)

# Guardar imagen
monthlyGrapPath = os.path.join(path, r'graphics/monthlyRadiation.png')
if not os.path.exists(monthlyGrapPath):
    fig.write_image(monthlyGrapPath)
    print(f"✓ Gráfica creada: {monthlyGrapPath}")
else:
    print(f"⊘ Gráfica ya existe: {monthlyGrapPath}")

# ============================================================================
# SECCIÓN 2: CARGAR Y PROCESAR DATOS DE AZIMUT Y ELEVACIÓN SOLAR
# ============================================================================

# Leer archivo CSV con datos de azimut y elevación solar (separado por punto y coma)
df = pd.read_csv(azimutPath, delimiter=';')

# Eliminar última fila (contiene información de pie de página)
df = df.iloc[:-1]

# Renombrar primera columna como 'Date'
df.columns.values[0] = 'Date'

# Convertir columna Date a formato datetime
df['Date'] = pd.to_datetime(df['Date'], format='%Y-%m-%d')

# Extraer componentes de fecha en columnas separadas
df['Year'] = df['Date'].dt.year
df['Month'] = df['Date'].dt.month
df['Day'] = df['Date'].dt.day

# Reemplazar valores faltantes ('--') con ceros
df = df.replace('--', 0)
df = df.dropna(axis=1, how='all')  # Eliminar columnas completamente vacías

# Obtener lista de encabezados
headers = df.columns.tolist()
timeHeaders = ['Date', 'Year', 'Month', 'Day']  # Columnas de tiempo

# Convertir todas las columnas a tipo float excepto la columna Date
for header in headers:
    if header not in timeHeaders:
        df[header] = df[header].astype(float)

# Transformar datos de formato ancho a formato largo (unpivot)
# Esto convierte cada hora en una fila separada
df = df.melt(
    id_vars=['Date', 'Year', 'Month', 'Day'], 
    var_name= 'Columns', 
    value_name='Value')

# ============================================================================
# SECCIÓN 3: EXTRAER Y PROCESAR ÁNGULOS Y HORAS
# ============================================================================

# Extraer tipo de ángulo (A = Azimut, E = Elevación) de la columna 'Columns'
df['Angles'] = df['Columns'].str.split(' ').str[0]

# Extraer hora del día de la columna 'Columns'
df['Hour'] = df['Columns'].str.split(' ').str[1]

# Eliminar columna original que ya no es necesaria
df = df[['Date', 'Year', 'Month', 'Day', 'Hour', 'Angles', 'Value']]

# Reemplazar abreviaturas con nombres completos
df['Angles'] = df['Angles'].str.replace('E', 'Elevation')
df['Angles'] = df['Angles'].str.replace('A', 'Azimut')

# Limpiar formato de hora (eliminar :00:00) y convertir a enteros
df['Hour'] = df['Hour'].str.replace(':00:00', '')
df['Hour'] = df['Hour'].astype(int)

# ============================================================================
# SECCIÓN 4: SEPARAR DATOS POR TIPO DE ÁNGULO Y GUARDAR
# ============================================================================

# Separar datos en dos dataframes: uno para Azimut y otro para Elevación
azimut = df[df['Angles'] == 'Azimut']
elevation = df[df['Angles'] == 'Elevation']

azimut = azimut.rename(columns={'Value': 'Azimut'})
elevation = elevation.rename(columns={'Value': 'Elevation'})

# Eliminar la columna 'Angles' que ya no es necesaria
azimut = azimut.drop(columns=['Angles'])
elevation = elevation.drop(columns=['Angles'])

# Guardar archivos CSV procesados en carpeta de resultados
azimutPath = os.path.join(path, r'results/azimutData.csv')
if not os.path.exists(azimutPath):
    azimut.to_csv(azimutPath, index=False)
    print(f"✓ Guardado: {azimutPath}")
else:
    print(f"⊘ Archivo ya existe: {azimutPath}")

elevationPath = os.path.join(path, r'results/elevationData.csv')
if not os.path.exists(elevationPath):
    elevation.to_csv(elevationPath, index=False)
    print(f"✓ Guardado: {elevationPath}")
else:
    print(f"⊘ Archivo ya existe: {elevationPath}")

# ============================================================================
# SECCIÓN 5: UNIR AZIMUT A DATOS DE IRRANDIANCIA Y CALCULAR GTI
# ============================================================================

tiltIedIrradiance = pd.merge(irradiance, azimut, on=['Month', 'Day', 'Hour'], how='inner')
tiltIedIrradiance = tiltIedIrradiance[['Month', 'Day', 'Hour', 'Solar Zenith Angle', 'Azimut', 'Surface Albedo', 'DNI', 'DHI', 'GHI']]

tiltArray = latitude + 23.5  # Inclinación del panel (tilt) igual a latitud + 23.5 grados
azimutArray = 180  # Azimut del panel orientado hacia el sur

# Calcular AOI (Angle of Incidence)
# Fórmula: acos(cos(SZA)*cos(40) + sin(SZA)*sin(40)*cos(Azimut-180))
# Convertir ángulos de grados a radianes
SZARad = np.radians(tiltIedIrradiance['Solar Zenith Angle'])
azimutRad = np.radians(tiltIedIrradiance['Azimut'])
tiltArrayRad = np.radians(tiltArray)
azimutArrayRad = np.radians(azimutArray)

# Calcular AOI en radianes
AOIRad = np.arccos(
    np.cos(SZARad) * np.cos(tiltArrayRad) + 
    np.sin(SZARad) * np.sin(tiltArrayRad) * np.cos(azimutRad - azimutArrayRad)
)

# Convertir AOI de radianes a grados
tiltIedIrradiance['AOI'] = np.degrees(AOIRad)

# Limitar AOI a máximo 90 grados (si AOI > 90, la radiación viene de atrás)
tiltIedIrradiance['AOI'] = tiltIedIrradiance['AOI'].clip(upper=90)

# Recalcular AOIRad limitado a 90 grados
AOIRad = np.radians(tiltIedIrradiance['AOI'])

# Cálculo de Gbi (irradiancia directa inclinada)
# Fórmula: DNI*cos(AOI)
tiltIedIrradiance['Gbi'] = tiltIedIrradiance['DNI'] * np.cos(AOIRad)

# Cálculo de Gri (irrandiancia reflejada inclinada)
# Fórmula: GHI*Albedo*((1-cos(tilt angle))/2)
tiltIedIrradiance['Gri'] = tiltIedIrradiance['GHI'] * tiltIedIrradiance['Surface Albedo'] * ((1-np.cos(tiltArrayRad))/2)

# Cálculo de Gdi (irrandiancia difusa inclinada)
# Fórmula: DHI*((1+cos(tilt angle))/2)
tiltIedIrradiance['Gdi'] = tiltIedIrradiance['DHI'] * ((1+np.cos(tiltArrayRad))/2)

# Cálculo de GTI (irrandiancia global inclinada)
# Fórmula: Gbi + Gri + Gdi
tiltIedIrradiance['GTI'] = tiltIedIrradiance['Gbi'] + tiltIedIrradiance['Gri'] + tiltIedIrradiance['Gdi']

tiltIedIrradiance.to_csv(os.path.join(path, r'results/tiltedIrrancianceData.csv'), index=False)