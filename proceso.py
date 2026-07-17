import re
import pandas as pd

from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment
from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError
)
from config import *
from toner import *
from colores import *
from comentarios import *

#========================================================================
#==========================PROCESO PRINCIPAL=============================
#========================================================================
def ejecutar_proceso():
    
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

    libro.save(ARCHIVO_EXCEL)

    print("\n================================")

    print("Proceso terminado correctamente")

    print("Archivo actualizado:")

    print(ARCHIVO_EXCEL)

    print("================================")
