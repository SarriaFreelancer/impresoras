import re
from config import TIMEOUT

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

