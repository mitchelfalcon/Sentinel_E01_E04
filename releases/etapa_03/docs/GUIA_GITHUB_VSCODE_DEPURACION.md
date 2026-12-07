# GitHub y VS Code · publicación segura Etapa 3

## 1. Preparación
Instala Git, Python 3.10–3.13 (preferible 3.11/3.12) y Visual Studio Code. En Kali: `sudo apt update && sudo apt install git python3 python3-venv python3-pip`. En Windows instala Python desde python.org, Git for Windows y VS Code. No borres tu repositorio actual ni los originales.

Abre terminal en la carpeta extraída `Sentinel_E01_E04`; ejecuta:

Kali:
```bash
bash env/setup_kali.sh --uhd8k --check-http
```
Windows PowerShell:
```powershell
Set-Location 'C:\ruta\Sentinel_E01_E04'
powershell -NoProfile -ExecutionPolicy Bypass -File .\env\setup_windows.ps1 --uhd8k --check-http
```
Windows CMD:
```bat
cd /d C:\ruta\Sentinel_E01_E04
env\setup_windows.bat --uhd8k --check-http
```
En VS Code, `code .`; Ctrl+Shift+P → Python: Select Interpreter → `.venv_sentinel`. La ejecución local aquí se realizó en Linux con Python del entorno disponible, no en Windows; comprueba el entorno de tu equipo. Si Python 3.10 usa requirements-py310.txt. Instala dependencias con internet disponible. Los resultados nuevos deben diferir de los históricos si el algoritmo cambia.

## 2. Actualizar repo EXISTENTE sin sobrescribir historia
En otra carpeta (no dentro del ZIP extraído):
```bash
git clone https://github.com/mitchelfalcon/Sentinel_E01_E04.git Sentinel_repo
cd Sentinel_repo
git status
git switch -c etapa3-auditada
```
Copia el contenido de la carpeta entregada a un **subdirectorio nuevo** `etapa3/` dentro de `Sentinel_repo/`, sin eliminar los archivos existentes. Conserva los CSV de `data/observados/` y el código original del repo. Compara con los CSV nuevos: NO reemplazar originales por sintéticos. Copia el texto de `README.md` que necesites al README raíz, añadiendo manualmente `## Video demostrativo` y enlaces relativos `etapa3/...`; no borres secciones originales. Revisa que no se publiquen nombres/firmas de terceros no autorizados, datos sensibles, documentos privados ni rutas personales. Puedes excluir `etapa3/cartas_institucionales/*.pdf` y el archivo histórico si no están autorizados para difusión pública. No publicar claves ni datos de campo sensibles. Usa `git status --short` y revisa tamaño; GitHub bloquea archivos individuales >100 MB (usar Releases/LFS si procede y permitido). Evita `git push --force` y `git reset --hard`.
```bash
git add etapa3 README.md
git diff --cached --stat
git diff --cached -- README.md
git commit -m "SENTINEL etapa 3: auditoria, modelos y cartel"
git push -u origin etapa3-auditada
```
Abre Pull Request a main; revisa archivos y CI, luego merge cuando estés conforme. Git puede pedir autenticación por navegador o token; no pegues tokens en archivos. Si no hay permisos, revisa la cuenta. La rama nueva protege los originales. Si quieres usar raíz en vez de etapa3/, integra manualmente archivo por archivo tras comparar. NO copies a ciegas.

## 3. Verificar original y generar QR
Recupera del clone los CSV originales E01/E02 y el código de E04/E04-S con sus hashes/commit, siguiendo el README existente (`scripts/prepare_offline.sh`, `scripts/run_all_offline.sh`, `scripts/verify_data_integrity.py`). Conserva versiones y coteja resultados, no reconstruyas filas. Ejecuta dentro de `etapa3`:
```bash
python scripts/generar_y_verificar_qr.py --check-http
python -m unittest discover -s tests -v
```
Lee `qr/estado_verificacion_local.json`; un 200 de la página no verifica video ni fragmento. Abre en sesión privada el repo y la sección `#video-demostrativo`, escanea ambos QR desde impresión, prueba el video. El video de 60 s debe grabarse y publicarse; no basta el guion. Si el ancla raíz cambia, ajusta TARGETS y regenera; actualiza el cartel desde HTML.

## 4. Entregables
Cartel: `cartel/SENTINEL_Cartel_Final_Etapa3.pdf` (una página, reconstrucción HTML 90 × 120 cm propuesta; confirmar medidas oficiales). Whitepaper: `docs/SENTINEL_Whitepaper_Final_Etapa3.pdf`, con integración y anexo fuente histórico. Gráficos: `figuras/*.svg`, `.pdf`, `.png` y `_8K.png`. Valida que logos/ODS/plantilla estén autorizados para el evento. Archivos históricos NO constituyen versión para imprimir.
