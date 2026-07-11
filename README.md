# stats-diplomado
Scripts disponibles
1. Análisis estadístico para comparación de dos grupos
Script interactivo para comparar dos grupos independientes (por ejemplo, concentración de ADN obtenida desde saliva y sangre).
Funcionalidades
Verificación automática de dependencias.
Instalación automática de bibliotecas necesarias.
Ingreso interactivo de datos.
Estadística descriptiva.
Evaluación de normalidad mediante Shapiro-Wilk.
Generación de gráficos Q-Q.
Evaluación de igualdad de varianzas mediante Levene.
Selección automática entre:
t de Student
t de Welch
Advertencia cuando no se cumplen los supuestos estadísticos.
Interpretación automática de los resultados.
Generación de:
gráficos comparativos;
archivos CSV;
informes TXT.
Organización automática de resultados en carpetas correlativas.
Gráficos con sello institucional VIRIONLAB.
2. Análisis de desempeño diagnóstico
Script interactivo para calcular e interpretar el desempeño de una prueba diagnóstica.
Indicadores calculados
Sensibilidad
Especificidad
Valor Predictivo Positivo (VPP)
Valor Predictivo Negativo (VPN)
Exactitud diagnóstica
Funcionalidades
Explicación interactiva de:
Verdaderos positivos (VP)
Falsos positivos (FP)
Verdaderos negativos (VN)
Falsos negativos (FN)
Ejemplos clínicos para cada concepto.
Presentación y desarrollo paso a paso de las fórmulas.
Cálculo automático de todos los indicadores.
Protección frente a divisiones por cero.
Interpretación clínica y epidemiológica de los resultados.
Explicación contextual utilizando los datos ingresados por el usuario.
Generación automática de una matriz de confusión.
Gráficos con sello institucional VIRIONLAB.
Exportación automática de:
CSV;
TXT;
PNG.
Organización automática de resultados en carpetas correlativas.
Características comunes
Todos los scripts de este repositorio comparten una misma filosofía de desarrollo:
Interfaz interactiva mediante consola.
Compatibilidad con Spyder y ejecución desde Terminal.
Compatibilidad con Windows, macOS y Linux.
Instalación automática de dependencias cuando es posible.
Generación automática de gráficos.
Exportación de resultados.
Organización automática de archivos.
Interpretación de resultados en lenguaje académico.
Enfoque docente orientado al aprendizaje de estudiantes de postgrado.
Requisitos
Python 3.10 o superior.
Se recomienda utilizar Python 3.11, 3.12 o 3.13.
Objetivo del repositorio
El objetivo de stats-diplomado es proporcionar herramientas computacionales que complementen las actividades experimentales del diplomado, favoreciendo la integración entre el trabajo de laboratorio, el análisis estadístico y la interpretación de resultados en biología molecular aplicada al diagnóstico.
A medida que avance el diplomado, este repositorio continuará incorporando nuevas aplicaciones relacionadas con:
extracción y cuantificación de ácidos nucleicos;
PCR convencional;
PCR en tiempo real (qPCR);
análisis de electroforesis;
optimización de temperatura de annealing;
curvas estándar;
límites de detección;
sensibilidad y especificidad diagnóstica;
análisis estadístico;
bioinformática aplicada al diagnóstico molecular.
Licencia
Proyecto desarrollado con fines exclusivamente académicos para el Diplomado en Biología Molecular Aplicada al Diagnóstico de la Universidad Austral de Chile.
VIRIONLAB – Instituto de Bioquímica y Microbiología (IBIMI)
Soporte
Si durante la instalación o ejecución de alguno de los scripts se presenta algún problema, o si tienes dudas relacionadas con su funcionamiento, interpretación de los resultados o sugerencias para futuras versiones, puedes contactar al responsable del proyecto:
Dr. Carlos Loncoman
Instituto de Bioquímica y Microbiología (IBIMI)
Facultad de Ciencias
Universidad Austral de Chile
📧 Correo electrónico: carlos.loncoman@uach.cl
Al reportar un problema, si es posible incluye:
Nombre del script utilizado.
Sistema operativo (Windows, macOS o Linux).
Versión de Python (python --version).
Mensaje completo del error mostrado en la consola.
Captura de pantalla (si corresponde).
Esta información permitirá identificar y resolver el problema de manera más rápida.
