param(
    [string]$PgHost = "localhost",
    [string]$PgPort = "5432",
    [string]$DbUser = "aiforge",
    [string]$DbName = "aiforge",
    [string]$BackupDir = ".\backups"
)

New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null
$timestamp = Get-Date -Format "yyyyMMdd-HHmmss"
$outFile = Join-Path $BackupDir "aiforge-$timestamp.dump"
pg_dump -h $PgHost -p $PgPort -U $DbUser -d $DbName -F c -f $outFile
if ($LASTEXITCODE -ne 0) {
    Write-Error "pg_dump failed. Ensure PostgreSQL bin folder is in PATH and PGPASSWORD is set."
    exit $LASTEXITCODE
}
Write-Output "Backup written to $outFile"
