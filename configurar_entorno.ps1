# Script para configurar el entorno de Python y variables de entorno
# Ejecutar como administrador para configurar variables del sistema

Write-Host "=== CONFIGURACIÓN DEL ENTORNO PYTHON ===" -ForegroundColor Green
Write-Host ""

# Detectar la instalación de Python
$pythonPath = "C:\Users\$env:USERNAME\AppData\Local\Programs\Python\Python313"
$pythonExe = "$pythonPath\python.exe"
$pipExe = "$pythonPath\Scripts\pip.exe"
$scriptsPath = "$pythonPath\Scripts"

# Verificar que Python existe
if (Test-Path $pythonExe) {
    Write-Host " Python encontrado en: $pythonPath" -ForegroundColor Green
    
    # Mostrar versión de Python
    $pythonVersion = & $pythonExe --version
    Write-Host " Versión: $pythonVersion" -ForegroundColor Green
    
    # Mostrar versión de pip
    $pipVersion = & $pipExe --version
    Write-Host " $pipVersion" -ForegroundColor Green
} else {
    Write-Host " Python no encontrado en la ubicación esperada" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=== CONFIGURANDO VARIABLES DE ENTORNO ===" -ForegroundColor Yellow

# Configurar variables de entorno del usuario
Write-Host "Configurando variables de entorno del usuario..." -ForegroundColor Cyan

# Agregar Python al PATH del usuario
$userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
if ($userPath -notlike "*$pythonPath*") {
    $newUserPath = "$userPath;$pythonPath;$scriptsPath"
    [Environment]::SetEnvironmentVariable("PATH", $newUserPath, "User")
    Write-Host " Python agregado al PATH del usuario" -ForegroundColor Green
} else {
    Write-Host " Python ya está en el PATH del usuario" -ForegroundColor Green
}

# Configurar PYTHONPATH
$currentDir = Get-Location
[Environment]::SetEnvironmentVariable("PYTHONPATH", $currentDir.Path, "User")
Write-Host " PYTHONPATH configurado: $($currentDir.Path)" -ForegroundColor Green

# Configurar variables específicas del proyecto
[Environment]::SetEnvironmentVariable("AGENTE_IA_PROVEEDOR", "openai", "User")
[Environment]::SetEnvironmentVariable("AGENTE_IA_MEMORIA", "memoria_conversacion.json", "User")
Write-Host " Variables del proyecto configuradas" -ForegroundColor Green

Write-Host ""
Write-Host "=== INSTALANDO DEPENDENCIAS ===" -ForegroundColor Yellow

# Verificar si requirements.txt existe
if (Test-Path "requirements.txt") {
    Write-Host "Instalando dependencias desde requirements.txt..." -ForegroundColor Cyan
    & $pipExe install -r requirements.txt
    Write-Host " Dependencias instaladas" -ForegroundColor Green
} else {
    Write-Host " requirements.txt no encontrado" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "=== VERIFICACIÓN FINAL ===" -ForegroundColor Yellow

# Verificar que python y pip funcionan
Write-Host "Verificando instalación..." -ForegroundColor Cyan
try {
    $testPython = & $pythonExe -c "import sys; print('Python funciona correctamente')"
    Write-Host " $testPython" -ForegroundColor Green
} catch {
    Write-Host " Error al verificar Python" -ForegroundColor Red
}

try {
    $testPip = & $pipExe --version
    Write-Host " $testPip" -ForegroundColor Green
} catch {
    Write-Host " Error al verificar pip" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== INSTRUCCIONES ===" -ForegroundColor Green
Write-Host "1. Cierra y vuelve a abrir PowerShell para que los cambios surtan efecto" -ForegroundColor White
Write-Host "2. Verifica que funciona ejecutando: python --version" -ForegroundColor White
Write-Host "3. Para ejecutar el agente: python agente_basico.py" -ForegroundColor White
Write-Host "4. Para ejecutar la GUI: python agente_gui.py" -ForegroundColor White
Write-Host ""
Write-Host "Variables de entorno configuradas:" -ForegroundColor Cyan
Write-Host "- PATH: Incluye Python y Scripts" -ForegroundColor White
Write-Host "- PYTHONPATH: $($currentDir.Path)" -ForegroundColor White
Write-Host "- AGENTE_IA_PROVEEDOR: openai" -ForegroundColor White
Write-Host "- AGENTE_IA_MEMORIA: memoria_conversacion.json" -ForegroundColor White
Write-Host ""
Write-Host "¡Configuración completada!" -ForegroundColor Green
