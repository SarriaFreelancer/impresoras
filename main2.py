import re
import pandas as pd

from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError
)


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

# Ruta del archivo Excel
ARCHIVO_EXCEL = r"C:\Desarrollo\automatizaciones\Impresoras\CeCo_Impresoras_Mejorado.xlsx"

# Nombre de la hoja donde están las impresoras
HOJA_EXCEL = "Prueba"


# Columnas del Excel
COLUMNA_MARCA = "Marca"
COLUMNA_URL = "URL de Administración"
COLUMNA_RESULTADO = "Julio"
COLUMNA_COMENTARIO = "Comentarios"


# Configuración del navegador
HEADLESS = False
TIMEOUT = 30000

def obtener_toner_hp_angular(page, color="black"):

    """
    Obtiene el porcentaje de tóner en interfaces HP Angular.

    color:
        black
        cyan
        magenta
        yellow
    """

    try:

        # Buscar el bloque del color indicado
        contenedor = page.locator(
            f"mat-icon#{color}"
        )


        contenedor.wait_for(
            timeout=5000
        )


        # Subir al contenedor hp-patterns-object-container
        tarjeta = contenedor.locator(
            "xpath=ancestor::hp-patterns-object-container"
        )


        # Buscar el porcentaje dentro de esa tarjeta
        porcentaje = tarjeta.locator(
            "div.obj-container-footer span"
        )


        texto = porcentaje.text_content()



        if texto:

            numero = re.findall(
                r"\d+",
                texto
            )


            if numero:

                return int(numero[0])


    except Exception as e:

        pass


    raise Exception(
        f"No se encontró tóner {color}"
    )
    

# ============================================================
# FUNCIÓN PARA OBTENER EL TONER DESDE LA WEB DE LA IMPRESORA
# ============================================================
def obtener_toner(page, url):

    print("Abriendo:", url)

    page.goto(
        url,
        wait_until="domcontentloaded",
        timeout=TIMEOUT
    )


    texto = None


    # ======================================================
    # MÉTODO 1
    # HP nuevas: #SupplyPLR0
    # ======================================================

    try:

        elemento = page.locator("#SupplyPLR0")

        elemento.wait_for(
            timeout=5000
        )

        texto = elemento.text_content()

        print(
            "Tóner encontrado por #SupplyPLR0"
        )


    except:

        pass



    # ======================================================
    # MÉTODO 2
    # HP con tabla SupplyName
    # Ejemplo:
    # <td class="SupplyName width35 alignRight">
    #       90%
    # </td>
    # ======================================================

    if not texto:


        try:

            elementos = page.locator(
                "td.SupplyName.width35.alignRight"
            )


            cantidad = elementos.count()


            for i in range(cantidad):

                valor = elementos.nth(i).text_content()


                if valor:

                    numeros = re.findall(
                        r"\d+",
                        valor
                    )


                    if numeros:

                        texto = numeros[0]

                        print(
                            "Tóner encontrado por SupplyName"
                        )

                        break



        except Exception:

            pass

    # ======================================================
    # MÉTODO 3: HP ANGULAR
    # Busca por color del cartucho
    # ======================================================

    if not texto:
        try:
            
            return obtener_toner_hp_angular(
                page,
                "black"
            )  
        except:
            pass      

    # ======================================================
    # MÉTODO 4
    # HP SWS / index.html
    #
    # Ejemplo:
    # <div class="x-column">
    #       80%
    # </div>
    # ======================================================

    if not texto:

        try:

            elementos = page.locator(
                "div.x-column"
            )


            cantidad = elementos.count()


            for i in range(cantidad):

                valor = elementos.nth(i).text_content()


                if valor:

                    numeros = re.findall(
                        r"\d+%",
                        valor
                    )


                    if numeros:

                        texto = numeros[0]

                        print(
                            "Tóner encontrado por x-column"
                        )

                        break


        except Exception:

            pass
    # ======================================================
    # Validación final
    # ======================================================

    if not texto:

        raise Exception(
            "No se encontró ningún indicador de tóner"
        )



    # Limpieza

    texto = texto.replace(
        "*",
        ""
    ).replace(
        "†",
        ""
    ).strip()



    numero = re.findall(
        r"\d+",
        texto
    )


    if numero:

        return int(numero[0])



    raise Exception(
        f"No se encontró porcentaje en: {texto}"
    )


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

# ============================================================
# PROCESO PRINCIPAL
# ============================================================


