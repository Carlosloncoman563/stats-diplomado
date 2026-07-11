#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Análisis interactivo del desempeño diagnóstico de una prueba.

Diplomado en Biología Molecular Aplicada al Diagnóstico
Desarrollado para VIRIONLAB.

El programa:
1. Verifica e instala automáticamente numpy y matplotlib, tanto en Spyder como en Terminal.
2. Explica VP, FP, VN y FN antes de solicitar los datos.
3. Incorpora un modo de aprendizaje tipo juego.
4. Muestra las fórmulas y reemplaza los valores ingresados paso a paso.
5. Calcula sensibilidad, especificidad, VPP, VPN y exactitud.
6. Evita divisiones por cero.
7. Interpreta cada porcentaje en el contexto de los datos ingresados.
8. Entrega orientaciones clínicas y epidemiológicas educativas.
9. Genera una matriz de confusión y un gráfico de indicadores.
10. Guarda resultados en CSV, TXT y PNG.
11. Crea carpetas correlativas:
    analisis diagnostico diplomado 1
    analisis diagnostico diplomado 2
    analisis diagnostico diplomado 3
    ...
12. Incorpora sello textual de VIRIONLAB en los gráficos.

Nota educativa:
Las interpretaciones apoyan el aprendizaje y no reemplazan la evaluación clínica,
epidemiológica, regulatoria ni la validación formal de una prueba diagnóstica.
"""

from __future__ import annotations

import csv
import importlib
import subprocess
import sys
from pathlib import Path


# ============================================================
# 1. VERIFICACIÓN E INSTALACIÓN AUTOMÁTICA DE DEPENDENCIAS
#    COMPATIBLE CON SPYDER Y TERMINAL
# ============================================================

import os
import site
import venv

DEPENDENCIAS = {
    "numpy": "numpy",
    "matplotlib": "matplotlib",
}


def modulo_disponible(nombre_modulo: str) -> bool:
    """Comprueba si un módulo puede importarse en la sesión actual."""
    try:
        importlib.import_module(nombre_modulo)
        return True
    except ImportError:
        return False


def ejecutando_en_spyder() -> bool:
    """
    Detecta si el script se está ejecutando desde una consola de Spyder.

    Spyder utiliza normalmente un kernel IPython y define variables de
    entorno relacionadas con SPYDER.
    """
    if any("SPYDER" in clave.upper() for clave in os.environ):
        return True

    try:
        shell = get_ipython().__class__.__name__  # type: ignore[name-defined]
        return "Spyder" in shell or "ZMQInteractiveShell" in shell
    except Exception:
        return False


def dentro_de_entorno_virtual() -> bool:
    """Indica si el intérprete actual pertenece a un entorno virtual."""
    return sys.prefix != getattr(sys, "base_prefix", sys.prefix)


def ruta_python_entorno(carpeta_entorno: Path) -> Path:
    """Obtiene la ruta de Python dentro del entorno virtual."""
    if sys.platform == "win32":
        return carpeta_entorno / "Scripts" / "python.exe"

    return carpeta_entorno / "bin" / "python"


def crear_entorno_virtual(carpeta_entorno: Path) -> Path:
    """
    Crea un entorno virtual privado junto al script.

    Este entorno evita modificar el Python administrado por Homebrew,
    Anaconda, el sistema operativo o la instalación principal de Spyder.
    """
    python_entorno = ruta_python_entorno(carpeta_entorno)

    if python_entorno.exists():
        print(f"\n[OK] Entorno privado encontrado: {carpeta_entorno}")
        return python_entorno

    print("\nSe creará un entorno virtual privado para este programa.")
    print("Esto evita modificar la instalación principal de Python o Spyder.")
    print(f"Ubicación: {carpeta_entorno}")

    try:
        venv.EnvBuilder(with_pip=True, clear=False).create(carpeta_entorno)
    except Exception as error:
        print(f"\nNo fue posible crear el entorno virtual: {error}")
        print("\nCréalo manualmente con:")
        print(f'  "{sys.executable}" -m venv "{carpeta_entorno}"')
        sys.exit(1)

    if not python_entorno.exists():
        print("\nEl entorno se creó, pero no se encontró su intérprete Python.")
        sys.exit(1)

    print("[OK] Entorno virtual creado correctamente.")
    return python_entorno


def instalar_dependencias_en_entorno(
    python_entorno: Path,
    paquetes: list[str],
) -> None:
    """Instala las dependencias únicamente dentro del entorno privado."""
    print("\nInstalando dependencias en el entorno privado...")
    print(f"Python utilizado para instalar: {python_entorno}")

    comando = [
        str(python_entorno),
        "-m",
        "pip",
        "install",
        "--upgrade",
        *paquetes,
    ]

    try:
        subprocess.check_call(comando)
    except subprocess.CalledProcessError:
        print("\nNo fue posible instalar las dependencias.")
        print("Prueba manualmente con:")
        print(
            f'  "{python_entorno}" -m pip install '
            + " ".join(paquetes)
        )
        sys.exit(1)
    except Exception as error:
        print(f"\nOcurrió un error durante la instalación: {error}")
        sys.exit(1)

    print("[OK] Dependencias instaladas correctamente.")


def obtener_site_packages(python_entorno: Path) -> list[Path]:
    """
    Pregunta al Python del entorno privado dónde instaló sus bibliotecas.

    Esto permite cargarlas en la sesión actual de Spyder sin cerrar
    ni reiniciar su kernel.
    """
    codigo = (
        "import site; "
        "print('\\n'.join(site.getsitepackages()))"
    )

    try:
        salida = subprocess.check_output(
            [str(python_entorno), "-c", codigo],
            text=True,
        )
    except Exception as error:
        print(
            "\nNo fue posible localizar las dependencias instaladas "
            f"en el entorno privado: {error}"
        )
        sys.exit(1)

    rutas = [
        Path(linea.strip())
        for linea in salida.splitlines()
        if linea.strip()
    ]

    return rutas


def incorporar_entorno_a_sesion(python_entorno: Path) -> None:
    """
    Incorpora las bibliotecas del entorno privado a sys.path.

    Funciona tanto desde Spyder como desde la Terminal. En Spyder evita
    reiniciar el kernel; en Terminal evita modificar el Python de Homebrew.
    """
    rutas = obtener_site_packages(python_entorno)

    if not rutas:
        print("\nNo se encontraron carpetas site-packages en el entorno privado.")
        sys.exit(1)

    for ruta in rutas:
        if ruta.exists():
            site.addsitedir(str(ruta))

    importlib.invalidate_caches()


def verificar_dependencias() -> None:
    print("=" * 82)
    print("VERIFICACIÓN DE DEPENDENCIAS")
    print("=" * 82)
    print(f"Python en uso: {sys.executable}")
    print(f"Versión de Python: {sys.version.split()[0]}")
    print(f"Ejecución desde Spyder: {'Sí' if ejecutando_en_spyder() else 'No'}")
    print(
        "Entorno virtual activo: "
        + ("Sí" if dentro_de_entorno_virtual() else "No")
    )

    faltantes = []

    for modulo, paquete in DEPENDENCIAS.items():
        if modulo_disponible(modulo):
            print(f"[OK] {paquete} está instalado.")
        else:
            print(f"[FALTA] {paquete} no está instalado.")
            faltantes.append(paquete)

    if not faltantes:
        print("\nTodas las dependencias están disponibles.")
        return

    print(
        "\nFaltan dependencias. El programa utilizará un entorno privado "
        "para no alterar Python, Homebrew ni Spyder."
    )

    carpeta_script = Path(__file__).resolve().parent
    carpeta_entorno = carpeta_script / ".venv_virionlab_diagnostico"

    python_entorno = crear_entorno_virtual(carpeta_entorno)
    instalar_dependencias_en_entorno(python_entorno, faltantes)
    incorporar_entorno_a_sesion(python_entorno)

    errores = []

    for modulo in DEPENDENCIAS:
        if modulo_disponible(modulo):
            print(f"[OK] {modulo} quedó disponible en esta sesión.")
        else:
            errores.append(modulo)

    if errores:
        print(
            "\nNo fue posible cargar correctamente: "
            + ", ".join(errores)
        )

        if ejecutando_en_spyder():
            print(
                "\nCierra y vuelve a abrir la consola de Spyder y ejecuta "
                "nuevamente el script."
            )
        else:
            print("\nVuelve a ejecutar el script desde la Terminal.")

        sys.exit(1)

    print(
        "\nTodas las dependencias están disponibles. "
        "El programa continuará normalmente."
    )


verificar_dependencias()

import numpy as np
import matplotlib.pyplot as plt


# ============================================================
# 2. FUNCIONES DE INGRESO Y MODO DE APRENDIZAJE
# ============================================================


def pedir_si_no(mensaje: str) -> bool:
    while True:
        respuesta = input(mensaje).strip().lower()

        if respuesta in {"s", "si", "sí"}:
            return True
        if respuesta in {"n", "no"}:
            return False

        print("Responda escribiendo 'sí' o 'no'.")


def pedir_entero_no_negativo(mensaje: str) -> int:
    while True:
        entrada = input(mensaje).strip()

        try:
            valor = int(entrada)

            if valor >= 0:
                return valor

            print("Ingrese un número entero mayor o igual a cero.")
        except ValueError:
            print("Entrada no válida. Ingrese un número entero, por ejemplo: 12")


def pregunta_juego(
    enunciado: str,
    opciones: dict[str, str],
    correcta: str,
    explicacion: str,
) -> int:
    print("\nDESAFÍO DE APRENDIZAJE")
    print("-" * 82)
    print(enunciado)

    for letra, texto in opciones.items():
        print(f"  {letra}) {texto}")

    while True:
        respuesta = input("Tu respuesta: ").strip().upper()

        if respuesta in opciones:
            break

        print("Ingrese una de las alternativas disponibles.")

    if respuesta == correcta:
        print("✓ ¡Correcto! Ganaste 1 punto.")
        print(explicacion)
        return 1

    print(f"✗ La respuesta correcta era {correcta}.")
    print(explicacion)
    return 0


def explicar_y_pedir_vp(modo_juego: bool) -> tuple[int, int]:
    puntos = 0
    print("\n" + "=" * 82)
    print("VERDADEROS POSITIVOS (VP)")
    print("=" * 82)
    print(
        "Los verdaderos positivos son las personas o muestras que realmente "
        "presentan la enfermedad o condición de interés y que, además, fueron "
        "correctamente identificadas como positivas por la prueba evaluada."
    )
    print(
        "\nEjemplo: si 50 pacientes están realmente infectados y la PCR detecta "
        "correctamente a 45 como positivos, entonces VP = 45."
    )

    if modo_juego:
        puntos += pregunta_juego(
            "Una persona está infectada y la PCR resulta positiva. ¿Cómo se clasifica?",
            {
                "A": "Verdadero positivo",
                "B": "Falso positivo",
                "C": "Verdadero negativo",
                "D": "Falso negativo",
            },
            "A",
            "La condición está presente y la prueba la detectó correctamente.",
        )

    valor = pedir_entero_no_negativo(
        "\nIngrese el número de verdaderos positivos (VP): "
    )
    return valor, puntos


def explicar_y_pedir_fp(modo_juego: bool) -> tuple[int, int]:
    puntos = 0
    print("\n" + "=" * 82)
    print("FALSOS POSITIVOS (FP)")
    print("=" * 82)
    print(
        "Los falsos positivos son las personas o muestras que en realidad NO "
        "presentan la enfermedad o condición, pero que la prueba clasificó "
        "incorrectamente como positivas."
    )
    print(
        "\nEjemplo: si 100 personas están realmente sanas y la PCR informa que "
        "8 de ellas son positivas, aunque no tienen la infección, entonces FP = 8."
    )

    if modo_juego:
        puntos += pregunta_juego(
            "Una persona no está infectada, pero la PCR resulta positiva. ¿Qué ocurrió?",
            {
                "A": "Verdadero positivo",
                "B": "Falso positivo",
                "C": "Verdadero negativo",
                "D": "Falso negativo",
            },
            "B",
            "La prueba informó positividad en alguien que no presentaba la condición.",
        )

    valor = pedir_entero_no_negativo(
        "\nIngrese el número de falsos positivos (FP): "
    )
    return valor, puntos


def explicar_y_pedir_vn(modo_juego: bool) -> tuple[int, int]:
    puntos = 0
    print("\n" + "=" * 82)
    print("VERDADEROS NEGATIVOS (VN)")
    print("=" * 82)
    print(
        "Los verdaderos negativos son las personas o muestras que realmente NO "
        "presentan la enfermedad o condición y que fueron correctamente "
        "clasificadas como negativas por la prueba."
    )
    print(
        "\nEjemplo: si 100 personas están realmente sanas y la PCR identifica "
        "correctamente a 92 como negativas, entonces VN = 92."
    )

    if modo_juego:
        puntos += pregunta_juego(
            "Una persona no está infectada y la PCR resulta negativa. ¿Cómo se clasifica?",
            {
                "A": "Verdadero positivo",
                "B": "Falso positivo",
                "C": "Verdadero negativo",
                "D": "Falso negativo",
            },
            "C",
            "La condición estaba ausente y la prueba lo reconoció correctamente.",
        )

    valor = pedir_entero_no_negativo(
        "\nIngrese el número de verdaderos negativos (VN): "
    )
    return valor, puntos


def explicar_y_pedir_fn(modo_juego: bool) -> tuple[int, int]:
    puntos = 0
    print("\n" + "=" * 82)
    print("FALSOS NEGATIVOS (FN)")
    print("=" * 82)
    print(
        "Los falsos negativos son las personas o muestras que realmente sí "
        "presentan la enfermedad o condición, pero que la prueba clasificó "
        "incorrectamente como negativas."
    )
    print(
        "\nEjemplo: si 50 pacientes están realmente infectados y 5 obtienen un "
        "resultado negativo en la PCR, entonces FN = 5."
    )

    if modo_juego:
        puntos += pregunta_juego(
            "Una persona está infectada, pero la PCR resulta negativa. ¿Qué ocurrió?",
            {
                "A": "Verdadero positivo",
                "B": "Falso positivo",
                "C": "Verdadero negativo",
                "D": "Falso negativo",
            },
            "D",
            "La prueba no detectó una condición que realmente estaba presente.",
        )

    valor = pedir_entero_no_negativo(
        "\nIngrese el número de falsos negativos (FN): "
    )
    return valor, puntos


# ============================================================
# 3. CÁLCULOS Y FÓRMULAS
# ============================================================


def porcentaje_seguro(numerador: int, denominador: int) -> float | None:
    if denominador == 0:
        return None

    return (numerador / denominador) * 100


def texto_porcentaje(valor: float | None) -> str:
    if valor is None:
        return "No calculable"

    return f"{valor:.2f} %"


def calcular_indicadores(
    vp: int,
    fp: int,
    vn: int,
    fn: int,
) -> dict[str, float | None]:
    return {
        "sensibilidad": porcentaje_seguro(vp, vp + fn),
        "especificidad": porcentaje_seguro(vn, vn + fp),
        "vpp": porcentaje_seguro(vp, vp + fp),
        "vpn": porcentaje_seguro(vn, vn + fn),
        "exactitud": porcentaje_seguro(vp + vn, vp + fp + vn + fn),
    }


def construir_desarrollo_formulas(
    vp: int,
    fp: int,
    vn: int,
    fn: int,
    indicadores: dict[str, float | None],
) -> str:
    total = vp + fp + vn + fn

    lineas = [
        "DESARROLLO DE LOS CÁLCULOS",
        "=" * 82,
        "",
        "1. Sensibilidad",
        "   Fórmula: Sensibilidad = VP / (VP + FN) × 100",
        f"   Reemplazo: {vp} / ({vp} + {fn}) × 100",
        f"   Resultado: {texto_porcentaje(indicadores['sensibilidad'])}",
        "",
        "2. Especificidad",
        "   Fórmula: Especificidad = VN / (VN + FP) × 100",
        f"   Reemplazo: {vn} / ({vn} + {fp}) × 100",
        f"   Resultado: {texto_porcentaje(indicadores['especificidad'])}",
        "",
        "3. Valor predictivo positivo (VPP)",
        "   Fórmula: VPP = VP / (VP + FP) × 100",
        f"   Reemplazo: {vp} / ({vp} + {fp}) × 100",
        f"   Resultado: {texto_porcentaje(indicadores['vpp'])}",
        "",
        "4. Valor predictivo negativo (VPN)",
        "   Fórmula: VPN = VN / (VN + FN) × 100",
        f"   Reemplazo: {vn} / ({vn} + {fn}) × 100",
        f"   Resultado: {texto_porcentaje(indicadores['vpn'])}",
        "",
        "5. Exactitud",
        "   Fórmula: Exactitud = (VP + VN) / (VP + FP + VN + FN) × 100",
        f"   Reemplazo: ({vp} + {vn}) / ({vp} + {fp} + {vn} + {fn}) × 100",
        f"   Total de observaciones: {total}",
        f"   Resultado: {texto_porcentaje(indicadores['exactitud'])}",
    ]

    return "\n".join(lineas)


# ============================================================
# 4. INTERPRETACIÓN EDUCATIVA Y CONTEXTUAL
# ============================================================


def clasificar_porcentaje(valor: float | None) -> str:
    if valor is None:
        return "no calculable"
    if valor >= 95:
        return "muy alto"
    if valor >= 90:
        return "alto"
    if valor >= 80:
        return "moderado"
    if valor >= 70:
        return "limitado"
    return "bajo"


def construir_interpretacion(
    vp: int,
    fp: int,
    vn: int,
    fn: int,
    indicadores: dict[str, float | None],
) -> str:
    total_enfermos = vp + fn
    total_no_enfermos = vn + fp
    positivos_prueba = vp + fp
    negativos_prueba = vn + fn
    total = vp + fp + vn + fn
    prevalencia_muestral = porcentaje_seguro(total_enfermos, total)

    lineas = [
        "INTERPRETACIÓN EDUCATIVA DE LOS RESULTADOS",
        "=" * 82,
        "",
        "1. SENSIBILIDAD",
    ]

    sensibilidad = indicadores["sensibilidad"]
    if sensibilidad is None:
        lineas.extend([
            "   No puede calcularse porque no se ingresaron personas o muestras con",
            "   la condición de interés (VP + FN = 0).",
        ])
    else:
        lineas.extend([
            f"   La sensibilidad fue {sensibilidad:.2f} % ({clasificar_porcentaje(sensibilidad)}).",
            f"   De {total_enfermos} personas o muestras realmente positivas, la prueba",
            f"   detectó correctamente {vp} y dejó sin detectar {fn}.",
            f"   En términos simples, por cada 100 personas realmente enfermas,",
            f"   aproximadamente {sensibilidad:.1f} serían detectadas y",
            f"   {100 - sensibilidad:.1f} podrían obtener un resultado falso negativo.",
        ])
        if sensibilidad >= 90:
            lineas.append(
                "   Contexto: este resultado favorece el uso de la prueba para tamizaje,"
                " porque omite relativamente pocos casos, aunque los falsos negativos"
                " nunca deben ignorarse."
            )
        elif sensibilidad >= 80:
            lineas.append(
                "   Contexto: la prueba detecta una proporción importante de casos, pero"
                " puede perder algunos. En pacientes con alta sospecha clínica podría ser"
                " necesario repetir o confirmar el examen."
            )
        else:
            lineas.append(
                "   Contexto: la proporción de casos no detectados es relevante. Un resultado"
                " negativo no debería utilizarse por sí solo para descartar la enfermedad."
            )

    lineas.extend(["", "2. ESPECIFICIDAD"])

    especificidad = indicadores["especificidad"]
    if especificidad is None:
        lineas.extend([
            "   No puede calcularse porque no se ingresaron personas o muestras sin",
            "   la condición de interés (VN + FP = 0).",
        ])
    else:
        lineas.extend([
            f"   La especificidad fue {especificidad:.2f} % ({clasificar_porcentaje(especificidad)}).",
            f"   De {total_no_enfermos} personas o muestras realmente negativas, la prueba",
            f"   clasificó correctamente {vn} y produjo {fp} falsos positivos.",
            f"   Por cada 100 personas realmente sanas, aproximadamente",
            f"   {especificidad:.1f} serían reconocidas como negativas y",
            f"   {100 - especificidad:.1f} podrían ser clasificadas erróneamente como positivas.",
        ])
        if especificidad >= 90:
            lineas.append(
                "   Contexto: una especificidad alta reduce resultados positivos incorrectos"
                " y favorece el uso confirmatorio de la prueba."
            )
        elif especificidad >= 80:
            lineas.append(
                "   Contexto: existe una cantidad no despreciable de falsos positivos. Los"
                " resultados positivos pueden requerir confirmación con otra metodología."
            )
        else:
            lineas.append(
                "   Contexto: el riesgo de falsos positivos es importante. Usar esta prueba"
                " como confirmatoria podría llevar a intervenciones o vigilancia innecesarias."
            )

    lineas.extend(["", "3. VALOR PREDICTIVO POSITIVO (VPP)"])

    vpp = indicadores["vpp"]
    if vpp is None:
        lineas.extend([
            "   No puede calcularse porque la prueba no produjo resultados positivos",
            "   (VP + FP = 0).",
        ])
    else:
        lineas.extend([
            f"   El VPP fue {vpp:.2f} % ({clasificar_porcentaje(vpp)}).",
            f"   Entre los {positivos_prueba} resultados positivos, {vp} correspondieron",
            f"   a personas realmente enfermas y {fp} fueron falsos positivos.",
            f"   En este conjunto de datos, una persona con resultado positivo tuvo",
            f"   aproximadamente {vpp:.2f} % de probabilidad de presentar realmente la condición.",
        ])
        if vpp < 80:
            lineas.append(
                "   Contexto: una fracción importante de los positivos no representó enfermedad"
                " real. Puede ser prudente confirmar los positivos antes de decisiones clínicas"
                " o epidemiológicas de alto impacto."
            )
        else:
            lineas.append(
                "   Contexto: la mayoría de los resultados positivos correspondió a casos reales,"
                " aunque la confirmación puede seguir siendo necesaria según la consecuencia clínica."
            )

    lineas.extend(["", "4. VALOR PREDICTIVO NEGATIVO (VPN)"])

    vpn = indicadores["vpn"]
    if vpn is None:
        lineas.extend([
            "   No puede calcularse porque la prueba no produjo resultados negativos",
            "   (VN + FN = 0).",
        ])
    else:
        lineas.extend([
            f"   El VPN fue {vpn:.2f} % ({clasificar_porcentaje(vpn)}).",
            f"   Entre los {negativos_prueba} resultados negativos, {vn} correspondieron",
            f"   a personas realmente sanas y {fn} fueron falsos negativos.",
            f"   En este conjunto de datos, una persona con resultado negativo tuvo",
            f"   aproximadamente {vpn:.2f} % de probabilidad de no presentar la condición.",
        ])
        if vpn >= 90:
            lineas.append(
                "   Contexto: un resultado negativo es relativamente tranquilizador en este"
                " conjunto de datos, pero debe integrarse con síntomas, exposición y tiempo de muestreo."
            )
        else:
            lineas.append(
                "   Contexto: un resultado negativo no descarta con suficiente seguridad la condición."
                " En alta sospecha clínica o epidemiológica, conviene repetir o confirmar."
            )

    lineas.extend(["", "5. EXACTITUD"])

    exactitud = indicadores["exactitud"]
    if exactitud is None:
        lineas.append("   No puede calcularse porque el total de observaciones es cero.")
    else:
        correctos = vp + vn
        incorrectos = fp + fn
        lineas.extend([
            f"   La exactitud fue {exactitud:.2f} % ({clasificar_porcentaje(exactitud)}).",
            f"   La prueba clasificó correctamente {correctos} de {total} observaciones",
            f"   y clasificó incorrectamente {incorrectos}.",
            "   La exactitud resume el porcentaje total de aciertos, pero no debe interpretarse",
            "   de manera aislada, especialmente cuando hay muchos más sanos que enfermos o viceversa.",
        ])

    lineas.extend([
        "",
        "6. CONTEXTO CLÍNICO Y EPIDEMIOLÓGICO",
        f"   Proporción de positivos reales en este conjunto: {texto_porcentaje(prevalencia_muestral)}.",
        "   Esta proporción corresponde a la muestra ingresada y no necesariamente representa",
        "   la prevalencia de la población general.",
        "",
        "   Sensibilidad y especificidad describen características del desempeño de la prueba",
        "   frente al método de referencia. En cambio, VPP y VPN dependen además de cuán frecuente",
        "   es la condición en la población evaluada.",
        "",
        "   En poblaciones de baja prevalencia puede disminuir el VPP y aumentar la proporción",
        "   de falsos positivos entre todos los positivos. En poblaciones de alta prevalencia",
        "   puede disminuir el VPN y aumentar la preocupación por falsos negativos.",
        "",
        "7. ORIENTACIÓN PARA LA TOMA DE DECISIONES",
    ])

    if sensibilidad is not None and especificidad is not None:
        if sensibilidad >= 90 and especificidad < 90:
            lineas.append(
                "   El perfil favorece el tamizaje: detecta bien los casos, pero los positivos"
                " deberían confirmarse por la presencia relativa de falsos positivos."
            )
        elif especificidad >= 90 and sensibilidad < 90:
            lineas.append(
                "   El perfil favorece la confirmación: los positivos son más específicos, pero"
                " un resultado negativo no excluye completamente la enfermedad."
            )
        elif sensibilidad >= 90 and especificidad >= 90:
            lineas.append(
                "   El desempeño observado es equilibrado y alto. Aun así, la implementación"
                " requiere validación, controles de calidad e interpretación clínica."
            )
        else:
            lineas.append(
                "   El desempeño observado presenta limitaciones tanto para detectar casos como"
                " para excluir no casos. Se recomienda revisar el ensayo, el punto de corte, la"
                " calidad de las muestras y el método de referencia."
            )
    else:
        lineas.append(
            "   No hay información suficiente para comparar sensibilidad y especificidad."
        )

    if fn > fp:
        lineas.append(
            "   En estos datos hubo más falsos negativos que falsos positivos. Si la consecuencia"
            " de omitir un caso es grave, debe priorizarse mejorar la sensibilidad."
        )
    elif fp > fn:
        lineas.append(
            "   En estos datos hubo más falsos positivos que falsos negativos. Si una confirmación"
            " errónea implica tratamientos o aislamiento innecesarios, debe priorizarse mejorar"
            " la especificidad o confirmar los resultados positivos."
        )
    else:
        lineas.append(
            "   En estos datos, falsos positivos y falsos negativos fueron iguales en número."
            " La prioridad dependerá del costo clínico o epidemiológico de cada tipo de error."
        )

    lineas.extend([
        "",
        "IMPORTANTE",
        "   Estas conclusiones son educativas y se basan únicamente en los datos ingresados.",
        "   No sustituyen el juicio clínico, la validación diagnóstica, los intervalos de confianza,",
        "   el análisis del sesgo de selección ni la evaluación de la calidad del estándar de referencia.",
    ])

    return "\n".join(lineas)


# ============================================================
# 5. CARPETA CORRELATIVA
# ============================================================


def crear_carpeta_correlativa() -> Path:
    base = "analisis diagnostico diplomado"
    numero = 1

    while True:
        carpeta = Path.cwd() / f"{base} {numero}"

        if not carpeta.exists():
            carpeta.mkdir(parents=True)
            return carpeta

        numero += 1


# ============================================================
# 6. ARCHIVOS Y GRÁFICOS
# ============================================================


def guardar_csv(
    vp: int,
    fp: int,
    vn: int,
    fn: int,
    indicadores: dict[str, float | None],
    ruta_salida: Path,
) -> None:
    with ruta_salida.open("w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)

        escritor.writerow(["ANÁLISIS DE DESEMPEÑO DIAGNÓSTICO"])
        escritor.writerow(["Diplomado en Biología Molecular Aplicada al Diagnóstico"])
        escritor.writerow(["VIRIONLAB"])
        escritor.writerow([])

        escritor.writerow(["Clasificación", "Cantidad"])
        escritor.writerow(["Verdaderos positivos (VP)", vp])
        escritor.writerow(["Falsos positivos (FP)", fp])
        escritor.writerow(["Verdaderos negativos (VN)", vn])
        escritor.writerow(["Falsos negativos (FN)", fn])
        escritor.writerow([])

        escritor.writerow(["Indicador", "Fórmula", "Resultado"])
        escritor.writerow([
            "Sensibilidad",
            "VP / (VP + FN) × 100",
            texto_porcentaje(indicadores["sensibilidad"]),
        ])
        escritor.writerow([
            "Especificidad",
            "VN / (VN + FP) × 100",
            texto_porcentaje(indicadores["especificidad"]),
        ])
        escritor.writerow([
            "Valor predictivo positivo (VPP)",
            "VP / (VP + FP) × 100",
            texto_porcentaje(indicadores["vpp"]),
        ])
        escritor.writerow([
            "Valor predictivo negativo (VPN)",
            "VN / (VN + FN) × 100",
            texto_porcentaje(indicadores["vpn"]),
        ])
        escritor.writerow([
            "Exactitud",
            "(VP + VN) / (VP + FP + VN + FN) × 100",
            texto_porcentaje(indicadores["exactitud"]),
        ])


def crear_matriz_confusion(
    vp: int,
    fp: int,
    vn: int,
    fn: int,
    ruta_salida: Path,
) -> None:
    matriz = np.array(
        [
            [vp, fn],
            [fp, vn],
        ],
        dtype=int,
    )

    figura, eje = plt.subplots(figsize=(8, 7))
    imagen = eje.imshow(matriz, cmap="Blues")

    eje.set_xticks([0, 1])
    eje.set_yticks([0, 1])
    eje.set_xticklabels(["Prueba positiva", "Prueba negativa"])
    eje.set_yticklabels(["Condición presente", "Condición ausente"])
    eje.set_xlabel("Resultado de la prueba")
    eje.set_ylabel("Estado real")
    eje.set_title(
        "Matriz de confusión\n"
        "Diplomado en Biología Molecular Aplicada al Diagnóstico"
    )

    etiquetas = [
        ["VP", "FN"],
        ["FP", "VN"],
    ]

    limite = matriz.max() / 2 if matriz.max() > 0 else 0

    for fila in range(2):
        for columna in range(2):
            valor = matriz[fila, columna]
            color_texto = "white" if valor > limite else "black"

            eje.text(
                columna,
                fila,
                f"{etiquetas[fila][columna]}\n{valor}",
                ha="center",
                va="center",
                fontsize=16,
                fontweight="bold",
                color=color_texto,
            )

    figura.colorbar(imagen, ax=eje, label="Número de observaciones")

    figura.text(
        0.98,
        0.02,
        "VIRIONLAB",
        ha="right",
        va="bottom",
        fontsize=11,
        fontweight="bold",
        alpha=0.75,
    )

    figura.tight_layout()
    figura.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.show()
    plt.close(figura)


def crear_grafico_indicadores(
    indicadores: dict[str, float | None],
    ruta_salida: Path,
) -> None:
    nombres = ["Sensibilidad", "Especificidad", "VPP", "VPN", "Exactitud"]
    claves = ["sensibilidad", "especificidad", "vpp", "vpn", "exactitud"]
    valores = [
        indicadores[clave] if indicadores[clave] is not None else 0
        for clave in claves
    ]

    figura, eje = plt.subplots(figsize=(9, 6))
    barras = eje.bar(nombres, valores)

    eje.set_ylim(0, 110)
    eje.set_ylabel("Porcentaje (%)")
    eje.set_title(
        "Indicadores de desempeño diagnóstico\n"
        "Diplomado en Biología Molecular Aplicada al Diagnóstico"
    )
    eje.grid(axis="y", alpha=0.25)

    for barra, clave, valor in zip(barras, claves, valores):
        etiqueta = (
            f"{indicadores[clave]:.2f} %"
            if indicadores[clave] is not None
            else "No calculable"
        )

        eje.text(
            barra.get_x() + barra.get_width() / 2,
            valor + 2,
            etiqueta,
            ha="center",
            va="bottom",
            fontsize=10,
        )

    figura.text(
        0.98,
        0.02,
        "VIRIONLAB",
        ha="right",
        va="bottom",
        fontsize=11,
        fontweight="bold",
        alpha=0.75,
    )

    figura.tight_layout()
    figura.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.show()
    plt.close(figura)


# ============================================================
# 7. PROGRAMA PRINCIPAL
# ============================================================


def main() -> None:
    print("\n" + "=" * 82)
    print("ANÁLISIS INTERACTIVO DE SENSIBILIDAD Y ESPECIFICIDAD")
    print("DIPLOMADO EN BIOLOGÍA MOLECULAR APLICADA AL DIAGNÓSTICO")
    print("VIRIONLAB")
    print("=" * 82)

    print(
        "\nEste programa evalúa el desempeño de una prueba diagnóstica "
        "comparando sus resultados con una condición o método de referencia."
    )
    print(
        "También explica los conceptos, desarrolla las fórmulas paso a paso "
        "e interpreta los porcentajes en el contexto de los datos ingresados."
    )

    modo_juego = pedir_si_no(
        "\n¿Desea activar el modo de aprendizaje tipo juego? [sí/no]: "
    )

    print("\nFÓRMULAS UTILIZADAS")
    print("-" * 82)
    print("Sensibilidad = VP / (VP + FN) × 100")
    print("Especificidad = VN / (VN + FP) × 100")
    print("VPP = VP / (VP + FP) × 100")
    print("VPN = VN / (VN + FN) × 100")
    print("Exactitud = (VP + VN) / (VP + FP + VN + FN) × 100")

    puntaje = 0

    vp, puntos = explicar_y_pedir_vp(modo_juego)
    puntaje += puntos

    fp, puntos = explicar_y_pedir_fp(modo_juego)
    puntaje += puntos

    vn, puntos = explicar_y_pedir_vn(modo_juego)
    puntaje += puntos

    fn, puntos = explicar_y_pedir_fn(modo_juego)
    puntaje += puntos

    total = vp + fp + vn + fn

    if total == 0:
        print(
            "\nNo es posible realizar el análisis porque todos los valores son cero."
        )
        print("Debe existir al menos una observación.")
        sys.exit(1)

    indicadores = calcular_indicadores(vp, fp, vn, fn)
    desarrollo_formulas = construir_desarrollo_formulas(
        vp,
        fp,
        vn,
        fn,
        indicadores,
    )
    interpretacion = construir_interpretacion(
        vp,
        fp,
        vn,
        fn,
        indicadores,
    )

    print("\n" + "=" * 82)
    print("RESULTADOS INGRESADOS")
    print("=" * 82)
    print(f"Verdaderos positivos (VP): {vp}")
    print(f"Falsos positivos (FP): {fp}")
    print(f"Verdaderos negativos (VN): {vn}")
    print(f"Falsos negativos (FN): {fn}")
    print(f"Total de observaciones: {total}")

    print("\n" + desarrollo_formulas)
    print("\n" + interpretacion)

    if modo_juego:
        print("\n" + "=" * 82)
        print("RESULTADO DEL DESAFÍO")
        print("=" * 82)
        print(f"Puntaje obtenido: {puntaje}/4")

        if puntaje == 4:
            print("¡Excelente! Identificaste correctamente todas las categorías.")
        elif puntaje >= 2:
            print("Buen trabajo. Revisa las categorías en las que tuviste dudas.")
        else:
            print("Conviene repasar la matriz de confusión y repetir el ejercicio.")

    carpeta_salida = crear_carpeta_correlativa()

    ruta_csv = carpeta_salida / "resultados_desempeno_diagnostico.csv"
    ruta_txt = carpeta_salida / "informe_desempeno_diagnostico.txt"
    ruta_matriz = carpeta_salida / "matriz_confusion.png"
    ruta_grafico = carpeta_salida / "grafico_indicadores_diagnosticos.png"

    guardar_csv(vp, fp, vn, fn, indicadores, ruta_csv)

    texto_informe = (
        "ANÁLISIS DE DESEMPEÑO DIAGNÓSTICO\n"
        "Diplomado en Biología Molecular Aplicada al Diagnóstico\n"
        "VIRIONLAB\n\n"
        "DATOS INGRESADOS\n"
        f"Verdaderos positivos (VP): {vp}\n"
        f"Falsos positivos (FP): {fp}\n"
        f"Verdaderos negativos (VN): {vn}\n"
        f"Falsos negativos (FN): {fn}\n"
        f"Total de observaciones: {total}\n\n"
        f"{desarrollo_formulas}\n\n"
        f"{interpretacion}\n\n"
        "NOTA: Este informe tiene fines educativos y no reemplaza una evaluación "
        "clínica, epidemiológica o regulatoria formal.\n"
    )

    ruta_txt.write_text(texto_informe, encoding="utf-8")

    crear_matriz_confusion(vp, fp, vn, fn, ruta_matriz)
    crear_grafico_indicadores(indicadores, ruta_grafico)

    print("\n" + "=" * 82)
    print("ARCHIVOS GENERADOS")
    print("=" * 82)
    print(f"Carpeta de salida: {carpeta_salida}")
    print(f"Archivo CSV: {ruta_csv}")
    print(f"Informe TXT: {ruta_txt}")
    print(f"Matriz de confusión: {ruta_matriz}")
    print(f"Gráfico de indicadores: {ruta_grafico}")

    print("\nAnálisis finalizado correctamente.")


if __name__ == "__main__":
    main()
