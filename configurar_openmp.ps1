# Script de configuración de OpenMP para MinGW64
# Este script configura las variables de entorno necesarias para OpenMP

Write-Host "=== CONFIGURACIÓN DE OPENMP ===" -ForegroundColor Green
Write-Host ""

# Configurar variables de entorno para OpenMP
$mingwPath = "C:\mingw64"
$mingwLibPath = "$mingwPath\lib"
$mingwBinPath = "$mingwPath\bin"
$mingwIncludePath = "$mingwPath\include"

# Variables de entorno para OpenMP
[Environment]::SetEnvironmentVariable("LIBRARY_PATH", $mingwLibPath, "User")
[Environment]::SetEnvironmentVariable("LD_LIBRARY_PATH", $mingwLibPath, "User")
[Environment]::SetEnvironmentVariable("CPATH", $mingwIncludePath, "User")
[Environment]::SetEnvironmentVariable("OMP_NUM_THREADS", "4", "User")

Write-Host " Variables de entorno de OpenMP configuradas:" -ForegroundColor Green
Write-Host "  - LIBRARY_PATH: $mingwLibPath" -ForegroundColor White
Write-Host "  - LD_LIBRARY_PATH: $mingwLibPath" -ForegroundColor White
Write-Host "  - CPATH: $mingwIncludePath" -ForegroundColor White
Write-Host "  - OMP_NUM_THREADS: 4" -ForegroundColor White

Write-Host ""
Write-Host "=== INFORMACIÓN DE OPENMP ===" -ForegroundColor Yellow

# Verificar librerías de OpenMP
Write-Host "Librerías de OpenMP disponibles:" -ForegroundColor Cyan
Get-ChildItem "$mingwLibPath" | Where-Object {$_.Name -like "*gomp*"} | ForEach-Object {
    Write-Host "  - $($_.Name)" -ForegroundColor White
}

Write-Host ""
Write-Host "=== INSTRUCCIONES DE USO ===" -ForegroundColor Yellow
Write-Host "Para compilar programas con OpenMP, usa:" -ForegroundColor White
Write-Host "  gcc -fopenmp -o programa.exe programa.c" -ForegroundColor Cyan
Write-Host ""
Write-Host "Para ejecutar programas con OpenMP:" -ForegroundColor White
Write-Host "  .\programa.exe" -ForegroundColor Cyan
Write-Host ""
Write-Host "Para cambiar el número de hilos:" -ForegroundColor White
Write-Host "  $env:OMP_NUM_THREADS=8; .\programa.exe" -ForegroundColor Cyan
Write-Host ""
Write-Host "¡OpenMP configurado correctamente!" -ForegroundColor Green
