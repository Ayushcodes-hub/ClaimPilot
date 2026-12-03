$ErrorActionPreference = "Stop"
Set-Location "C:\Users\Admin\Downloads\ClaimPilot"

$path = ".\frontend\src\App.jsx"
$full = (Resolve-Path $path).Path
$s = [IO.File]::ReadAllText($full)

$backup = ".\backups\encoding-safe-$(Get-Date -Format yyyyMMdd-HHmmss)"
New-Item -ItemType Directory -Path $backup -Force | Out-Null
Copy-Item $full "$backup\App.jsx"

function U([int[]]$codes) {
    return -join ($codes | ForEach-Object { [char]$_ })
}

$pairs = @(
    ,@((U @(0x00E2,0x201A,0x00B9)), (U @(0x20B9)))
    ,@((U @(0x00E2,0x20AC,0x201D)), (U @(0x2014)))
    ,@((U @(0x00E2,0x20AC,0x201C)), (U @(0x2013)))
    ,@((U @(0x00E2,0x20AC,0x00A6)), (U @(0x2026)))
    ,@((U @(0x00C2,0x00B7)), (U @(0x00B7)))
    ,@((U @(0x00C2,0x00A9)), (U @(0x00A9)))
)

$total = 0
foreach ($pair in $pairs) {
    $old = $pair[0]
    $new = $pair[1]
    $count = ([regex]::Matches($s, [regex]::Escape($old))).Count
    if ($count -gt 0) {
        $s = $s.Replace($old, $new)
        $total += $count
        Write-Host "Repaired $count occurrence(s)"
    }
}

$oldArrow = U @(0x00E2,0x2020,0x2020)
$newArrow = U @(0x2190)
$s = $s.Replace($oldArrow, $newArrow)

$oldMinus = U @(0x00C3,0x00A2,0x00CB,0x0088,0x00E2,0x20AC,0x201C)
$newMinus = U @(0x2212)
$s = $s.Replace($oldMinus, $newMinus)

[IO.File]::WriteAllText($full, $s, [Text.UTF8Encoding]::new($false))

Write-Host "Repairs completed: $total"
Write-Host "Backup: $backup"
