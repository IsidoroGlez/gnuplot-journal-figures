import matplotlib.pyplot as plt
import numpy as np

# Paleta por defecto: Okabe-Ito (colorblind-friendly) con el AMARILLO original
# sustituido por WINE 0x882255 (paleta "muted" de Paul Tol).  El amarillo daba
# muy poco contraste sobre blanco (WCAG ~1.3) y era el color peor separado bajo
# daltonismo; el wine mejora ambas cosas.  Se corresponde con c1..c8 del
# my_color_palette.gpt (c9=blanco se omite aquí porque solo se usa sobre otros
# colores).  Pulsa Enter en el primer color para cargar esta paleta directamente.
DEFAULT_PALETTE = [
    (0x00, 0x00, 0x00),  # c1 BLACK
    (0xE6, 0x9F, 0x00),  # c2 ORANGE
    (0x56, 0xB4, 0xE9),  # c3 SKY BLUE
    (0x00, 0x9E, 0x73),  # c4 BLUISH GREEN
    (0x88, 0x22, 0x55),  # c5 WINE   (antes YELLOW 0xF0E442)
    (0x00, 0x72, 0xB2),  # c6 BLUE
    (0xD5, 0x5E, 0x00),  # c7 VERMILION
    (0xCC, 0x79, 0xA7),  # c8 REDDISH PURPLE
]


# Función para obtener los colores del usuario
def get_colors(max_colors=10):
    colors = []
    print(f"Introduce hasta {max_colors} colores como tuplas (r, g, b) con valores entre 0 y 255:")
    print("(pulsa Enter sin escribir nada en el primer color para usar la paleta por defecto)")

    for i in range(max_colors):
        try:
            color = input(f"Color {i+1} (r, g, b): ").strip()
            if not color:  # Salir si el usuario no introduce más colores
                if i == 0:  # nada introducido -> usar la paleta por defecto
                    return list(DEFAULT_PALETTE)
                break

            # Validar el rango [0, 255]
            r, g, b = map(int, color.strip('()').split(','))
            if not (0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255):
                print("Valores fuera de rango. Introduce valores entre 0 y 255.")
                continue

            colors.append((r, g, b))
        except Exception as e:
            print("Entrada no válida. Usa el formato (r, g, b).")

    return colors


# Función para convertir RGB a hexadecimal
def rgb_to_hex(r, g, b):
    return f"#{r:02X}{g:02X}{b:02X}"


# Función para convertir colores a escala de grises
def to_grayscale(colors):
    grayscale_colors = []
    for r, g, b in colors:
        gray = int(0.299 * r + 0.587 * g + 0.114 * b)
        grayscale_colors.append((gray, gray, gray))
    return grayscale_colors


# NOTA (verificado 2026): la simulación de daltonismo de abajo SÍ es correcta.
# Reproduce EXACTAMENTE (error 0 en los 24 canales) las variantes PROTANOPIA/
# DEUTERANOPIA/TRITANOPIA guardadas en my_color_palette.gpt, y coincide con el
# modelo dicromático publicado de Viénot-Brettel-Mollon (1999).  Es, de hecho,
# la herramienta que generó esas variantes.
# Referencia de matrices: https://mk.bcgsc.ca/colorblind/math.mhtml
# Salvedad menor: la matriz ΔE usa CIE76 (delta_e), suficiente para inspección
# visual pero menos preciso que CIEDE2000 para separaciones finas.
#
# Valores del WINE 0x882255 producidos por este script (para referencia):
#   grises 0x464646  protan 0x424254  deutan 0x555552  tritan 0x852C2C

GAMMA = 2.4


