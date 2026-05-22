
# Estimación simplificada de la demanda térmica de una alberca
#     Qpool = C*Ap*(Tw - Ta) [kW]
# C: coeficiente típico para albercas
# Ap: área superficial de la alberca [m^2]
# Tw: temperatura del agua [°C]
# Ta: temperatura del aire [°C]

# Energía útil de un colector solar
#         Qu = n*Ac*HT
# n: eficiencia del colector solar [%]
# Ac: área del colector solar [m^2]
# HT: irradianción solar total [kWh/m^2]

# Correción para albercas cubiertas
#      EpoolCover = Epool * (1 - r)
# r: fracción de reducción de la demanda térmica debido a la cubierta (~60%)

# Eficiencia de un colector solar (50% - 70%)
#    n = n0*(1-bu*u)-(b1 + b2*u)*((Ti-Ta)/G")
# n0: eficiencia óptica del colector solar [%]
# u: velocidad del viento [m/s]
# bu: coeficiente de pérdida por viento [s/m]
# b1: coeficiente de pérdida por temperatura [W/m^2°C]
# b2: coeficiente de pérdida por temperatura y viento [W/m^3°C]
# Ti: temperatura del agua en el colector solar [°C]
# Ta: temperatura del aire [°C]
# G: irradiación solar total [W/m^2]

# Área de los colectores
#   Ac = Epool / (n_sys * HT)
# Epool: demanda térmica de la alberca [kWh-día]
# n_sys: eficiencia del sistema solar [%]
# HT: irradiación solar diaria [kWh/m^2-día]


def Qpool(C, Ap, Tw, Ta):
    return C*Ap*(Tw - Ta)

def nColector(n0, bu, u, b1, b2, Ti, Ta, G):
    return n0*(1-bu*u)-(b1 + b2*u)*((Ti-Ta)/G)


def main():
    # Ejemple de cálculo de la demanda térmica de una alberca
    C = 0.089 # coeficiente típico para albercas
    Ap = 50 # área superficial de la alberca [m^2]
    Tw = 28 # temperatura del agua [°C]
    Ta = 24 # temperatura del aire [°C]

    demTerPot = Qpool(C, Ap, Tw, Ta)
    demTerEne = demTerPot * 24 # [kWh-día]
    print(f"La demanda térmica de la alberca es: {demTerPot} kW")
    print(f"La demanda térmica diaria de la alberca es: {demTerEne} kWh-día")

    # Ejemplo de cálculo de la eficiencia de un colector solar
    n0 = 0.91 # eficiencia óptica del colector solar [%]
    bu = 0.042 # coeficiente de pérdida por viento [s/m]
    u = 1.34 # velocidad del viento [m/s]
    b1 = 11.979 # coeficiente de pérdida por temperatura [W/m^2°C]
    b2 = 14.289 # coeficiente de pérdida por temperatura y viento [W/m^3°C]
    Ti = 28 # temperatura del agua en el colector solar [°C]
    Ta = 24 # temperatura del aire [°C]
    G = 1000 # irradiación solar total [W/m^2]

    eficiencia = nColector(n0, bu, u, b1, b2, Ti, Ta, G)
    print(f"La eficiencia del colector solar es: {eficiencia*100:.2f} %")

    # Ejemplo de cálculo del área de los colectores solares necesarios para cubrir la demanda térmica de la alberca
    n_sys = 0.6 # eficiencia del sistema solar [%]
    HT = 5.5 # irradiación solar diaria [kWh/m^2-día]
    Ac = demTerEne / (n_sys * HT)
    print(f"El área de los colectores solares necesarios es: {Ac:.2f} m^2")

    # Ejemplo de cálculo de la demanda térmica de una alberca cubierta
    r = 0.6 # fracción de reducción de la demanda térmica debido a la cubierta
    demTerEneCover = demTerEne * (1 - r)
    AcCover = demTerEneCover / (n_sys * HT)
    print(f"La demanda térmica diaria de la alberca cubierta es: {demTerEneCover:.2f} kWh-día")
    print(f"El área de los colectores solares necesarios para la alberca cubierta es: {AcCover:.2f} m^2")

if __name__ == "__main__":
    main()  