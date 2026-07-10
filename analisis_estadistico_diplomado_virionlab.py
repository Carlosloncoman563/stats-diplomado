
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Análisis interactivo de concentración de DNA:
saliva vs sangre.

Actividad del Diplomado en Biología Molecular Aplicada al Diagnóstico.
Desarrollado para VIRIONLAB.

Flujo del programa
------------------
1. Verifica e intenta instalar numpy, scipy y matplotlib.
2. Pregunta si los grupos son independientes.
3. Solicita manualmente los valores de saliva y sangre.
4. Evalúa normalidad mediante Shapiro-Wilk.
5. Genera gráficos Q-Q separados para saliva y sangre.
6. Evalúa igualdad de varianzas mediante la prueba de Levene.
7. Selecciona automáticamente:
      - t de Student si hay normalidad y varianzas iguales.
      - t de Welch si hay normalidad y varianzas diferentes.
      - Si no hay normalidad, informa que ninguna t es la opción ideal
        y pregunta si se desea continuar con Welch como análisis exploratorio.
8. Genera un gráfico comparativo.
9. Guarda datos y resultados en CSV, TXT y PNG dentro de una carpeta
   numerada automáticamente: "analisis estadistico diplomado 1", 2, 3, etc.
10. Incorpora un sello de VIRIONLAB en los gráficos y en el informe final.

