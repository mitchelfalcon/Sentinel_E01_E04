# Privacidad y ética del banco de pruebas

## Datos y consentimiento

Solo se utilizan identidades ficticias, alias sintéticos y datos de transporte autorizados. No registrar víctimas reales, nombres personales, teléfonos, caras, voces, biometría, ubicaciones domiciliarias, contraseñas Wi-Fi, claves WPA, tokens, credenciales ni direcciones IP públicas. Las direcciones MAC/IP capturadas deben anonimizarse y los pcap no deben publicarse preferentemente.

Todo estudio físico futuro requiere consentimiento informado, propósito definido, minimización de datos, reglas de retención, control de acceso y posibilidad de retirada. E05/E06 no representan datos físicos disponibles hasta que exista evidencia verificable.

## Seguridad técnica

Los servicios HTTP de laboratorio no están protegidos en tránsito ni diseñados para producción. SHA-256 no sustituye autenticación ni firmas; CRC32 no cifra ni protege integridad criptográfica. Una implementación real requiere cifrado autenticado, gestión segura de claves, protección contra repetición, controles de acceso, registro auditable y pruebas independientes.

## Límites institucionales y probatorios

E04 no invoca automáticamente servicios 911/C5; las alertas deben pasar por un operador y consola simulados. No declarar convenio institucional, interconexión ni intervención pública sin documentación verificable. El valor probatorio de cualquier registro lo determina la autoridad competente; la revisión técnica debe incluir criterios NOM-151 por profesional o PSC acreditado cuando corresponda.

## Material privado

El repositorio excluye `.env`, claves, secretos, datos locales, revisiones privadas, paquetes archivados y material institucional sensible. Las simulaciones no representan mediciones RF ni desempeño biométrico.
