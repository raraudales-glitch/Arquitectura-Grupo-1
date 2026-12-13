# Nuestras pruebas y evidencias — Grupo 1

Realizamos nuestras ocho pruebas el 13 de diciembre de 2026 desde Windows PowerShell con Docker Desktop. Utilizamos los puertos 8010 y 3011 y ejecutamos los comandos desde la raíz del proyecto. Empleamos `curl.exe` para evitar el alias de PowerShell. En las siguientes secciones documentamos los comandos utilizados y los resultados reales; al repetirlos, los hostnames, el contador y las métricas pueden cambiar. Las capturas se mantienen originales.

## Nuestros integrantes

- Raúl Andrés Raudales García
- Gustavo Adolfo Siu Márquez
- Astrid Lizbeth Castellanos Pineda
- Stanley Lemuel Goff Sterbroock

## 1. Servicios en ejecución

```powershell
Clear-Host
docker compose ps
```

**Resultado observado:** Observamos los siete contenedores en ejecución, con tres réplicas de Flask en estado `healthy`. Redis y Uptime Kuma también aparecen saludables. Solo publicamos nginx (8010) y Uptime Kuma (3011); los puertos 8000 y 6379 que muestra Compose son internos, no están publicados en el host. Así comprobamos nuestro despliegue de varias capas.

![Nuestros siete contenedores en ejecución](evidencias/01%20servicios%20en%20ejecucion.png)

## 2. Balanceo de carga

