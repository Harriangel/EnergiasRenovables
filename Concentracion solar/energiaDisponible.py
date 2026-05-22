def menu ():
    print("-"*50)
    print("ENERGÍA APROVECHADA POR EL RECEPTOR")
    print("-"*50)

    type = input("Ingrese el tipo de concentrador (1-3): \n" \
    "1. Concentrador lineal\n" \
    "2. Concentrador parabólico\n" \
    "3. Concentrador esférico\n" \
    "")

    if type == "1":
        menuLineal()

def menuLineal():
    print("Has seleccionado el concentrador lineal.")
    DNI = float(input("Ingrese la DNI esperada en W/m²: "))
    print("Ingrese las dimensiones del concentrador:")
    W = float(input("Ingrese el ancho en metros: "))
    L = float(input("Ingrese la longitud en metros: "))
    Dr = float(input("Ingrese el diámetro del receptor en metros: "))
    n0 = float(input("Ingrese la eficiencia óptica del concentrador (η0): "))

    # Cálculo de la relación de concentración (C)
    Aa = W * L  # Área del concentrador
    Ar = 2 * 3.1416 * (Dr / 2) * L  # Área del receptor
    C = Aa / Ar  # Relación de concentración

    print(f"La relación de concentración (C) es: {C:.2f}")

    # Cálculo de la energía aprovechada por el receptor (E)
    E = (DNI * n0 * C) / 1000  # Energía aprovechada por el receptor en kW/m²

    print(f"La energía aprovechada por el receptor es: {E:.2f} kW/m²")

        
def main():
    menu()

if __name__ == "__main__":
    main()
