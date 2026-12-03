param(
    [Parameter(Mandatory = $true)][string]$Attempt
)
# CONSULT-224 diagnostic launcher (DECIDE-224, item 3). Appends a "before" line to run-log.jsonl,
# runs diag224.py once with the project's venv Python pinned to CPUs 8-31 at BelowNormal priority,
# then appends an "after" line. It refuses to run if result.json exists.
$ErrorActionPreference = 'Stop'
$root = 'C:\Projetos\refute'
$dir = Join-Path $root 'docs\validation\consult-224\diagnostic'
$log = Join-Path $dir 'run-log.jsonl'
$out = Join-Path $dir 'result.json'
$script = Join-Path $dir 'diag224.py'
$py = Join-Path $root '.venv\Scripts\python.exe'
if (Test-Path -LiteralPath $out) { throw "refused: $out exists" }

function Add-LogLine([hashtable]$entry) {
    $line = ($entry | ConvertTo-Json -Compress -Depth 4)
    [System.IO.File]::AppendAllText($log, $line + "`n", (New-Object System.Text.UTF8Encoding($false)))
}

$head = (& git -C $root rev-parse HEAD).Trim()
$sha = (Get-FileHash -Algorithm SHA256 -LiteralPath $script).Hash.ToLower()
Add-LogLine @{
    event = 'before'; attempt = $Attempt; utc = [DateTime]::UtcNow.ToString('o');
    head = $head; script_sha256 = $sha;
    question = 'docs/validation/consult-224/diagnostic/plan.md';
    output = 'docs/validation/consult-224/diagnostic/result.json'
}

$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $py
$psi.Arguments = '-I -B "' + $script + '" run "' + $out + '"'
$psi.WorkingDirectory = $root
$psi.UseShellExecute = $false
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.EnvironmentVariables['PYTHONDONTWRITEBYTECODE'] = '1'
$p = New-Object System.Diagnostics.Process
$p.StartInfo = $psi
$t0 = [DateTime]::UtcNow
[void]$p.Start()
$p.ProcessorAffinity = [IntPtr]0xFFFFFF00
$p.PriorityClass = 'BelowNormal'
$so = $p.StandardOutput.ReadToEndAsync()
$se = $p.StandardError.ReadToEndAsync()
$p.WaitForExit()
$cpu = $p.TotalProcessorTime.TotalSeconds
$outSha = $null
if (Test-Path -LiteralPath $out) { $outSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $out).Hash.ToLower() }
Add-LogLine @{
    event = 'after'; attempt = $Attempt; utc = [DateTime]::UtcNow.ToString('o');
    pid = $p.Id; exit_code = $p.ExitCode; affinity = '0xFFFFFF00'; priority = 'BelowNormal';
    wall_s = [Math]::Round(([DateTime]::UtcNow - $t0).TotalSeconds, 3); cpu_s = [Math]::Round($cpu, 3);
    output_sha256 = $outSha; stdout = $so.Result.Trim(); stderr = $se.Result.Trim()
}
Write-Output ("pid " + $p.Id + " exit " + $p.ExitCode)
Write-Output $so.Result
Write-Output $se.Result
exit $p.ExitCode
