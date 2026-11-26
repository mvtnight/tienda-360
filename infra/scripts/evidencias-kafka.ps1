param(
    [string]$Container = "pedidos360-kafka-1",
    [string]$BackendContainer = "pedidos360-backend-1",
    [string]$Bootstrap = "localhost:9092",
    [int]$WaitSeconds = 12,
    [switch]$SkipDltDemo,
    [string]$OutDir = ""
)

# ============================================================================
# EVIDENCIAS KAFKA - Pedidos360 (EP5)
# Captura la topologia (2 topicos + 2 DLT: particiones, replicas, retencion y
# cleanup policy), los consumer groups, publica un evento de cada flujo,
# confirma el procesamiento en los logs del backend y demuestra el DLT tras los
# reintentos del consumidor (marca FORZAR_KAFKA_DLT).
#
# USO:
#   docker compose up -d   (desde la raiz: levanta Kafka + zookeeper + kafka-ui + backend)
#   powershell -ExecutionPolicy Bypass -File infra\scripts\evidencias-kafka.ps1
#   ... -SkipDltDemo            -> no fuerza el fallo
#   ... -OutDir "docs\evidencias\kafka" -> carpeta destino
# ============================================================================

$ErrorActionPreference = "Continue"

if (-not $OutDir) {
    $OutDir = Join-Path $PSScriptRoot "..\..\docs\evidencias\kafka-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
}
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

function Kafka {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$KafkaArgs)
    # Kafka CLI escribe informacion como "Processed a total of N messages" en
    # stderr; con 2>&1 PowerShell lo convierte en ErrorRecord. Solo nos interesa
    # stdout (los datos que se parsean para las evidencias).
    $resultado = & docker exec $Container @KafkaArgs 2>&1 |
        Where-Object { $_ -is [string] } | Out-String
    return $resultado
}

function EstadoDeTopic {
    param([string]$Nombre)
    $desc = Kafka kafka-topics --bootstrap-server $Bootstrap --describe --topic $Nombre
    $cabecera = ($desc -split "`n" | Where-Object { $_ -match '^Topic:' } | Select-Object -First 1)
    $particiones = 0; $replicas = 0; $configs = @{}
    if ($cabecera -match 'PartitionCount:\s*(\d+)') { $particiones = [int]$Matches[1] }
    if ($cabecera -match 'ReplicationFactor:\s*(\d+)') { $replicas = [int]$Matches[1] }
    if ($cabecera -match 'Configs:\s*(.*)') {
        foreach ($par in ($Matches[1].Trim() -split ',')) {
            if ($par -match '^([^=]+)=(.*)$') { $configs[$Matches[1].Trim()] = $Matches[2].Trim() }
        }
    }
    $retencion = 0
    if ($configs.ContainsKey("retention.ms")) { $retencion = [long]$configs["retention.ms"] }
    $cleanup = if ($configs.ContainsKey("cleanup.policy")) { $configs["cleanup.policy"] } else { "-" }
    return [pscustomobject]@{
        name = $Nombre
        partitions = $particiones
        replicationFactor = $replicas
        retentionMs = $retencion
        cleanupPolicy = $cleanup
        descripcion = $cabecera.Trim()
    }
}

function OffsetFinal {
    param([string]$Nombre)
    $salida = Kafka kafka-run-class kafka.tools.GetOffsetShell --bootstrap-server $Bootstrap --topic $Nombre --time -1
    $offsets = @()
    foreach ($linea in ($salida -split "`n")) {
        if ($linea -match ':(\d+)\s*$') { $offsets += [long]$Matches[1] }
    }
    if ($offsets.Count -eq 0) { return 0 }
    return ($offsets | Measure-Object -Sum).Sum
}

Write-Host "`n=== EVIDENCIAS KAFKA (EP5) ===" -ForegroundColor Cyan
Write-Host "Broker : $Bootstrap  (container: $Container)" -ForegroundColor Gray
Write-Host "OUT    : $OutDir`n" -ForegroundColor Gray