# Función para ir de RGB a LMS (espacio donde se define cómo se ven las cosas)
def rgb_to_lms(r, g, b):
    r, g, b = [x / 255.0 for x in (r, g, b)]

    # Convert RGB to XYZ
    r = r / 12.92 if r <= 0.04045 else ((r + 0.055) / 1.055) ** GAMMA
    g = g / 12.92 if g <= 0.04045 else ((g + 0.055) / 1.055) ** GAMMA
    b = b / 12.92 if b <= 0.04045 else ((b + 0.055) / 1.055) ** GAMMA

    x = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
    y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
    z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041

    # Convert XYZ to LMS
    l = x * 0.4002 + y * 0.7076 +  z * -0.0808
    m = x * -0.2263 + y * 1.1653 + z * 0.0457
    s = x * 0 + y * 0 + z * 0.9182

    return (l, m, s)


def protanopia(l, m, s):
    l = l * 0 + m * 1.05118294 + s * -0.05116099
    m = l * 0 + m * 1 + s * 0
    s = l * 0 + m * 0 + s * 1

    return (l, m, s)


def deuteranopia(l, m, s):
    l = l * 1 + m * 0 + s * 0
    m = l * 0.9513092 + m * 0 + s * 0.04866992
    s = l * 0 + m * 0 + s * 1

    return (l, m, s)


def tritanopia(l, m, s):
    l = l * 1 + m * 0 + s * 0
    m = l * 0 + m * 1 + s * 0
    s = l * -0.86744736 + m * 1.86727089 + s * 0

    return (l, m, s)


def lms_to_rgb(l, m, s):
    # Convert LMS to XYZ
    x = l * 1.8600666 + m * -1.1294801 + s * 0.2198983
    y = l * 0.3612229 + m * 0.6388043 + s * 0
    z = l * 0 + m * 0 + s * 1.089087

    # Covert XYZ to RGB
    r = x * 3.24045484 + y * -1.5371389 + z * -0.49853155
    g = x * -0.96926639 + y * 1.8760109 + z * 0.04155608
    b = x * 0.05564342 + y * -0.2040259 + z * 1.05722516

    r = min(1, max(0,r))
    g = min(1, max(0, g))
    b = min(1, max(0, b))

    r = r * 12.92 if r <= 0.0031308 else (1.055 * r**(1./GAMMA) - 0.055)
    g = g * 12.92 if g <= 0.0031308 else (1.055 * g ** (1. / GAMMA) - 0.055)
    b = b * 12.92 if b <= 0.0031308 else (1.055 * b ** (1. / GAMMA) - 0.055)

    r, g, b = [int(x * 255.0) for x in (r, g, b)]

    return (r, g, b)


# Función para convertir RGB a CIELAB
def rgb_to_lab(r, g, b):
    r, g, b = [x / 255.0 for x in (r, g, b)]

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else (7.787 * t) + (16 / 116)

    # Convert RGB to XYZ
    r = r / 12.92 if r <= 0.04045 else ((r + 0.055) / 1.055) ** 2.4
    g = g / 12.92 if g <= 0.04045 else ((g + 0.055) / 1.055) ** 2.4
    b = b / 12.92 if b <= 0.04045 else ((b + 0.055) / 1.055) ** 2.4

    X = r * 0.4124564 + g * 0.3575761 + b * 0.1804375
    Y = r * 0.2126729 + g * 0.7151522 + b * 0.0721750
    Z = r * 0.0193339 + g * 0.1191920 + b * 0.9503041

    # Normalize for D65 illuminant
    X /= 0.95047
    Y /= 1.00000
    Z /= 1.08883

    # Convert XYZ to LAB
    l = 116 * f(Y) - 16
    a = 500 * (f(X) - f(Y))
    b = 200 * (f(Y) - f(Z))

    return (l, a, b)


# Función para calcular Delta E (CIE76)
def delta_e(lab1, lab2):
    return np.sqrt(sum((c1 - c2) ** 2 for c1, c2 in zip(lab1, lab2)))


