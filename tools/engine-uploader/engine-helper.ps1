# DNL Studios - Engine helper.
# Lends one front-end folder on this PC to the Engine Studio page (studio.engine.io) open in Claude's browser pane,
# so Claude can upload it with Engine's own uploader instead of you picking the folder by hand.
# It only reads: it lists the folder and hands out its files, to this PC only (localhost), and only Engine's site
# may read them. Close this window to stop it.
#
# Which folder: the one you drag onto Start-Engine-helper.bat, otherwise the newest "...-frontend-v..." folder in
# Downloads (the folder the Join bat makes).
param([string]$Folder)
$ErrorActionPreference = 'Stop'
$Port = 47321
$Origin = 'https://studio.engine.io'

if (-not $Folder) {
    $downloads = Split-Path -Parent $PSScriptRoot
    $pick = Get-ChildItem -LiteralPath $downloads -Directory |
        Where-Object { $_.Name -like '*-frontend-v*' -and (Test-Path -LiteralPath (Join-Path $_.FullName 'index.html')) } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $pick) { Write-Host "No front-end folder found in $downloads. Run the Join bat first, or drag a folder onto this bat."; Read-Host 'Press Enter to close'; exit 1 }
    $Folder = $pick.FullName
}
$Root = (Resolve-Path -LiteralPath $Folder).Path.TrimEnd('\')
if (-not (Test-Path -LiteralPath (Join-Path $Root 'index.html'))) { Write-Host "$Root has no index.html, so it is not a front end."; Read-Host 'Press Enter to close'; exit 1 }

$files = Get-ChildItem -LiteralPath $Root -Recurse -File | ForEach-Object {
    [pscustomobject]@{ path = $_.FullName.Substring($Root.Length + 1).Replace('\', '/'); size = $_.Length }
}
$total = ($files | Measure-Object size -Sum).Sum
$listJson = ConvertTo-Json -InputObject @($files) -Compress
$infoJson = ConvertTo-Json -Compress -InputObject ([pscustomobject]@{ name = (Split-Path -Leaf $Root); count = @($files).Count; bytes = $total })

$listener = New-Object System.Net.HttpListener
$listener.Prefixes.Add("http://localhost:$Port/")
try { $listener.Start() } catch { Write-Host "Could not start on port $Port (is another helper window open?)."; Read-Host 'Press Enter to close'; exit 1 }

Write-Host ''
Write-Host '  DNL Engine helper is running.'
Write-Host "  Folder: $Root"
Write-Host ("  {0} files, {1:N1} MB" -f @($files).Count, ($total / 1MB))
Write-Host '  Tell Claude it is running. Close this window when the upload is done.'
Write-Host ''

function Send($ctx, [int]$code, [byte[]]$body, [string]$type) {
    $r = $ctx.Response
    $r.StatusCode = $code
    $r.Headers['Access-Control-Allow-Origin'] = $Origin
    $r.Headers['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
    $r.Headers['Access-Control-Allow-Headers'] = '*'
    $r.Headers['Access-Control-Allow-Private-Network'] = 'true'
    $r.Headers['Vary'] = 'Origin'
    if ($type) { $r.ContentType = $type }
    if ($body) { $r.ContentLength64 = $body.Length; $r.OutputStream.Write($body, 0, $body.Length) } else { $r.ContentLength64 = 0 }
    $r.OutputStream.Close()
}
$utf8 = [System.Text.Encoding]::UTF8
$sent = 0
while ($listener.IsListening) {
    $ctx = $listener.GetContext()
    try {
        $req = $ctx.Request
        if ($req.HttpMethod -eq 'OPTIONS') { Send $ctx 204 $null $null; continue }
        $p = $req.Url.AbsolutePath
        if ($p -eq '/info') { Send $ctx 200 $utf8.GetBytes($infoJson) 'application/json'; continue }
        if ($p -eq '/list') { Send $ctx 200 $utf8.GetBytes($listJson) 'application/json'; continue }
        if ($p.StartsWith('/file/')) {
            $rel = [System.Uri]::UnescapeDataString($p.Substring(6))
            $full = [System.IO.Path]::GetFullPath((Join-Path $Root $rel.Replace('/', '\')))
            if (-not $full.StartsWith($Root + '\') -or -not (Test-Path -LiteralPath $full -PathType Leaf)) { Send $ctx 404 $null $null; continue }
            $r = $ctx.Response
            $r.StatusCode = 200
            $r.Headers['Access-Control-Allow-Origin'] = $Origin
            $r.Headers['Access-Control-Allow-Private-Network'] = 'true'
            $r.Headers['Vary'] = 'Origin'
            $r.ContentType = 'application/octet-stream'
            $fs = [System.IO.File]::OpenRead($full)
            try { $r.ContentLength64 = $fs.Length; $fs.CopyTo($r.OutputStream) } finally { $fs.Close(); $r.OutputStream.Close() }
            $sent++
            if ($sent % 50 -eq 0) { Write-Host "  $sent files handed over..." }
            continue
        }
        Send $ctx 404 $null $null
    } catch {
        try { $ctx.Response.Abort() } catch {}
    }
}
