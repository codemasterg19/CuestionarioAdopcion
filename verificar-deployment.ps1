# Script de verificacion pre-deployment
# Ejecutar antes de subir a GitHub

Write-Host "Verificando archivos para deployment..." -ForegroundColor Cyan
Write-Host ""

$archivosNecesarios = @(
    "main_cloud.py",
    "database.py",
    "requirements_cloud.txt",
    ".gitignore"
)

$todoOk = $true

foreach ($archivo in $archivosNecesarios) {
    if (Test-Path $archivo) {
        Write-Host "OK $archivo" -ForegroundColor Green
    } else {
        Write-Host "FALTA $archivo - NO ENCONTRADO" -ForegroundColor Red
        $todoOk = $false
    }
}

Write-Host ""

if ($todoOk) {
    Write-Host "TODOS LOS ARCHIVOS NECESARIOS ESTAN PRESENTES" -ForegroundColor Green
    Write-Host ""
    Write-Host "SIGUIENTE PASO:" -ForegroundColor Yellow
    Write-Host "Ejecuta estos comandos:" -ForegroundColor White
    Write-Host ""
    Write-Host "  git init" -ForegroundColor Cyan
    Write-Host "  git add ." -ForegroundColor Cyan
    Write-Host "  git commit -m 'API Evaluador Adoptantes Cloud'" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Luego sigue las instrucciones de DEPLOYMENT_RAPIDO.md" -ForegroundColor White
} else {
    Write-Host "FALTAN ARCHIVOS - Verifica que estes en la carpeta correcta" -ForegroundColor Red
}

Write-Host ""
Write-Host "Guias disponibles:" -ForegroundColor Cyan
Write-Host "  - DEPLOYMENT_RAPIDO.md (comandos esenciales)" -ForegroundColor White
Write-Host "  - DEPLOYMENT_RENDER.md (guia completa paso a paso)" -ForegroundColor White
