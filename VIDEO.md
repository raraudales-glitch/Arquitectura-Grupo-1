# Guion de nuestro video — Grupo 1 (2:55)

Este es el guion que utilizaremos al grabar nuestra demostración. Antes de grabar preparamos las terminales y el navegador siguiendo `PRUEBAS.md`. Mostramos nuestros resultados reales y adaptamos lo que decimos a lo que aparezca en pantalla. Podemos recortar los tiempos muertos de recuperación sin ocultar los resultados.

| Tiempo | Qué mostramos | Lo que decimos |
|---|---|---|
| 0:00–0:25 | Nuestro diagrama y `docker compose ps` | Hola, somos el grupo 1. En nuestro proyecto desarrollamos una aplicación segmentada, escalable y monitoreada con Docker. Usamos nginx para conectar la DMZ con nuestra red interna, tres réplicas de Flask que comparten Redis, Uptime Kuma para el monitoreo y Netshoot para nuestras pruebas de red. |
| 0:25–0:45 | Seis peticiones curl | Ahora realizamos seis peticiones a nuestro proxy en el puerto 8010. Observamos cómo cambia el hostname entre nuestras réplicas y aumenta el contador de visitas, porque todas utilizan la misma base de datos Redis. |
| 0:45–1:10 | Detenemos una réplica y repetimos curl | Para demostrar la alta disponibilidad detenemos una de nuestras réplicas. Comprobamos que las otras siguen atendiendo las solicitudes con código 200. Esto demuestra la tolerancia a fallos de nuestra capa API. Ahora restauramos las tres réplicas. |
| 1:10–1:30 | Detenemos todas las API y ejecutamos curl | Ahora detenemos todas nuestras API. Obtenemos un error 502 Bad Gateway porque nginx sigue funcionando, pero ya no tiene un backend disponible. Luego restauramos nuestro servicio. |
| 1:30–1:50 | Ping redis y curl proxy desde Netshoot | Desde nuestro cliente en la DMZ comprobamos que no podemos acceder directamente a Redis, pero sí a nuestro proxy. De esta manera demostramos el aislamiento de nuestras redes. |
| 1:50–2:05 | `docker compose exec api id` | También configuramos nuestras API para que funcionen con un usuario sin privilegios. Como podemos observar, su UID es diferente de cero, por lo que no se ejecutan como root. |
| 2:05–2:30 | Carga, docker stats y Uptime Kuma | Limitamos cada réplica a media CPU y 256 MiB de memoria. Con docker stats observamos el consumo durante la carga y con Uptime Kuma comprobamos la disponibilidad de nuestro proxy. |
| 2:30–2:45 | Compose sin interpolar y comprobación de secretos | Protegemos nuestro Redis con una contraseña que obtenemos del archivo .env. No publicamos este archivo en GitHub; únicamente compartimos la plantilla .env.example. |
| 2:45–2:55 | Nuestro README y conclusión | Concluimos que nuestro despliegue en una máquina virtual sería IaaS porque nosotros administramos el sistema operativo, Docker y los datos. Somos el grupo 1. Muchas gracias. |

Después de grabar, publicamos nuestro video como no listado en YouTube o con acceso mediante enlace en Drive o OneDrive. Añadimos el enlace a nuestro README y verificamos su duración y acceso antes de entregar.

## Nuestra entrega individual en Canvas

**Grupo:** 1

**Repositorio público de nuestro grupo:** [URL REAL DE GITHUB]

**Video de nuestro proyecto:** [URL REAL DEL VIDEO]

**Nuestros integrantes:**
- Raúl Andrés Raudales García
- Gustavo Adolfo Siu Márquez
- Astrid Lizbeth Castellanos Pineda
- Stanley Lemuel Goff Sterbroock
