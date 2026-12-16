# TikTok Autopilot

Proyecto experimental para automatizar la preparación de vídeos de TikTok.

## Primera prueba: Gemini + Telegram

1. En GitHub, abre **Actions**.
2. Selecciona **Test TikTok Autopilot connections**.
3. Pulsa **Run workflow** y confirma con el botón verde.
4. Espera a que termine. Si todo funciona, recibirás un mensaje de confirmación en Telegram.

## Secretos necesarios

En **Settings → Secrets and variables → Actions** deben existir:

- `GEMINI_API_KEY`
- `TELEGRAM_BOT_TOKEN`

No publiques estos valores ni los escribas en archivos del repositorio.

Esta primera prueba no crea ni publica vídeos. La publicación automática dependerá de las autorizaciones y limitaciones de la API oficial de TikTok.


## Segunda fase: análisis de tendencias

El workflow **TikTok Autopilot - Trend scout** consulta Google Trends España, envía las tendencias a Gemini y recibe por Telegram una propuesta de vídeo en español con gancho, guion y seis escenas con prompts visuales.

1. Abre **Actions**.
2. Selecciona **TikTok Autopilot - Trend scout**.
3. Pulsa **Run workflow**.
4. Espera el análisis y revisa la propuesta que llega por Telegram.

Esta fase prepara el concepto y los prompts; todavía no genera los clips ni publica en TikTok. Google Trends se utiliza como señal pública de actualidad, no como dato oficial de tendencias internas de TikTok.
