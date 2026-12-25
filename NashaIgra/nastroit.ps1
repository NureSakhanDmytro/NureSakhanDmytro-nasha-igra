# Готовит проект к запуску: копирует персонажа и шаблон Third Person из установленного Unreal Engine.
# Обычный запуск: двойной клик по nastroit.bat
#   -Engine "D:\UE_5.9"   если Unreal не нашёлся сам
#   -NoLaunch             только подготовить, редактор не открывать
# Уже существующие файлы не перезаписывает.
param([string]$Engine, [switch]$NoLaunch)
$ErrorActionPreference = 'Stop'
$project = $PSScriptRoot
$uproject = Join-Path $project 'NashaIgra.uproject'
$version = (Get-Content $uproject -Raw | ConvertFrom-Json).EngineAssociation

function Test-Engine($path) { $path -and (Test-Path (Join-Path $path 'Engine\Binaries\Win64\UnrealEditor.exe')) }

function Find-Engine {
    $found = @()
    $key = "HKLM:\SOFTWARE\EpicGames\Unreal Engine\$version"
    if (Test-Path $key) { $found += (Get-ItemProperty $key).InstalledDirectory }
    $key = 'HKCU:\Software\Epic Games\Unreal Engine\Builds'
    if (Test-Path $key) { $found += (Get-ItemProperty $key).$version }
    $list = Join-Path $env:ProgramData 'Epic\UnrealEngineLauncher\LauncherInstalled.dat'
    if (Test-Path $list) {
        $found += (Get-Content $list -Raw | ConvertFrom-Json).InstallationList |
            Where-Object { $_.AppName -eq "UE_$version" } | ForEach-Object { $_.InstallLocation }
    }
    foreach ($drive in Get-PSDrive -PSProvider FileSystem) {
        foreach ($dir in "Program Files\Epic Games\UE_$version", "Epic Games\UE_$version", "UE_$version") {
            $found += Join-Path $drive.Root $dir
        }
    }
    $found | Where-Object { Test-Engine $_ } | Select-Object -First 1
}

try {
    if (-not $Engine) { $Engine = Find-Engine }
    if (-not (Test-Engine $Engine)) {
        throw "Не нашёл Unreal Engine $version. Установите именно эту версию или укажите папку: nastroit.bat -Engine ""D:\UE_$version"""
    }
    Write-Host "Unreal Engine: $Engine"

    # Файл LFS, который не скачался, это короткий текст вместо настоящего файла
    $content = Join-Path $project 'Content\NashaIgra'
    if (Test-Path $content) {
        $missing = Get-ChildItem $content -Recurse -File | Where-Object {
            $_.Length -lt 200 -and (Get-Content $_.FullName -TotalCount 1) -like 'version https://git-lfs*'
        }
        if ($missing) { throw 'Большие файлы не скачались. Выполните в папке игры: git lfs install, затем git lfs pull' }
    }

    $templates = Join-Path $Engine 'Templates'
    $shared = Join-Path $templates 'TemplateResources\High'
    $copies = @(, @((Join-Path $templates 'TP_ThirdPersonBP\Content'), (Join-Path $project 'Content')))
    foreach ($pack in 'Characters', 'Input', 'LevelPrototyping') {
        $copies += , @((Join-Path $shared "$pack\Content"), (Join-Path $project "Content\$pack"))
    }
    foreach ($copy in $copies) {
        if (-not (Test-Path $copy[0])) { throw "В Unreal нет папки шаблона $($copy[0]). Доустановите Templates and Feature Packs в Epic Games Launcher." }
        robocopy $copy[0] $copy[1] /E /XC /XN /XO /NJH /NJS /NFL /NDL /NP | Out-Null
        if ($LASTEXITCODE -ge 8) { throw "Не удалось скопировать $($copy[0])" }
    }
    Write-Host 'Готово: персонаж и шаблон на месте.' -ForegroundColor Green

    if (-not $NoLaunch) {
        Write-Host 'Открываю Unreal. Первый запуск может занять несколько минут. Потом нажмите Play (Alt+P).'
        Start-Process (Join-Path $Engine 'Engine\Binaries\Win64\UnrealEditor.exe') -ArgumentList "`"$uproject`""
    }
    exit 0
}
catch {
    Write-Host "Ошибка: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