Nota:
Este análisis compara dos grupos independientes. Si cada estudiante aporta
simultáneamente una muestra de saliva y una de sangre, los datos podrían ser
pareados y correspondería otro análisis.
"""

from __future__ import annotations

import csv
import importlib
import subprocess
import sys
from pathlib import Path
from statistics import mean, stdev


# ============================================================
# 1. VERIFICACIÓN E INSTALACIÓN AUTOMÁTICA DE DEPENDENCIAS
# ============================================================

DEPENDENCIAS = {
    "numpy": "numpy",
    "scipy": "scipy",
    "matplotlib": "matplotlib",
}


def modulo_disponible(nombre_modulo: str) -> bool:
    try:
        importlib.import_module(nombre_modulo)
        return True
    except ImportError:
        return False


def instalar_paquete(nombre_paquete: str) -> bool:
    print(f"\nInstalando dependencia faltante: {nombre_paquete}")
    print(f"Intérprete utilizado: {sys.executable}")

    comando = [
        sys.executable,
        "-m",
        "pip",
        "install",
        "--upgrade",
        nombre_paquete,
    ]

    try:
        subprocess.check_call(comando)
        importlib.invalidate_caches()
        print(f"{nombre_paquete} fue instalado correctamente.")
        return True
    except subprocess.CalledProcessError:
        print(f"\nNo fue posible instalar automáticamente {nombre_paquete}.")
        print("Prueba ejecutando en la consola de Spyder:")
        print(f"%pip install --upgrade {nombre_paquete}")
        return False
    except Exception as error:
        print(f"\nOcurrió un error durante la instalación: {error}")
        return False


def verificar_dependencias() -> None:
    print("=" * 72)
    print("VERIFICACIÓN DE DEPENDENCIAS")
    print("=" * 72)
    print(f"Python en uso: {sys.executable}")
    print(f"Versión de Python: {sys.version.split()[0]}")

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

    print("\nSe intentará instalar automáticamente lo que falta.")

    for paquete in faltantes:
        if not instalar_paquete(paquete):
            print("\nNo se pudieron instalar todas las dependencias.")
            sys.exit(1)

    for modulo in DEPENDENCIAS:
        if not modulo_disponible(modulo):
            print(
                f"\nEl módulo {modulo} aún no puede importarse. "
                "Reinicia el kernel de Spyder y vuelve a ejecutar el script."
            )
            sys.exit(1)

    print("\nTodas las dependencias quedaron instaladas correctamente.")


verificar_dependencias()

import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from scipy.stats import levene, shapiro, ttest_ind


# ============================================================
# 2. FUNCIONES DE INGRESO Y VALIDACIÓN
# ============================================================

ALFA = 0.05
NOMBRE_DIPLOMADO = "Diplomado en Biología Molecular Aplicada al Diagnóstico"
SELLO_VIRIONLAB = "VIRIONLAB"


def pedir_si_no(mensaje: str) -> bool:
    while True:
        respuesta = input(mensaje).strip().lower()

        if respuesta in {"s", "si", "sí"}:
            return True
        if respuesta in {"n", "no"}:
            return False

        print("Responda escribiendo 'sí' o 'no'.")


def pedir_entero_positivo(mensaje: str, minimo: int = 3) -> int:
    while True:
        entrada = input(mensaje).strip()

        try:
            valor = int(entrada)
            if valor >= minimo:
                return valor

            print(
                f"Debe ingresar al menos {minimo} valores. "
                "Shapiro-Wilk requiere un mínimo de 3 observaciones."
            )
        except ValueError:
            print("Entrada no válida. Ingrese un número entero.")


def pedir_float_no_negativo(mensaje: str) -> float:
    while True:
        entrada = input(mensaje).strip().replace(",", ".")

        try:
            valor = float(entrada)

            if np.isfinite(valor) and valor >= 0:
                return valor

            print("Ingrese un número finito mayor o igual a cero.")
        except ValueError:
            print("Entrada no válida. Ejemplo: 42.7")


def pedir_valores(nombre_grupo: str, cantidad: int) -> list[float]:
    print(f"\nIngrese los valores del grupo {nombre_grupo} en ng/µL:")

    valores = []

    for numero in range(1, cantidad + 1):
        valores.append(
            pedir_float_no_negativo(
                f"  {nombre_grupo} - muestra {numero}: "
            )
        )

    return valores


# ============================================================
# 3. ESTADÍSTICA DESCRIPTIVA
# ============================================================

def calcular_resumen(nombre: str, valores: list[float]) -> dict[str, float]:
    return {
        "grupo": nombre,
        "n": len(valores),
        "media": mean(valores),
        "desviacion_estandar": stdev(valores),
        "mediana": float(np.median(valores)),
        "minimo": min(valores),
        "maximo": max(valores),
    }


def imprimir_resumen(resumen: dict[str, float]) -> None:
    print(f"\n{resumen['grupo']}")
    print(f"  n = {resumen['n']}")
    print(f"  Media = {resumen['media']:.2f} ng/µL")
    print(
        f"  Desviación estándar = "
        f"{resumen['desviacion_estandar']:.2f} ng/µL"
    )
    print(f"  Mediana = {resumen['mediana']:.2f} ng/µL")
    print(
        f"  Rango = {resumen['minimo']:.2f} "
        f"a {resumen['maximo']:.2f} ng/µL"
    )


# ============================================================
# 4. EVALUACIÓN DE SUPUESTOS
# ============================================================

def evaluar_normalidad(nombre: str, valores: list[float]) -> dict[str, float | bool]:
    resultado = shapiro(valores)
    normal = bool(resultado.pvalue >= ALFA)

    print(f"\nNormalidad de {nombre} — Shapiro-Wilk")
    print(f"  W = {resultado.statistic:.4f}")
    print(f"  p = {resultado.pvalue:.6f}")

    if normal:
        print("  Interpretación: no se detecta una desviación significativa de la normalidad.")
    else:
        print("  Interpretación: los datos muestran evidencia de desviación de la normalidad.")

    return {
        "grupo": nombre,
        "W": float(resultado.statistic),
        "p": float(resultado.pvalue),
        "normal": normal,
    }


def crear_qq_plot(nombre: str, valores: list[float], ruta_salida: Path) -> None:
    figura, eje = plt.subplots(figsize=(7, 6))

    stats.probplot(valores, dist="norm", plot=eje)

    eje.set_title(f"Gráfico Q-Q de normalidad — {nombre}")
    eje.set_xlabel("Cuantiles teóricos")
    eje.set_ylabel("Valores observados de DNA (ng/µL)")
    eje.grid(alpha=0.25)

    agregar_sello_virionlab(figura)
    figura.tight_layout(rect=[0, 0.035, 1, 1])
    figura.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.show()
    plt.close(figura)


def evaluar_varianzas(
    saliva: list[float],
    sangre: list[float],
) -> dict[str, float | bool]:
    resultado = levene(saliva, sangre, center="median")
    iguales = bool(resultado.pvalue >= ALFA)

    print("\nIgualdad de varianzas — prueba de Levene")
    print(f"  Estadístico = {resultado.statistic:.4f}")
    print(f"  p = {resultado.pvalue:.6f}")

    if iguales:
        print("  Interpretación: no se detectan diferencias significativas entre las varianzas.")
        print("  Las varianzas pueden considerarse iguales para este análisis.")
    else:
        print("  Interpretación: las varianzas son significativamente diferentes.")
        print("  No conviene asumir igualdad de varianzas.")

    return {
        "estadistico": float(resultado.statistic),
        "p": float(resultado.pvalue),
        "iguales": iguales,
    }


# ============================================================
# 5. SELECCIÓN Y EJECUCIÓN DE LA PRUEBA
# ============================================================

def seleccionar_prueba(
    normal_saliva: bool,
    normal_sangre: bool,
    varianzas_iguales: bool,
) -> tuple[str, bool]:
    ambas_normales = normal_saliva and normal_sangre

    print("\n" + "=" * 72)
    print("SELECCIÓN DE LA PRUEBA ESTADÍSTICA")
    print("=" * 72)

    if ambas_normales and varianzas_iguales:
        print("Los grupos presentan normalidad y varianzas comparables.")
        print("→ Se utilizará la t de Student para grupos independientes.")
        return "t de Student", True

    if ambas_normales and not varianzas_iguales:
        print("Los grupos presentan normalidad, pero las varianzas son diferentes.")
        print("→ Se utilizará la t de Welch.")
        return "t de Welch", False

    print("Al menos uno de los grupos no cumple el supuesto de normalidad.")
    print(
        "En estas condiciones, ni la t de Student ni la t de Welch "
        "son la opción ideal, especialmente con muestras pequeñas."
    )
    print(
        "Puede revisarse la presencia de valores extremos, transformar los datos "
        "o considerar una prueba no paramétrica, como Mann-Whitney."
    )

    continuar = pedir_si_no(
        "\n¿Desea continuar de todos modos con una t de Welch "
        "como análisis exploratorio? [sí/no]: "
    )

    if not continuar:
        print("\nEl análisis se detuvo antes de ejecutar la prueba t.")
        sys.exit(0)

    print("\n→ Se continuará con t de Welch, dejando constancia de la falta de normalidad.")
    return "t de Welch exploratoria", False


# ============================================================
# 6. ARCHIVOS Y GRÁFICO FINAL
# ============================================================

def crear_carpeta_salida() -> Path:
    numero = 1

    while True:
        carpeta = Path.cwd() / f"analisis estadistico diplomado {numero}"

        if not carpeta.exists():
            carpeta.mkdir(parents=True, exist_ok=False)
            return carpeta

        numero += 1


def agregar_sello_virionlab(figura) -> None:
    figura.text(
        0.985,
        0.015,
        f"{SELLO_VIRIONLAB} | {NOMBRE_DIPLOMADO}",
        ha="right",
        va="bottom",
        fontsize=8,
        fontweight="bold",
        alpha=0.55,
    )

def guardar_csv(
    saliva: list[float],
    sangre: list[float],
    ruta_salida: Path,
) -> None:
    with ruta_salida.open("w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)

        escritor.writerow(
            ["Grupo", "Número de muestra", "Concentración DNA (ng/µL)"]
        )

        for numero, valor in enumerate(saliva, start=1):
            escritor.writerow(["Saliva", numero, valor])

        for numero, valor in enumerate(sangre, start=1):
            escritor.writerow(["Sangre", numero, valor])


def crear_grafico_comparativo(
    saliva: list[float],
    sangre: list[float],
    nombre_prueba: str,
    p_valor: float,
    ruta_salida: Path,
) -> None:
    grupos = [saliva, sangre]
    etiquetas = ["Saliva", "Sangre"]

    figura, eje = plt.subplots(figsize=(8, 6))

    eje.boxplot(
        grupos,
        tick_labels=etiquetas,
        showmeans=True,
    )

    for posicion, valores in enumerate(grupos, start=1):
        desplazamiento = np.linspace(-0.08, 0.08, len(valores))
        coordenadas_x = (
            np.full(len(valores), posicion, dtype=float)
            + desplazamiento
        )

        eje.scatter(
            coordenadas_x,
            valores,
            alpha=0.75,
        )

    eje.set_title(
        "Concentración de DNA por tipo de muestra\n"
        f"{nombre_prueba}: p = {p_valor:.4g}"
    )
    eje.set_xlabel("Tipo de muestra")
    eje.set_ylabel("Concentración de DNA (ng/µL)")
    eje.grid(axis="y", alpha=0.25)

    agregar_sello_virionlab(figura)
    figura.tight_layout(rect=[0, 0.035, 1, 1])
    figura.savefig(ruta_salida, dpi=300, bbox_inches="tight")
    plt.show()
    plt.close(figura)


# ============================================================
# 7. PROGRAMA PRINCIPAL
# ============================================================

def main() -> None:
    print("\n" + "=" * 72)
    print("ANÁLISIS DE DNA: SALIVA VS SANGRE")
    print(NOMBRE_DIPLOMADO.upper())
    print(f"SELLO: {SELLO_VIRIONLAB}")
    print("=" * 72)

    print(
        "\nAntes de ingresar los datos debemos identificar el diseño experimental."
    )

    independientes = pedir_si_no(
        "¿Las mediciones de saliva y sangre provienen de grupos independientes? "
        "[sí/no]: "
    )

    if not independientes:
        print(
            "\nLos grupos no son independientes. Por ejemplo, esto ocurre si cada "
            "persona aporta una muestra de saliva y otra de sangre."
        )
        print(
            "En ese caso corresponde evaluar una prueba para datos pareados, "
            "no una t de Student o Welch para grupos independientes."
        )
        print(
            "El programa se detendrá para evitar aplicar una prueba incorrecta."
        )
        sys.exit(0)

    print(
        "\nLos grupos se tratarán como independientes. "
        "Se evaluarán normalidad y varianzas antes de escoger la prueba."
    )

    cantidad_saliva = pedir_entero_positivo(
        "\n¿Cuántos valores de saliva desea ingresar? "
    )
    saliva = pedir_valores("SALIVA", cantidad_saliva)

    cantidad_sangre = pedir_entero_positivo(
        "\n¿Cuántos valores de sangre desea ingresar? "
    )
    sangre = pedir_valores("SANGRE", cantidad_sangre)

    resumen_saliva = calcular_resumen("SALIVA", saliva)
    resumen_sangre = calcular_resumen("SANGRE", sangre)

    print("\n" + "=" * 72)
    print("ESTADÍSTICA DESCRIPTIVA")
    print("=" * 72)

    imprimir_resumen(resumen_saliva)
    imprimir_resumen(resumen_sangre)

    carpeta_salida = crear_carpeta_salida()
    print(f"\nCarpeta de resultados creada: {carpeta_salida}")

    ruta_qq_saliva = carpeta_salida / "qq_normalidad_saliva.png"
    ruta_qq_sangre = carpeta_salida / "qq_normalidad_sangre.png"

    print("\n" + "=" * 72)
    print("EVALUACIÓN DE NORMALIDAD")
    print("=" * 72)

    normalidad_saliva = evaluar_normalidad("SALIVA", saliva)
    normalidad_sangre = evaluar_normalidad("SANGRE", sangre)

    crear_qq_plot("Saliva", saliva, ruta_qq_saliva)
    crear_qq_plot("Sangre", sangre, ruta_qq_sangre)

    print("\n" + "=" * 72)
    print("EVALUACIÓN DE VARIANZAS")
    print("=" * 72)

    resultado_levene = evaluar_varianzas(saliva, sangre)

    nombre_prueba, equal_var = seleccionar_prueba(
        bool(normalidad_saliva["normal"]),
        bool(normalidad_sangre["normal"]),
        bool(resultado_levene["iguales"]),
    )

    resultado_t = ttest_ind(
        sangre,
        saliva,
        equal_var=equal_var,
        alternative="two-sided",
    )

    t_valor = float(resultado_t.statistic)
    p_valor = float(resultado_t.pvalue)

    diferencia_medias = (
        resumen_sangre["media"]
        - resumen_saliva["media"]
    )

    print("\n" + "=" * 72)
    print("RESULTADO DEL ANÁLISIS")
    print("=" * 72)

    print(f"Prueba seleccionada: {nombre_prueba}")
    print(f"t = {t_valor:.4f}")
    print(f"p = {p_valor:.6f}")
    print(
        "Diferencia de medias "
        f"(sangre - saliva) = {diferencia_medias:.2f} ng/µL"
    )

    if p_valor < ALFA:
        print(
            "\nLa diferencia es estadísticamente significativa "
            "(p < 0,05)."
        )

        if diferencia_medias > 0:
            print(
                "En promedio, la sangre presentó una concentración "
                "mayor de DNA."
            )
        elif diferencia_medias < 0:
            print(
                "En promedio, la saliva presentó una concentración "
                "mayor de DNA."
            )
        else:
            print("Ambos grupos presentaron la misma media.")
    else:
        print(
            "\nLa diferencia no es estadísticamente significativa "
            "(p ≥ 0,05)."
        )
        print(
            "No existe evidencia suficiente para afirmar que las "
            "concentraciones promedio sean diferentes."
        )

    ruta_csv = carpeta_salida / "datos_dna_saliva_sangre.csv"
    ruta_grafico = carpeta_salida / "grafico_dna_saliva_sangre.png"
    ruta_resultado = carpeta_salida / "resultado_analisis_dna.txt"

    guardar_csv(saliva, sangre, ruta_csv)

    texto_resultado = (
        "VIRIONLAB\n"
        "DIPLOMADO EN BIOLOGÍA MOLECULAR APLICADA AL DIAGNÓSTICO\n"
        "ANÁLISIS DE CONCENTRACIÓN DE DNA: SALIVA VS SANGRE\n\n"
        "Diseño: grupos independientes\n"
        f"Saliva: n={len(saliva)}, media={resumen_saliva['media']:.2f}, "
        f"DE={resumen_saliva['desviacion_estandar']:.2f} ng/µL\n"
        f"Sangre: n={len(sangre)}, media={resumen_sangre['media']:.2f}, "
        f"DE={resumen_sangre['desviacion_estandar']:.2f} ng/µL\n\n"
        "NORMALIDAD — SHAPIRO-WILK\n"
        f"Saliva: W={normalidad_saliva['W']:.4f}, "
        f"p={normalidad_saliva['p']:.6f}, "
        f"normal={'Sí' if normalidad_saliva['normal'] else 'No'}\n"
        f"Sangre: W={normalidad_sangre['W']:.4f}, "
        f"p={normalidad_sangre['p']:.6f}, "
        f"normal={'Sí' if normalidad_sangre['normal'] else 'No'}\n\n"
        "IGUALDAD DE VARIANZAS — LEVENE\n"
        f"Estadístico={resultado_levene['estadistico']:.4f}, "
        f"p={resultado_levene['p']:.6f}, "
        f"varianzas iguales={'Sí' if resultado_levene['iguales'] else 'No'}\n\n"
        f"PRUEBA SELECCIONADA: {nombre_prueba}\n"
        f"t={t_valor:.4f}, p={p_valor:.6f}\n"
        f"Diferencia de medias sangre-saliva="
        f"{diferencia_medias:.2f} ng/µL\n"
        f"Significativa con alfa={ALFA}: "
        f"{'Sí' if p_valor < ALFA else 'No'}\n"
    )

    ruta_resultado.write_text(
        texto_resultado,
        encoding="utf-8",
    )

    crear_grafico_comparativo(
        saliva,
        sangre,
        nombre_prueba,
        p_valor,
        ruta_grafico,
    )

    print("\n" + "=" * 72)
    print("ARCHIVOS GENERADOS")
    print("=" * 72)

    print(f"Datos CSV: {ruta_csv}")
    print(f"Gráfico comparativo: {ruta_grafico}")
    print(f"Q-Q saliva: {ruta_qq_saliva}")
    print(f"Q-Q sangre: {ruta_qq_sangre}")
    print(f"Informe TXT: {ruta_resultado}")

    print(f"\nTodos los resultados fueron guardados en: {carpeta_salida}")
    print("Análisis finalizado correctamente.")


if __name__ == "__main__":
    main()
