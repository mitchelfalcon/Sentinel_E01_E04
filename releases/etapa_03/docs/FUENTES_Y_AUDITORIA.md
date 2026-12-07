# Fuentes y auditoría de datos · 04-12-2026

No se conceden puntos de la rúbrica: se documentan tareas y cierres. La versión V2 del cartel no se encuentra como archivo separado en el material disponible; se utiliza el Whitepaper Universal (03-12-2026), el V2 auditado (27-11-2026), las instrucciones y el cartel de referencia. La plantilla de origen se reconstruye en HTML. Los documentos históricos permanecen sin editar y pueden contener cifras o gráficos superados.

| Dato | Periodo/ámbito | Fuente | Estado |
|---|---|---|---|
| 63.3 % | BCS, mujeres de 15+; violencia a lo largo de la vida, ENDIREH 2021 | INEGI, 2022, p. 7 | Fuente primaria; sustituye 62.4 % |
| 70.1 % | México, misma definición | INEGI, 2022, p. 7 | Fuente primaria |
| 163,291 | La Paz, mujeres estimadas al 30-06-2026 | SETUE BCS, 2026, p. 6 (PDF p. 10) | Fuente pública estatal basada en INEGI/CONAPO; NO población cubierta |
| 8 | BCS, presuntos delitos de feminicidio, ene-dic 2024 | SESNSP, Incidencia delictiva 2024, tabla BCS, clave 1.3 | Fuente primaria consultada |
| 3,344 | BCS, carpetas de violencia familiar 2024 | Gobierno BCS, Anexo gráfico y estadístico 4.º Informe, p.132 (PDF p.134), PGJE | Fuente primaria estatal |
| 6,869 | BCS, llamadas por categorías de violencia, ene-ago 2024 | Lara, 2024, Tribuna de México; atribuidas a SESNSP | Secundaria; cotejo con serie original 911 pendiente; no usar como total anual ni víctimas |
| Cobertura y población efectiva | La Paz, polígono por definir | E05 + AGEB oficiales | PEND; no hay mapa medido |

## Referencias APA 7 y enlaces

- Instituto Nacional de Estadística y Geografía. (2022). *Violencia contra las mujeres en México: Encuesta Nacional sobre la Dinámica de las Relaciones en los Hogares 2021. Baja California Sur* (p. 7). https://www.inegi.org.mx/contenidos/programas/endireh/2021/doc/03_baja_california_sur_resultados.pdf
- Secretaría de Turismo y Economía de Baja California Sur. (2026). *La Paz: Información estratégica 2026* (p. 6). https://biblioteca.setuesbcs.gob.mx/administrador/biblioteca/publicaciones/pdf/0.26509200%201772728214Estrategico_2026_La_Paz_opt.pdf
- Gobierno de Baja California Sur. (2025). *Cuarto informe de gobierno 2024–2025: Anexo gráfico y estadístico* (p. 132). https://biblioteca.setuesbcs.gob.mx/administrador/biblioteca/publicaciones/pdf/0.94051500%2017647021223-ANEXO-GRAFICO-ESTADISTICO_opt.pdf
- Secretariado Ejecutivo del Sistema Nacional de Seguridad Pública. (2026). *Incidencia delictiva del fuero común 2024* [Tabla Baja California Sur, clave 1.3; actualización septiembre 2026]. https://www.gob.mx/cms/uploads/attachment/file/1008577/CNSP-Delitos-2024_sep26.pdf
- Lara, D. (2024, 6 de octubre). Baja California Sur: 6,869 llamadas por violencia de género en lo que va del año. *Tribuna de México*. https://tribunademexico.com/baja-california-sur-llamadas-violencia-genero/
- Augustin, A., Yi, J., Clausen, T., & Townsley, W. M. (2016). A study of LoRa: Long range & low power networks for the Internet of Things. *Sensors, 16*(9), 1466. https://doi.org/10.3390/s16091466
- Miranda Calero, J. A., Rituerto-González, E., Luis-Mingueza, C., Canabal, M. F., Ramírez-Bárcenas, A., Lanza-Gutiérrez, J. M., Peláez-Moreno, C., & López-Ongil, C. (2022). Bindi: Affective Internet of Things to combat gender-based violence. *IEEE Internet of Things Journal, 9*(21), 21174–21193. https://doi.org/10.1109/JIOT.2022.3177256
- Pueyo Centelles, R., Meseguer, R., Freitag, F., Baig Viñas, R., & Navarro, L. (2024). A minimalistic distance-vector routing protocol for LoRa mesh networks. *IEEE Access, 12*, 128941–128962. https://doi.org/10.1109/ACCESS.2024.3443605
- Durand, T. G., & Booysen, M. J. (2025). Performance evaluation of a mesh-topology LoRa network. *Sensors, 25*(5), 1602. https://doi.org/10.3390/s25051602
- Heltec Automation. (s. f.). *Wireless Stick Lite V3: Product overview*. https://wiki.heltec.org/docs/devices/open-source-hardware/esp32-series/lora-32/wireless-stick-lite/
- Falcon Triana, N. M. (2026). *SENTINEL: investigación UVM E01–E04* [Repositorio]. GitHub. https://github.com/mitchelfalcon/Sentinel_E01_E04

El repositorio público se consultó mediante navegador web; su README confirma los resultados históricos, existencia declarada de CSV originales y videos anteriores. No fue posible descargar sus archivos desde el entorno de generación (DNS sin acceso); las filas individuales nuevas no son reconstrucciones de las originales. El ancla `#video-demostrativo` aún no aparecía en el README consultado; se crea en la nueva versión, pendiente publicar y probar. No se valida la duración/contenido de los videos existentes.

## Diferenciación tecnológica
LoRa es modulación física CSS. LoRaWAN es una arquitectura/protocolo típicamente estrella de estrellas; una red mesh necesita reglas explícitas de rutas, TTL, deduplicación y ACK. IEEE 802.15.4 no equivale a LoRa ni acredita 15 km. Bindi documenta detección multimodal; no se afirma superioridad de SENTINEL. Pueyo Centelles et al. evalúan enrutamiento y métricas de tiempo de aire; Durand y Booysen estudian desempeño de malla. No importamos métricas de sus estudios como resultados propios. La NOM-151 es referencia de conservación documental, no certificación ni garantía probatoria. Consultar autoridad regulatoria competente y especialista RF sobre dispositivo, antena y condiciones aplicables antes de transmitir.
