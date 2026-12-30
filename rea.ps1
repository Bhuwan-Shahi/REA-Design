$ErrorActionPreference = 'Stop'
$homeDir = 'D:/REA-Design-Phase2B'
$originalPath = $env:PYTHONPATH
$originalData = $env:REA_TESSDATA
try {
    if ((Test-Path "$homeDir/tessdata/nep.traineddata") -and (Test-Path "$homeDir/deps/tesserocr")) {
        $env:PYTHONPATH = "$homeDir/deps;$originalPath"
        $env:REA_TESSDATA = "$homeDir/tessdata"
    }
    & "$PSScriptRoot/.venv/Scripts/rea-design.exe" @args
    if ($LASTEXITCODE) {throw "REA Design exited with code $LASTEXITCODE"}
} finally {
    $env:PYTHONPATH = $originalPath
    $env:REA_TESSDATA = $originalData
}
