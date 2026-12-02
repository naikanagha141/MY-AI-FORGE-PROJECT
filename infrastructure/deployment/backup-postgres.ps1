param(
    [string]$ContainerName = "aiforge-postgres",
    [string]$DbUser = "aiforge",
    [string]$DbName = "aiforge",
    [string]$BackupDir = ".\backups"
)

New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$outFile = Join-Path $BackupDir "aiforge-$timestamp.sql"
docker exec $ContainerName pg_dump -U $DbUser -d $DbName -F c -f "/tmp/aiforge.dump"
docker cp "${ContainerName}:/tmp/aiforge.dump" "$outFile"
Write-Output "Backup written to $outFile"
