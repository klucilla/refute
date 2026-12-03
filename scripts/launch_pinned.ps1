# Launch a Python script of this project from its virtual environment pinned to a contiguous range
# of logical processors (8 to 31 by default) at BelowNormal priority, check both on the child, and
# record its PID.
#
# Usage:
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts/launch_pinned.ps1 `
#       -Script <path.py> [-Arguments 'a','b'] -Log .cache/<task>/run [-Threads <first>-<last>] `
#       [-CheckLog <run-log.jsonl>]
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts/launch_pinned.ps1 -Threads 8-31 -MaskOnly
# Writes <log>.out.txt, <log>.err.txt and <log>.pid; prints one line
# "pid=<n> affinity=<hex> priority=<class> child_affinity=<hex|exited> child_priority=<class|exited>"
# and then "exit=<code>".
#
# Why (v0.5.19, block DD): in block DC a launcher set the child's mask with [IntPtr]0xFFFFFF00
# after the child had started. In Windows PowerShell 5.1 that hex literal is the int32 -256, so
# the call failed and the child ran unpinned at normal priority. Here:
# - the mask is built in 64 bits (8 to 31 gives 0xFFFFFF00 = 4294967040), never from a literal;
# - this process takes the mask and BelowNormal BEFORE it starts Python and reads both back; a
#   child inherits the affinity and, from a BelowNormal parent, the BelowNormal class at creation;
# - the child's mask and class are read right after its start; if either differs, the child (this
#   launcher's own PID) is ended and the launcher exits 97 before the script can do its work;
# - with -CheckLog, one JSON line with the values read is appended to that log (UTF-8, no BOM).
param(
    [string]$Script = '',
    [string[]]$Arguments = @(),
    [string]$Log = '',
    [string]$Threads = '8-31',
    [string]$CheckLog = '',
    [switch]$MaskOnly
)
$ErrorActionPreference = 'Stop'
if ($Threads -notmatch '^(\d+)-(\d+)$') { throw "-Threads must be <first>-<last>, got '$Threads'" }
$first = [int]$Matches[1]
$last = [int]$Matches[2]
if ($first -gt $last -or $last -gt 63) { throw "-Threads $Threads is not a range within 0-63" }
$mask = [int64]0
for ($i = $first; $i -le $last; $i++) { $mask = $mask -bor ([int64]1 -shl $i) }
$hex = '0x{0:X}' -f $mask
if ($MaskOnly) { Write-Output $hex; exit 0 }
if ($last -ge [Environment]::ProcessorCount) {
    throw "-Threads $Threads is outside 0-$([Environment]::ProcessorCount - 1)"
}
if (-not $Script -or -not $Log) { throw '-Script and -Log are required' }
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root
$python = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) { throw "project venv not found: $python" }

$me = [System.Diagnostics.Process]::GetCurrentProcess()
$me.ProcessorAffinity = [IntPtr]$mask
$me.PriorityClass = [System.Diagnostics.ProcessPriorityClass]::BelowNormal
$me.Refresh()
$ownMask = $me.ProcessorAffinity.ToInt64()
$ownClass = [string]$me.PriorityClass
if ($ownMask -ne $mask -or $ownClass -ne 'BelowNormal') {
    throw "this launcher did not take $hex BelowNormal (read $('0x{0:X}' -f $ownMask) $ownClass); nothing started"
}

$argv = @($Script) + ($Arguments | ForEach-Object { $_.Split(',') } | Where-Object { $_ })
# Start-Process joins its arguments with spaces: quote each one that needs it.
$quoted = $argv | ForEach-Object {
    if ($_ -match '[\s"]') { '"' + ($_ -replace '"', '\"') + '"' } else { $_ }
}
if (-not [System.IO.Path]::IsPathRooted($Log)) { $Log = Join-Path $root $Log }
$Log = [System.IO.Path]::GetFullPath($Log)
$dir = Split-Path -Parent $Log
if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir | Out-Null }
$t0 = [DateTime]::UtcNow
$p = Start-Process -FilePath $python -ArgumentList ($quoted -join ' ') -NoNewWindow -PassThru `
    -RedirectStandardOutput "$Log.out.txt" -RedirectStandardError "$Log.err.txt"
# without an open handle, PowerShell 5.1 leaves ExitCode empty for a process started without -Wait
$null = $p.Handle
Set-Content -LiteralPath "$Log.pid" -Value $p.Id -Encoding ascii
$childMask = 'exited'
$childClass = 'exited'
try {
    $childMask = '0x{0:X}' -f $p.ProcessorAffinity.ToInt64()
    $childClass = [string]$p.PriorityClass
} catch {
    # the child ended before it could be read; it was created from this pinned BelowNormal process
    $childMask = 'exited'
    $childClass = 'exited'
}
$mismatch = ($childMask -ne 'exited' -and $childMask -ne $hex) -or
    ($childClass -ne 'exited' -and $childClass -ne 'BelowNormal')
if ($mismatch) {
    try { $p.Kill() } catch { }
    $p.WaitForExit()
}
Write-Output ("pid=" + $p.Id + " affinity=" + $hex + " priority=" + $ownClass +
    " child_affinity=" + $childMask + " child_priority=" + $childClass)
if (-not $mismatch) { $p.WaitForExit() }
$code = $p.ExitCode
if ($mismatch) { $code = 97 }
if ($CheckLog) {
    if (-not [System.IO.Path]::IsPathRooted($CheckLog)) { $CheckLog = Join-Path $root $CheckLog }
    $launcher = Join-Path $root 'scripts\launch_pinned.ps1'
    $head = ''
    try { $head = (& git -C $root rev-parse HEAD 2>$null | Out-String).Trim() } catch { $head = '' }
    $firstLine = ''
    if (Test-Path -LiteralPath "$Log.out.txt") {
        $firstLine = [string](Get-Content -LiteralPath "$Log.out.txt" -TotalCount 1)
    }
    $entry = [ordered]@{
        event = 'launcher_check'
        utc = $t0.ToString('yyyy-MM-ddTHH:mm:ss.fffZ')
        launcher = 'scripts/launch_pinned.ps1'
        launcher_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $launcher).Hash.ToLower()
        head = $head
        script = $Script
        pid = $p.Id
        threads = $Threads
        mask = $hex
        mask_decimal = $mask
        launcher_priority = $ownClass
        child_affinity = $childMask
        child_priority = $childClass
        child_stdout_first_line = $firstLine
        exit_code = $code
        ok = (-not $mismatch) -and ($code -eq 0)
    }
    $line = ($entry | ConvertTo-Json -Compress -Depth 3)
    [System.IO.File]::AppendAllText($CheckLog, $line + "`n", (New-Object System.Text.UTF8Encoding($false)))
}
Write-Output ("exit=" + $code)
exit $code