def main():

    print("Cargando Excel...")


    # --------------------------------------------------------
    # Leer Excel con pandas
    # --------------------------------------------------------

    df = pd.read_excel(
        ARCHIVO_EXCEL,
        sheet_name=HOJA_EXCEL
    )


    # --------------------------------------------------------
    # Abrir Excel con openpyxl
    # Necesario para aplicar formatos y colores
    # --------------------------------------------------------

    libro = load_workbook(
        ARCHIVO_EXCEL
    )


    if HOJA_EXCEL not in libro.sheetnames:

        raise Exception(
            f"No existe la hoja {HOJA_EXCEL}"
        )


    hoja = libro[HOJA_EXCEL]



    # --------------------------------------------------------
    # Obtener encabezados del Excel
    # --------------------------------------------------------

    encabezados = [
        celda.value
        for celda in hoja[1]
    ]



    # Validar columna Marca

    if COLUMNA_MARCA not in df.columns:

        raise Exception(
            f"No existe la columna {COLUMNA_MARCA}"
        )



    # Validar columna URL

    if COLUMNA_URL not in df.columns:

        raise Exception(
            f"No existe la columna {COLUMNA_URL}"
        )



    # Validar columna resultado

    if COLUMNA_RESULTADO not in encabezados:

        raise Exception(
            f"No existe la columna {COLUMNA_RESULTADO}"
        )

    # Validar columna comentarios

    if COLUMNA_COMENTARIO not in encabezados:

        raise Exception(
            f"No existe la columna {COLUMNA_COMENTARIO}"
        )

    # Obtener posición de la columna donde escribir

    columna_resultado_excel = (
        encabezados.index(COLUMNA_RESULTADO)
        + 1
    )

    columna_comentario_excel = (
        encabezados.index(COLUMNA_COMENTARIO)
        + 1
    )

    # --------------------------------------------------------
    # Iniciar Playwright
    # --------------------------------------------------------

    with sync_playwright() as p:


        print(
            "Iniciando navegador..."
        )



        navegador = p.chromium.launch(

            headless=HEADLESS

        )



        # Ignorar certificados HTTPS inválidos
        # Evita errores tipo:
        # NET::ERR_CERT_AUTHORITY_INVALID

        contexto = navegador.new_context(

            ignore_https_errors=True

        )



        pagina = contexto.new_page()



        # ----------------------------------------------------
        # Recorrer todas las impresoras del Excel
        # ----------------------------------------------------

        for i, fila in df.iterrows():


            # Leer marca

            marca = str(
                fila[COLUMNA_MARCA]
            ).strip().upper()



            # ------------------------------------------------
            # SOLO PROCESAR HP
            # Epson y otras marcas se ignoran
            # ------------------------------------------------

            if marca != "HP":

                print(
                    f"[{i+1}] {marca} ignorada"
                )

                continue



            # Leer URL

            url = fila[COLUMNA_URL]



            # Si HP no tiene URL se ignora

            if pd.isna(url):

                print(
                    f"[{i+1}] HP sin URL"
                )

                continue



            print(
                f"\n[{i+1}] Procesando {url}"
            )



            # Celda donde se escribirá el resultado

            celda = hoja.cell(

                row=i + 2,

                column=columna_resultado_excel

            )



            try:


                # --------------------------------------------
                # Obtener porcentaje desde impresora
                # --------------------------------------------

                porcentaje = obtener_toner(

                    pagina,

                    url

                )

                comentario = obtener_comentario_toner(
                    porcentaje
                )

                print(

                    f"Tóner encontrado: {porcentaje}%"

                )



                # --------------------------------------------
                # Guardar como TEXTO
                # Ejemplo:
                # 60%
                # 85%
                # 100%
                #
                # Evita que Excel lo convierta
                # --------------------------------------------

                celda.value = (

                    str(porcentaje)

                    +

                    "%"

                )

                # ------------------------------------------------
                # Guardar comentario
                # ------------------------------------------------

                celda_comentario = hoja.cell(

                    row=i + 2,

                    column=columna_comentario_excel

                )


                celda_comentario.value = comentario


                celda_comentario.alignment = Alignment(

                    horizontal="center",

                    vertical="center",

                    wrap_text=True

                )


                celda_comentario.font = Font(

                    bold=True

                )

                celda.number_format = "@"



                # --------------------------------------------
                # Formato de celda
                # --------------------------------------------

                celda.alignment = Alignment(

                    horizontal="center",

                    vertical="center"

                )



                celda.font = Font(

                    bold=True

                )



                # --------------------------------------------
                # Aplicar color dinámico
                # --------------------------------------------

                color = obtener_color_porcentaje(

                    porcentaje

                )



                celda.fill = PatternFill(

                    fill_type="solid",

                    fgColor=color

                )
                
                # Color del comentario según estado

                celda_comentario.fill = PatternFill(

                    fill_type="solid",

                    fgColor=color

                )

            except Exception as e:


                print(
                    "ERROR:",
                    e
                )


                # ------------------------------------------------
                # Si ocurre un error se escribe ERROR
                # y se pinta la celda en gris
                # ------------------------------------------------

                celda.value = "ERROR"

                celda.number_format = "@"



                celda.alignment = Alignment(

                    horizontal="center",

                    vertical="center"

                )



                celda.font = Font(

                    bold=True,

                    color="FFFFFF"

                )



                celda.fill = PatternFill(

                    fill_type="solid",

                    fgColor="808080"

                )



        # Cerrar navegador

        navegador.close()



    # --------------------------------------------------------
    # Guardar cambios en Excel
    # --------------------------------------------------------

    libro.save(

        ARCHIVO_EXCEL

    )



    print(
        "\n================================"
    )

    print(
        "Proceso terminado correctamente"
    )

    print(
        "Archivo actualizado:"
    )

    print(
        ARCHIVO_EXCEL
    )

    print(
        "================================"
    )



# ============================================================
# PUNTO DE ENTRADA DEL PROGRAMA
# ============================================================

if __name__ == "__main__":

    main()