```powershell
Clear-Host
1..6 | ForEach-Object {
    Write-Host "`nPeticion $_" -ForegroundColor Cyan
    curl.exe -i http://localhost:8010/
}
```

**Resultado observado:** Obtuvimos seis respuestas HTTP 200. Nginx distribuyó dos peticiones a cada réplica mediante round robin y el contador compartido de Redis aumentó de 1 a 6. Demostramos el escalamiento horizontal y la distribución del trabajo entre nuestras réplicas.

| Petición | Hostname | Visitas | HTTP |
|---:|---|---:|---:|
| 1 | `a141d449f020` | 1 | 200 |
| 2 | `d71195af86de` | 2 | 200 |
| 3 | `5b2e05605bcf` | 3 | 200 |
| 4 | `a141d449f020` | 4 | 200 |
| 5 | `d71195af86de` | 5 | 200 |
| 6 | `5b2e05605bcf` | 6 | 200 |

![Nuestras seis respuestas HTTP 200 con tres hostnames](evidencias/02%20balanceo%20de%20carga.png)

## 3. Alta disponibilidad de la capa API

```powershell
Clear-Host
docker stop examen-docker-api-1
docker compose ps -a
Start-Sleep -Seconds 10
1..6 | ForEach-Object {
    Write-Host "`nPeticion $_" -ForegroundColor Cyan
    curl.exe -i http://localhost:8010/
}
```

**Resultado observado:** Detuvimos `examen-docker-api-1` (estado `Exited (0)`). Las dos réplicas restantes siguieron saludables y atendieron las seis peticiones con HTTP 200. Los hostnames `d71195af86de` y `5b2e05605bcf` se alternaron y el contador aumentó de 7 a 12. Demostramos tolerancia a fallos de la capa API, no redundancia completa del sistema: nginx y Redis son puntos únicos de fallo.

![Una API detenida y seis respuestas exitosas](evidencias/03%20alta%20disponibilidad.png)

Dejamos la primera réplica detenida para continuar inmediatamente con la prueba 4.

## 4. Caída total y recuperación

```powershell
Clear-Host
docker compose stop api
docker compose ps -a
Start-Sleep -Seconds 10
curl.exe -i --max-time 30 http://localhost:8010/
```

**Resultado observado:** Detuvimos nuestras tres API y comprobamos que nginx, Redis, Uptime Kuma y Netshoot seguían activos. Obtuvimos `HTTP/1.1 502 Bad Gateway`, el resultado esperado porque nginx no tenía un backend Flask disponible.

![Nuestras tres API detenidas](evidencias/04%20caida%20total%20contenedores.png)

![Respuesta HTTP 502 de nginx](evidencias/04%20caida%20total%20error%20502.png)

### Recuperación del servicio

```powershell
docker compose start api
Start-Sleep -Seconds 15
docker compose ps
```

Restauramos las tres API y volvieron a `healthy`. En la siguiente prueba confirmamos HTTP 200 y la continuidad del contador.

![Nuestras tres réplicas recuperadas](evidencias/04%20recuperacion.png)


## 5. Aislamiento de red

```powershell
Clear-Host
Write-Host "PRUEBA 5 - GRUPO 1" -ForegroundColor Cyan
Write-Host "`nAcceso a Redis desde la DMZ:" -ForegroundColor Yellow
docker compose exec cliente ping -c 4 -W 2 redis
Write-Host "`nAcceso al proxy desde la DMZ:" -ForegroundColor Yellow
docker compose exec cliente curl -i --max-time 15 http://proxy/
```

**Resultado observado:** Desde Netshoot, el ping a Redis devolvió `Name does not resolve`, mientras que el proxy respondió HTTP 200 con `visitas: 13`. Verificamos el aislamiento por nombre solicitado en la rúbrica y la recuperación de nuestra aplicación. Nuestra red interna tiene `internal: true` y Redis no comparte la DMZ.

![Redis no resuelve desde DMZ y nginx responde 200](evidencias/05%20aislamiento%20de%20red.png)

## 6. Usuario sin privilegios

```powershell
Clear-Host
Write-Host "PRUEBA 6 - GRUPO 1" -ForegroundColor Cyan
1..3 | ForEach-Object {
    Write-Host "`nReplica API $_" -ForegroundColor Yellow
    docker compose exec --index $_ api id
}
```

**Resultado observado:** Las tres API devolvieron `uid=10001(appuser) gid=10001(appuser) groups=10001(appuser)`. Aplicamos el principio de mínimo privilegio al ejecutar nuestro servicio con un usuario distinto de root.

![UID y GID 10001 en las tres réplicas](evidencias/06%20usuario%20sin%20privilegios.png)

## 7. Límites de recursos y monitoreo

```powershell
Clear-Host
Write-Host "PRUEBA 7 - GRUPO 1" -ForegroundColor Cyan
1..3 | ForEach-Object {
    Write-Host "`nReplica API $_" -ForegroundColor Yellow
    docker inspect "examen-docker-api-$_" --format 'CPU: {{.HostConfig.NanoCpus}} | Memoria: {{.HostConfig.Memory}}'
}
```

**Resultado observado:** En cada API observamos `NanoCpus=500000000` y `Memory=268435456` bytes, equivalentes a 0.5 CPU y 256 MiB. Nuestras tres réplicas tienen un límite agregado de 1.5 CPU y 768 MiB.

![Límites de CPU y RAM configurados](evidencias/07a%20limites%20recursos.png)

### 7b. Docker Stats bajo carga

Primero enviamos 1000 peticiones con el siguiente comando:

```powershell
1..1000 | ForEach-Object {
    curl.exe -s http://localhost:8010/ | Out-Null
}
```

Después generamos carga continua en una terminal para poder observar las estadísticas simultáneamente:

```powershell
while ($true) { curl.exe -s --max-time 5 http://localhost:8010/ | Out-Null }
```

En una segunda terminal ejecutamos:

```powershell
docker stats examen-docker-api-1 examen-docker-api-2 examen-docker-api-3
```

| Réplica | CPU observada | Memoria utilizada | Límite | Uso de memoria |
|---|---:|---:|---:|---:|
| API 1 | 1.78% | 48.06 MiB | 256 MiB | 18.77% |
| API 2 | 1.48% | 47.82 MiB | 256 MiB | 18.68% |
| API 3 | 1.41% | 47.6 MiB | 256 MiB | 18.59% |

Observamos un consumo total de 143.48 MiB de los 768 MiB disponibles como límites agregados. Estos valores representan una muestra puntual bajo nuestra carga, no una prueba de saturación de CPU. La captura original también muestra un error de sintaxis de PowerShell por una llave adicional después del primer bucle; lo corregimos con el bucle continuo. No afecta la lectura de Docker Stats. Detenemos ambos comandos con `Ctrl+C`.

![Generación de carga y Docker Stats simultáneos](evidencias/07b%20docker%20stats.png)

### 7c. Uptime Kuma

Accedimos a `http://localhost:3011`, seleccionamos SQLite y creamos una cuenta local. Configuramos nuestro monitor con estos parámetros:

| Campo | Valor |
|---|---|
| Tipo | HTTP(s) |
| Nombre | Proxy Nginx - Grupo 1 |
| URL | `http://proxy/` |
| Método | GET |
| Intervalo | 20 segundos |
| Reintentos | 2 |
| Intervalo de reintento | 20 segundos |
| Tiempo de espera | 16 segundos |
| Códigos aceptados | 200–299 |

Nuestro monitor mostró estado **Funcional**, respuesta HTTP 200, latencia actual de 4 ms, promedio de 4.67 ms y disponibilidad del 100% durante las primeras comprobaciones. No interpretamos ese porcentaje como un historial real de 24 horas, 30 días o un año. La ruta `/` verifica el recorrido nginx → Flask → Redis e incrementa el contador de visitas. Aplicamos monitoreo de disponibilidad y observación de recursos de nuestro sistema.

![Nuestro monitor en verde con respuesta 200 OK](evidencias/07c%20uptime%20kuma.png)


## 8. Protección de secretos

```powershell
Clear-Host
Write-Host "PRUEBA 8 - GRUPO 1" -ForegroundColor Cyan
Write-Host "`nVariables en Docker Compose:" -ForegroundColor Yellow
docker compose config --no-interpolate | Select-String 'REDIS_PASSWORD|requirepass'
Write-Host "`nExistencia del archivo .env:" -ForegroundColor Yellow
Test-Path .env
Write-Host "`nConfiguracion de Git:" -ForegroundColor Yellow
Get-Content .gitignore
Write-Host "`nRedis SIN autenticacion:" -ForegroundColor Yellow
docker compose exec -T redis sh -c 'unset REDISCLI_AUTH; redis-cli ping'
Write-Host "`nRedis CON autenticacion:" -ForegroundColor Yellow
docker compose exec -T redis redis-cli ping
```

**Resultado observado:** Comprobamos que Compose referencia `REDIS_PASSWORD` mediante una variable, que `.env` existe y que `.gitignore` lo excluye. Redis devolvió `NOAUTH Authentication required.` cuando quitamos `REDISCLI_AUTH` únicamente del proceso de prueba, y `PONG` cuando usamos la autenticación configurada. Nuestra contraseña real no aparece en la evidencia. El primer intento sin quitar `REDISCLI_AUTH` devolvió `PONG` porque el cliente se autenticaba automáticamente; corregimos ese procedimiento.

![Variables sin interpolar, exclusión de .env y autenticación Redis](evidencias/08%20proteccion%20de%20secretos.png)

Antes de publicar, verificamos también que Git no incluya `.env` (control pendiente de efectuar en el repositorio definitivo). No mostramos `docker compose config` sin filtrado en capturas ni en el video, porque puede revelar la contraseña.

## Verificación antes de publicar (pendiente)

Inicializamos Git si aún no existe un repositorio, comprobamos las exclusiones y revisamos los archivos preparados antes de hacer commit:

```powershell
git init
git check-ignore .env
git add .
git status --short
git diff --cached --name-only
```

Confirmamos que `.env` esté ignorado y ausente de los archivos preparados e historial. Si detectamos que fue incluido, no publicamos hasta corregirlo y rotar cualquier secreto expuesto. Conservamos `.env.example` como plantilla pública. Creamos un repositorio público en GitHub, completamos los enlaces y verificamos que el video sea accesible desde una ventana privada. Estos pasos de publicación todavía no forman parte de las ocho pruebas ejecutadas.
