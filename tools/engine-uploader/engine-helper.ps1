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

$Fixed = [bool]$Folder
$downloads = Split-Path -Parent $PSScriptRoot
function Pick-Latest {
    Get-ChildItem -LiteralPath $downloads -Directory |
        Where-Object { $_.Name -like '*-frontend-v*' -and (Test-Path -LiteralPath (Join-Path $_.FullName 'index.html')) } |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
}
function Load-Folder([string]$path) {
    $script:Root = (Resolve-Path -LiteralPath $path).Path.TrimEnd('\')
    $script:files = Get-ChildItem -LiteralPath $script:Root -Recurse -File | ForEach-Object {
        [pscustomobject]@{ path = $_.FullName.Substring($script:Root.Length + 1).Replace('\', '/'); size = $_.Length }
    }
    $script:total = ($script:files | Measure-Object size -Sum).Sum
    $script:listJson = ConvertTo-Json -InputObject @($script:files) -Compress
    $script:infoJson = ConvertTo-Json -Compress -InputObject ([pscustomobject]@{ name = (Split-Path -Leaf $script:Root); count = @($script:files).Count; bytes = $script:total })
    Write-Host ("  Serving: {0}  ({1} files, {2:N1} MB)" -f $script:Root, @($script:files).Count, ($script:total / 1MB))
}
if (-not $Fixed) {
    $pick = Pick-Latest
    if (-not $pick) { Write-Host "No front-end folder found in $downloads. Run the Join bat first, or drag a folder onto this bat."; Read-Host 'Press Enter to close'; exit 1 }
    $Folder = $pick.FullName
}
# a front end has index.html at its top; a maths folder has index.json
if (-not (Test-Path -LiteralPath (Join-Path $Folder 'index.html')) -and -not (Test-Path -LiteralPath (Join-Path $Folder 'index.json'))) { Write-Host "$Folder has no index.html or index.json, so it is not a front end or a maths folder."; Read-Host 'Press Enter to close'; exit 1 }

# the first free port of 47321-47325 (an older helper window may still hold the first)
$listener = $null
foreach ($try in 47321..47325) {
    $l = New-Object System.Net.HttpListener
    $l.Prefixes.Add("http://localhost:$try/")
    try { $l.Start(); $listener = $l; $Port = $try; break } catch { $l.Close() }
}
if (-not $listener) { Write-Host 'Could not start: ports 47321-47325 are all taken (close old helper windows).'; Read-Host 'Press Enter to close'; exit 1 }
Write-Host "  Port $Port" 

Write-Host ''
Write-Host '  DNL Engine helper is running. It always hands over the newest front-end folder in Downloads'
Write-Host '  (unless you dragged one onto the bat). You can leave this window open.'
Write-Host ''
Load-Folder $Folder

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
        if ($p -eq '/info') {
            # a newer folder (the next version, unpacked) is picked up without restarting
            if (-not $Fixed) { $pick = Pick-Latest; if ($pick -and $pick.FullName.TrimEnd('\') -ne $Root) { Load-Folder $pick.FullName } }
            Send $ctx 200 $utf8.GetBytes($infoJson) 'application/json'; continue
        }
        if ($p -eq '/quit') { Send $ctx 200 $utf8.GetBytes('{"bye":true}') 'application/json'; $listener.Stop(); break }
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
