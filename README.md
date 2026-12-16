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


## Tercera fase: generador de vídeo mediante código

Se ha añadido un prototipo de renderizado en la nube con Remotion y React. Genera un vídeo vertical de 30 segundos (1080 × 1920), con seis escenas animadas, cambios visuales rítmicos aproximadamente cada 0,3 segundos, textos cinéticos, impactos, flashes, cámara dinámica, narración acelerada y una base electrónica original a 120 BPM. El render se ejecuta en GitHub Actions, no en el ordenador del usuario.

### Probar el primer vídeo

1. Abre **Actions** en el repositorio.
2. Selecciona **TikTok Autopilot - Generate demo video**.
3. Pulsa **Run workflow**.
4. Espera a que termine el render. El vídeo se enviará al chat del bot de Telegram.
5. También estará disponible como artefacto de Actions durante 7 días.

Requisitos: deben seguir configurados los secretos `GEMINI_API_KEY` y `TELEGRAM_BOT_TOKEN`. Este prototipo usa una narración de demostración y escenas diseñadas mediante código; todavía no analiza automáticamente vídeos de referencia ni genera escenas fotorrealistas con un modelo de vídeo. La banda sonora es ambiental y se genera mediante código; no es una canción comercial. Las escenas de esta primera prueba son motion graphics con profundidad visual, no generación fotorrealista ni 3D avanzado. Los renders están sujetos a los límites gratuitos de GitHub Actions y Edge TTS es un servicio externo cuya disponibilidad puede cambiar.


## Cuarta fase: vídeo generado desde tendencias

El workflow **TikTok Autopilot - Generate trend-based video** hace el proceso completo: lee el feed público de Google Trends España, Gemini selecciona un tema actual, escribe un guion específico, crea seis escenas y rótulos rápidos, Remotion renderiza el vídeo vertical y Telegram recibe el MP4. Ya no utiliza el guion fijo del vídeo de demostración.

1. Abre Actions.
2. Ejecuta **TikTok Autopilot - Generate trend-based video**.
3. Revisa en Telegram la tendencia seleccionada y el vídeo final.

Google Trends es una señal de actualidad, no una lista oficial de tendencias internas de TikTok. La selección puede no coincidir con el contenido más viral de TikTok en ese momento.


## Mejora del montaje: ilustraciones específicas y efectos puntuales

El workflow **TikTok Autopilot - Generate trend-based video** ahora pide seis ilustraciones SVG originales y distintas a Gemini, una por escena, y las incorpora realmente al vídeo. Ya no reutiliza los orbes genéricos del prototipo anterior. El montaje usa movimiento de cámara suave, diez rótulos en momentos narrativos destacados y unos pocos efectos de sonido puntuales; no cambia texto ni lanza flashes cada 0,3 segundos. La voz tiene una velocidad más moderada.

Importante: las imágenes son ilustraciones vectoriales generadas para cada tendencia, no clips de vídeo fotorrealistas. Si una ilustración no se genera correctamente, el proceso falla en lugar de sustituirla silenciosamente por el visual genérico anterior. Para probar la versión mejorada, ejecuta únicamente **TikTok Autopilot - Generate trend-based video**.


## Prototipo visual: personajes de plastilina 2.5D

Se ha añadido una composición independiente llamada **ClayPrototype**, sin modificar el vídeo de tendencias. Muestra dos personajes humanoides con aspecto artesanal de plastilina, textura irregular simulada, sombras, volumen, movimientos de brazos y piernas, parpadeos, bocas animadas y bocadillos de diálogo sobre un escenario con capas y profundidad.

### Probarlo

1. Abre **Actions**.
2. Selecciona **TikTok Autopilot - Clay animation prototype**.
3. Pulsa **Run workflow**.
4. El vídeo de prueba (15 segundos) se enviará al chat de Telegram del bot y también quedará como artefacto durante 7 días.

Es una primera prueba visual hecha con formas y animación por código; no utiliza un modelo generativo de vídeo ni personajes 3D reales. Sirve para validar la dirección artística y el tipo de movimiento antes de integrarlo en el generador de tendencias.


## Aprobación desde Telegram

Las propuestas de **Trend scout** y las ideas del workflow **Generate trend-based video** ahora incluyen botones de Telegram:

- **Me gusta**: acepta la idea. En el generador de tendencias, continúa con la creación y el render del vídeo.
- **Prefiero otra**: descarta la propuesta de esa sesión y solicita otra idea de un contexto diferente (hasta tres intentos).
- **Cancelar**: detiene esa ejecución sin renderizar ni guardar el concepto como vídeo utilizado.

El generador de tendencias no añade la idea al historial de conceptos usados hasta que ha sido aprobada y se ha preparado el vídeo. El prototipo de plastilina también pide una valoración al terminar de enviarlo.

**Importante:** GitHub Actions no mantiene el bot encendido permanentemente. La ejecución espera tu respuesta durante un máximo de 15 minutos; si no pulsas ningún botón, se detiene automáticamente. Los botones funcionan en el chat del bot mientras esa ejecución siga activa. En Trend scout, aprobar confirma que te gusta la propuesta, pero no inicia por sí solo el workflow de renderizado.
