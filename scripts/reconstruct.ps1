# ARKIES Animation Studio — Windows PowerShell Split Archive Reconstructor
param([string]$Dir = ".")
$ErrorActionPreference = "Stop"
Push-Location $Dir
try {
    $Out = "ARKIES_Studio_v1.2.0.zip"
    $Expected = "7a423bcfd4142c0127850bfb0bf1b3c9f24cd45fd4d062677ab46e3ce37ba4ab"
    $Parts = Get-ChildItem -Filter "ARKIES_Studio_v1.2.0.part_*.bin" | Sort-Object Name
    if ($Parts.Count -eq 0) {
        throw "No ARKIES_Studio_v1.2.0.part_*.bin files found in $(Get-Location)"
    }
    Write-Host "Merging $($Parts.Count) parts into $Out ..."
    $outStream = [System.IO.File]::Create((Join-Path (Get-Location) $Out))
    try {
        foreach ($p in $Parts) {
            $inStream = [System.IO.File]::OpenRead($p.FullName)
            try { $inStream.CopyTo($outStream) } finally { $inStream.Dispose() }
        }
    } finally { $outStream.Dispose() }
    $Actual = (Get-FileHash -Algorithm SHA256 $Out).Hash.ToLower()
    if ($Actual -eq $Expected) {
        Write-Host "VERIFIED OK: $Out ($Actual)"
    } else {
        throw "CHECKSUM MISMATCH! expected=$Expected actual=$Actual"
    }
} finally {
    Pop-Location
}