# Función para calcular la matriz ΔE
def delta_e_matrix(colors):
    lab_colors = [rgb_to_lab(*color) for color in colors]
    size = len(lab_colors)
    matrix = np.zeros((size, size))

    for i in range(size):
        for j in range(i + 1, size):
            de = delta_e(lab_colors[i], lab_colors[j])
            matrix[i, j] = de
            matrix[j, i] = de

    return matrix


def font_color(x):
    if x<1:
        return 'red'
    elif x<2:
        return 'orange'
    elif x < 10:
        return 'black'
    else:
        return 'green'


# Función para generar el gráfico de colores
def plot_colors(colors, labels, title):
    hex_colors = [rgb_to_hex(r, g, b) for r, g, b in colors]
    de_matrix = delta_e_matrix(colors)

    num_colors = len(colors)
    fig, ax = plt.subplots(num_colors + 1, 1, figsize=(num_colors * 2, (num_colors + 1) * 2))

    for i in range(num_colors + 1):  # Recorremos todos los ejes
        ax[i].axis('off')  # Quitamos los ejes
        if i == 0:
            ax[i].set_title(title)

            for idx, (rgb, hex_code, label) in enumerate(zip(colors, hex_colors, labels)):
                ax[i].add_patch(plt.Rectangle((idx, 0), 1, 1, color=hex_code))
                ax[i].text(idx + 0.5, 0.5, label,
                           ha='center', va='center', fontsize=8,
                           color='black' if sum(rgb) > 400 else 'white')
        else:
            for idx, (rgb, hex_code, label) in enumerate(zip(colors, hex_colors, labels)):
                ax[i].add_patch(plt.Rectangle((idx, 0), 1, 1, color="#FFFFFF"))
                ax[i].text(idx + 0.5, 0.5, f'{de_matrix[i-1][idx]:.2f}',
                           ha='center', va='center', fontsize=14,
                           color=font_color(de_matrix[i-1][idx]))

        ax[i].set_xlim(0, num_colors)
        ax[i].set_ylim(0, 1)
        ax[i].set_aspect('equal')

    plt.tight_layout()
    plt.show(block=False)  # Permitir que ambas ventanas estén abiertas


# Función principal
def main():
    # Obtener colores
    colors = get_colors()

    # Crear etiquetas originales
    labels = [f"{rgb}\n{rgb_to_hex(*rgb)}" for rgb in colors]
    # Dibujar gráfico original
    plot_colors(colors, labels, title="Colores Originales")

    # Convertir a escala de grises
    grayscale_colors = to_grayscale(colors)
    # Dibujar gráfico en escala de grises con etiquetas originales
    plot_colors(grayscale_colors, [f"{rgb}\n{rgb_to_hex(*rgb)}" for rgb in grayscale_colors], title="Escala de Grises")

    # Convertir a lms
    lms_colors = [rgb_to_lms(*color) for color in colors]

    # Protanopia
    prot_colors = [protanopia(*lms) for lms in lms_colors]
    # Deuteranopia
    deu_colors = [deuteranopia(*lms) for lms in lms_colors]
    # Tritanopia
    tri_colors = [tritanopia(*lms) for lms in lms_colors]
    #
    # # Dibujar gráfico para daltonicos
    plot_colors([lms_to_rgb(*lms) for lms in prot_colors], [f"{rgb}\n{rgb_to_hex(*rgb)}" for rgb in [lms_to_rgb(*lms) for lms in prot_colors]], title="Protanopia")
    plot_colors([lms_to_rgb(*lms) for lms in deu_colors], [f"{rgb}\n{rgb_to_hex(*rgb)}" for rgb in [lms_to_rgb(*lms) for lms in deu_colors]], title="Deuteranopia")
    plot_colors([lms_to_rgb(*lms) for lms in tri_colors], [f"{rgb}\n{rgb_to_hex(*rgb)}" for rgb in [lms_to_rgb(*lms) for lms in tri_colors]], title="Tritanopia")

    # Mantener abiertas las ventanas
    plt.show(block=True)


# Ejecutar el script
if __name__ == "__main__":
    main()

