# ============================================================
# FUNCIONES PARA COLORES DEL EXCEL
# ============================================================
def interpolar_color(color1, color2, factor):

    """
    Realiza una transición gradual entre dos colores.
    factor:
        0 = primer color
        1 = segundo color
    """

    factor = max(
        0,
        min(
            1,
            factor
        )
    )

    r = int(
        color1[0] +
        (color2[0] - color1[0]) *
        factor
    )

    g = int(
        color1[1] +
        (color2[1] - color1[1]) *
        factor
    )

    b = int(
        color1[2] +
        (color2[2] - color1[2]) *
        factor
    )

    return (
        f"{r:02X}"
        f"{g:02X}"
        f"{b:02X}"
    )



def obtener_color_porcentaje(porcentaje):

    """
    Devuelve un color dependiendo del nivel de toner.

    100%  -> Verde
    50%   -> Amarillo
    30%   -> Naranja
    0%    -> Rojo
    """
    verde = (
        0,
        176,
        80
    )

    amarillo = (
        255,
        255,
        0
    )

    rojo = (
        255,
        0,
        0
    )

    # Mayor o igual a 100
    if porcentaje >= 100:
        return "00B050"

    # Entre 50 y 100
    elif porcentaje >= 50:
        factor = (
            100 - porcentaje
        ) / 50

        return interpolar_color(
            verde,
            amarillo,
            factor
        )

    # Menor a 50
    else:
        factor = (
            50 - porcentaje
        ) / 50

        return interpolar_color(
            amarillo,
            rojo,
            factor
        )
        
