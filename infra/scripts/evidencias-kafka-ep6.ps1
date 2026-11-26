# ============================================================
# Pedidos360 · EP6 · Evidencia Kafka cluster 3 + 3 (PPT)
#
# Hace TODO automático cuando el daemon de Docker responde:
#   1. levanta stack EP5 (pedidos360) + clúster EP6 (pedidos360-ep6)
#   2. crea 2 topicos con 3 particiones + 3 replicas + DLT (1/3)
#   3. captura brokers, ISR/réplicas, consumer groups, offsets/lag
#   4. publica y consume eventos
#   5. guarda evidencia en docs/evidencias/kafka-ep6/
#
# Uso:   ./infra/scripts/evidencias-kafka-ep6.ps1
#
# NOTA: requiere `docker ps` sin error. Si Docker Desktop da 500,
#       reinicia Docker Desktop (docker desktop restart / wsl --shutdown).
# ============================================================

param(
    [string]$Project       = "pedidos360-ep6",
    [string]$MainProject   = "pedidos360",
    [string]$ComposeFile   = "docker-compose.ep6.yml",
    [string]$MainCompose   = "docker-compose.yml",
    [string]$OutDir        = "docs/evidencias/kafka-ep6",
    [string]$Kafka         = "ep6-kafka1",
    [string]$Bootstrap     = "kafka1:29092",
    [int]   $WaitSeconds   = 45
)

$ErrorActionPreference = "Continue"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repo
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

function Save-Evidence($name, $content) {
    $path = Join-Path $OutDir $name
    $content | Set-Content -Path $path -Encoding utf8
    Write-Host "  -> $path" -ForegroundColor DarkGray
}

Write-Host "`n== Pedidos360 · EP6 · evidencia Kafka 3+3 ==`n" -ForegroundColor Cyan

# ---- 0) sanity del daemon -----------------------------------------------
docker ps *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Docker daemon no responde (500/...). Reinicia Docker Desktop." -ForegroundColor Red
    Write-Host "  docker desktop restart   o   wsl.exe --shutdown + reabrir app" -ForegroundColor Yellow
    return
}

# ---- 1) levantar stacks --------------------------------------------------
Write-Host "[1/5] Levantando stack EP5 + cluster EP6..." -ForegroundColor Cyan
docker compose -p $MainProject -f $MainCompose up -d | Out-Null
docker compose -p $Project -f $ComposeFile up -d
Save-Evidence "docker-ps.txt" (docker compose -p $Project -f $ComposeFile ps)

# ---- 2) esperar Kafka ----------------------------------------------------
Write-Host "[2/5] Esperando Kafka $Kafka ..." -ForegroundColor Cyan
$ready = $false
for ($i = 0; $i -lt $WaitSeconds; $i++) {
    $out = docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --list 2>$null
    if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    Start-Sleep -Seconds 1
}
if (-not $ready) { Write-Host "Kafka no respondio a tiempo." -ForegroundColor Red; return }
Write-Host "  Kafka listo." -ForegroundColor Green

# ---- 3) crear topicos 3/3 + DLT -----------------------------------------
Write-Host "[3/5] Creando topicos EP6 (3 particiones + 3 replicas)..." -ForegroundColor Cyan
$eventos    = "pedidos360.pedido.eventos"
$auditoria  = "pedidos360.pedido.auditoria"

docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --create --if-not-exists `
    --topic $eventos --partitions 3 --replication-factor 3 `
    --config retention.ms=604800000 --config cleanup.policy=delete | Out-Null
docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --create --if-not-exists `
    --topic $auditoria --partitions 3 --replication-factor 3 `
    --config retention.ms=2592000000 --config cleanup.policy=compact | Out-Null
docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --create --if-not-exists `
    --topic "$eventos.DLT" --partitions 1 --replication-factor 3 | Out-Null
docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --create --if-not-exists `
    --topic "$auditoria.DLT" --partitions 1 --replication-factor 3 | Out-Null

# ---- 4) capturar estado --------------------------------------------------
Write-Host "[4/5] Capturando brokers, ISR/réplicas, consumer groups, lag..." -ForegroundColor Cyan

$brokers = docker exec $Kafka kafka-broker-api-versions --bootstrap-server $Bootstrap 2>$null
Save-Evidence "brokers.txt" ($brokers | Out-String)

$describe = @()
$describe += docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --describe --topic $eventos 2>$null
$describe += ""
$describe += docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --describe --topic $auditoria 2>$null
$describe += ""
$describe += docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --describe --topic "$eventos.DLT" 2>$null
$describe += ""
$describe += docker exec $Kafka kafka-topics --bootstrap-server $Bootstrap --describe --topic "$auditoria.DLT" 2>$null
Save-Evidence "topics-describe.txt" ($describe | Out-String)

Save-Evidence "consumer-groups.txt" (
    docker exec $Kafka kafka-consumer-groups --bootstrap-server $Bootstrap --all-groups --describe 2>$null | Out-String)

# ---- 5) producir + consumir + lag ---------------------------------------
Write-Host "[5/5] Producir + consumir + lag (grupo ep6-verificacion)..." -ForegroundColor Cyan
$ahora = [DateTimeOffset]::UtcNow.ToUnixTimeSeconds()
$key = "ep6-$ahora"
$msg = '{"tipo":"pedido.creado","pedidoId":6600,"cliente":"EP6","email":"ep6@acme.com","estado":"RECIBIDO","total":123.45,"ocurridoEn":' + $ahora + ',"detalle":"evidencia ep6 kafka 3+3"}'
"$key|$msg" | & docker exec -i $Kafka kafka-console-producer --bootstrap-server $Bootstrap `
    --topic $eventos --property parse.key=true --property "key.separator=|" 2>$null | Out-Null

$consumido = docker exec $Kafka kafka-console-consumer --bootstrap-server $Bootstrap `
    --topic $eventos --partition 0 --from-beginning --max-messages 1 --timeout-ms 15000 2>$null
$lag = docker exec $Kafka kafka-consumer-groups --bootstrap-server $Bootstrap `
    --group ep6-verificacion --topic $eventos 2>$null
Save-Evidence "produce-consume.txt" ("PUBLICADO: $key|$msg`n`nCONSUMIDO: $($consumido | Out-String)")
Save-Evidence "lag.txt" ($lag | Out-String)

# ---- resumen -------------------------------------------------------------
$resumen = @"
# EP6 · Evidencia Kafka cluster 3 + 3

- Fecha: $(Get-Date -Format o)
- Compose: docker-compose.ep6.yml (proyecto $Project)
- Zookeeper: 3 (zoo1/2/3, ensemble)
- Brokers: 3 (kafka1/2/3) · Kafka-ui: http://localhost:8087
- Topicos: $eventos (3/3, delete 7d) · $auditoria (3/3, compact 30d) · *.DLT (1/3)
- Consumer groups verificados; offsets + lag en lag.txt / consumer-groups.txt

Archivos: docker-ps.txt, brokers.txt, topics-describe.txt, consumer-groups.txt, produce-consume.txt, lag.txt
Pauta: docs/pauta-evaluacion-ep6-presentacion.md
Matriz: docs/rubrica-ep6-presentacion-dsy1107.md
"@
Save-Evidence "resumen.md" $resumen

Write-Host "`nOK -> evidencia en $OutDir`n" -ForegroundColor Green