# --- 1) Disponibilidad del broker --------------------------------------------
$estaCorriendo = & docker ps --filter "name=$Container" --format "{{.Names}}" 2>&1
if (-not ($estaCorriendo -match $Container)) {
    Write-Host "[!!] No se pudo encontrar el contenedor $Container . Levanta el stack:" -ForegroundColor Red
    Write-Host "     docker compose up -d   (desde la raiz del repo)" -ForegroundColor Yellow
    exit 1
}
$topicsRaw = Kafka kafka-topics --bootstrap-server $Bootstrap --list
Write-Host ("[OK] Broker disponible. Topicos: {0}" -f (($topicsRaw -split "`n" | Where-Object { $_.Trim() } | Measure-Object).Count)) -ForegroundColor Green

# --- 2) Topologia: topicos, particiones, replicas, retencion, cleanup --------
$nombres = @(
    "pedidos360.pedido.eventos",
    "pedidos360.pedido.auditoria",
    "pedidos360.pedido.eventos.DLT",
    "pedidos360.pedido.auditoria.DLT"
)
$topics = @()
Write-Host "`n--- Topicos ---" -ForegroundColor Cyan
foreach ($nombre in $nombres) {
    $t = EstadoDeTopic -Nombre $nombre
    $topics += $t
    Write-Host ("  {0,-34} partitions={1} RF={2} retention={3}ms cleanup={4}" -f `
        $t.name, $t.partitions, $t.replicationFactor, $t.retentionMs, $t.cleanupPolicy) -ForegroundColor Gray
}

# --- 3) Consumer groups ------------------------------------------------------
$grupos = @()
$ids = Kafka kafka-consumer-groups --bootstrap-server $Bootstrap --list
Write-Host "`n--- Consumer groups ---" -ForegroundColor Cyan
foreach ($id in ($ids -split "`n" | Where-Object { $_.Trim() })) {
    $gid = $id.Trim()
    if (-not $gid) { continue }
    $desc = Kafka kafka-consumer-groups --bootstrap-server $Bootstrap --describe --group $gid --state
    $state = "-"; $members = 0
    foreach ($linea in ($desc -split "`n")) {
        if ($linea -match "^\s*$gid\s+") {
            $campos = $linea -split '\s+'
            if ($campos.Count -ge 5) { $state = $campos[4]; $members = [int]$campos[5] }
        }
    }
    $grupos += [pscustomobject]@{ groupId = $gid; state = $state; members = $members }
    Write-Host ("  {0,-26} state={1} members={2}" -f $gid, $state, $members) -ForegroundColor Gray
}

# --- 4) Publicacion en ambos topicos ----------------------------------------
$ahora = (Get-Date).ToUniversalTime().ToString("o")
$sufijo = Get-Date -Format 'HHmmss'
$pubs = @()
Write-Host "`n--- Publicacion de eventos ---" -ForegroundColor Cyan
$casos = @(
    @{
        topic = "pedidos360.pedido.eventos"
        tipo = "pedido.creado"
        estado = "RECIBIDO"
        pedidoId = [long]("88" + $sufijo)
        detalle = "evidencias-kafka.ps1 / flujo analitica"
        servicio = "StreamAnaliticaService"
        tag = "kafka-analitica"
    },
    @{
        topic = "pedidos360.pedido.auditoria"
        tipo = "pedido.estado"
        estado = "DESPACHADO"
        pedidoId = [long]("99" + $sufijo)
        detalle = "evidencias-kafka.ps1 / flujo auditoria"
        servicio = "AuditoriaStreamService"
        tag = "kafka-auditoria"
    }
)
foreach ($c in $casos) {
    $evento = @{
        tipo = $c.tipo; pedidoId = $c.pedidoId; cliente = "Evidencia Kafka"
        email = "evidencia@acme.com"; estado = $c.estado; total = 15000
        ocurridoEn = $ahora; detalle = $c.detalle
    } | ConvertTo-Json -Compress
    "$($c.pedidoId)|$evento" | & docker exec -i $Container kafka-console-producer `
        --bootstrap-server $Bootstrap --topic $c.topic `
        --property parse.key=true --property key.separator='|' 2>&1 | Out-Null
    $pubs += [pscustomobject]@{
        topic = $c.topic; key = [string]$c.pedidoId; tipo = $c.tipo
        pedidoId = $c.pedidoId; detalle = $c.detalle; ocurridoEn = $ahora
    }
    Write-Host ("  publicado en '{0}' key={1}" -f $c.topic, $c.pedidoId) -ForegroundColor Green
}

# --- 5) Consumo real por los @KafkaListener (logs del backend) --------------
Start-Sleep -Seconds 5
$logs = & docker logs --since 3m $BackendContainer 2>&1 | Out-String
$consumo = @()
foreach ($c in $casos) {
    $lineas = @($logs -split "`n" | Where-Object { $_ -match $c.tag -and $_ -match [string]$c.pedidoId } | ForEach-Object { $_.Trim() })
    $consumo += [pscustomobject]@{
        topic = $c.topic; servicio = $c.servicio; pedidoId = $c.pedidoId
        procesado = ($lineas.Count -gt 0); log = ($lineas | Select-Object -Last 1)
    }
    $estado = if ($lineas.Count -gt 0) { "OK" } else { "sin confirmar" }
    Write-Host ("  {0,-26} {1}" -f $c.tag, $estado) -ForegroundColor $(if ($lineas.Count -gt 0) { "Green" } else { "Yellow" })
}

# --- 6) Demo DLT: fallo del consumidor -> reintentos -> topico .DLT ----------
$dlt = $null
if (-not $SkipDltDemo) {
    Write-Host "`n--- Demo DLT (FORZAR_KAFKA_DLT) ---" -ForegroundColor Cyan
    $dltTopic = "pedidos360.pedido.eventos.DLT"
    $antes = OffsetFinal -Nombre $dltTopic
    $pedidoFallo = [long]("77" + $sufijo)
    $eventoFallo = @{
        tipo = "pedido.cancelado"; pedidoId = $pedidoFallo; cliente = "Evidencia DLT"
        email = "dlt@acme.com"; estado = "CANCELADO"; total = 999.99
        ocurridoEn = $ahora; detalle = "FORZAR_KAFKA_DLT - evidencias-kafka.ps1"
    } | ConvertTo-Json -Compress
    "$pedidoFallo|$eventoFallo" | & docker exec -i $Container kafka-console-producer `
        --bootstrap-server $Bootstrap --topic "pedidos360.pedido.eventos" `
        --property parse.key=true --property key.separator='|' 2>&1 | Out-Null
    Write-Host "  Evento publicado; esperando ${WaitSeconds}s (3 reintentos x 1s + recoverer)..." -ForegroundColor Gray
    $despues = $antes
    for ($i = 0; $i -lt $WaitSeconds; $i++) {
        Start-Sleep -Seconds 1
        $despues = OffsetFinal -Nombre $dltTopic
        if ($despues -gt $antes) { break }
    }
    $mensajeDlt = ""
    if ($despues -gt $antes) {
        $mensajeDlt = Kafka kafka-console-consumer --bootstrap-server $Bootstrap --topic $dltTopic `
            --partition 0 --offset $antes --max-messages 1 --timeout-ms 15000
    }
    $ok = ($despues -gt $antes) -and ($mensajeDlt -match [string]$pedidoFallo)
    $dlt = [pscustomobject]@{
        topic = $dltTopic; pedidoId = $pedidoFallo; offsetAntes = $antes
        offsetDespues = $despues; ok = $ok; mensaje = $mensajeDlt.Trim()
    }
    Write-Host ("  [OK] mensaje en '{0}' (offset {1} -> {2})" -f $dltTopic, $antes, $despues) -ForegroundColor $(if ($ok) { "Green" } else { "Yellow" })
    if ($mensajeDlt.Trim()) { Write-Host ("  {0}" -f $mensajeDlt.Trim()) -ForegroundColor Gray }
} else {
    Write-Host "`n[-] Demo DLT omitida (-SkipDltDemo)" -ForegroundColor Yellow
}

# --- 7) Chequeo HTTP del stack ----------------------------------------------
$urls = @(
    "http://localhost:4200/", "http://localhost:8085/bff/pedidos",
    "http://localhost:8090/health", "http://localhost:8091/health", "http://localhost:8086/"
)
$http = @()
Write-Host "`n--- Endpoints HTTP ---" -ForegroundColor Cyan
foreach ($url in $urls) {
    $codigo = curl.exe -s -m 8 -o NUL -w "%{http_code}" $url 2>$null
    $http += [pscustomobject]@{ url = $url; status = [string]$codigo }
    Write-Host ("  {0,-42} {1}" -f $url, $codigo) -ForegroundColor Gray
}

# --- 8) Resumen markdown + JSON ---------------------------------------------
$dltMd = if ($dlt) {
    "- topico=$($dlt.topic) offset $($dlt.offsetAntes) -> $($dlt.offsetDespues) ok=$($dlt.ok)`n- payload: $($dlt.mensaje)"
} else {
    "- demo omitida (-SkipDltDemo)"
}
$md = Join-Path $OutDir "resumen.md"
@"
# Evidencias Kafka - $(Get-Date -Format 'yyyy-MM-dd HH:mm')

Broker: ``$Bootstrap`` (contenedor ``$Container``, Docker Compose).
RabbitMQ sigue siendo la mensajeria transaccional; Kafka agrega el stream de
analitica y auditoria sin modificar la integracion previa.

## Topicos (particiones / replicas / retencion / cleanup)
$((($topics | ForEach-Object { "- ``$($_.name)`` particiones=$($_.partitions) RF=$($_.replicationFactor) retention=$($_.retentionMs)ms cleanup=$($_.cleanupPolicy)" }) -join "`n"))

## Consumer groups
$((($grupos | ForEach-Object { "- ``$($_.groupId)`` state=$($_.state) members=$($_.members)" }) -join "`n"))

## Publicacion de eventos (DTO tipado, clave = pedidoId)
$((($pubs | ForEach-Object { "- $($_.topic) [$($_.tipo)] key=$($_.key) pedidoId=$($_.pedidoId)" }) -join "`n"))

## Consumo real (@KafkaListener -> servicios de dominio)
$((($consumo | ForEach-Object { "- $($_.servicio) pedidoId=$($_.pedidoId) procesado=$($_.procesado) :: $($_.log)" }) -join "`n"))

## Errores / reintentos / DLT
$dltMd

## Endpoints HTTP
$((($http | ForEach-Object { "- $($_.url) -> $($_.status)" }) -join "`n"))

Reproducible con: ``powershell -ExecutionPolicy Bypass -File infra\scripts\evidencias-kafka.ps1``
"@ | Set-Content -Path $md -Encoding UTF8

$meta = [ordered]@{
    generatedAt = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
    bootstrapServers = $Bootstrap
    topics = $topics
    consumerGroups = $grupos
    publicaciones = $pubs
    consumo = $consumo
    dlt = $dlt
    http = $http
}
$jsonFile = Join-Path $OutDir "resumen.json"
[System.IO.File]::WriteAllText($jsonFile, ($meta | ConvertTo-Json -Depth 8), (New-Object System.Text.UTF8Encoding($false)))

Write-Host "`nCarpeta de evidencias: $OutDir" -ForegroundColor Green
Write-Host "resumen.md + resumen.json generados" -ForegroundColor Green
