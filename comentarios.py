# ============================================================
# FUNCION PARA OBTENER COMENTARIOS
# ============================================================      
def obtener_comentario_toner(porcentaje):

    if porcentaje <= 0:
        return "Tóner agotado, realizar cambio inmediato"

    elif porcentaje <= 10:
        return "Requiere cambio de tóner"

    elif porcentaje <= 30:
        return "Solicitar tóner de reemplazo"

    elif porcentaje <= 50:
        return "Tóner al 50%, realizar seguimiento"

    elif porcentaje <= 70:
        return "Tóner en buen estado"

    elif porcentaje <= 90:
        return "Tóner en excelente estado"

    elif porcentaje <= 100:
        return "Tóner recién cambiado / Nivel máximo"

    else:
        return "Valor de tóner inválido"