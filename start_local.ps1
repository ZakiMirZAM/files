# ============================================================================
#  IntrinsicFinEd, LOCAL ONLY, in ONE window.
#  Starts: Ollama (11434) -> backend dev mode (8001) -> RAG server with the
#  book routes (3001) -> AI proxy (3002) -> frontend Vite + Convex dev (5173).
#  No Cloudflare tunnel, no nginx, no public site.
#  Every service prints into THIS window. Close the window (or press Ctrl+C)
#  to stop them all. A service whose port already answers is skipped.
#  Start it by double-clicking start_local.bat.
# ============================================================================
$ErrorActionPreference = "Continue"
$ROOT = "C:\Users\Zaki_Mir\Downloads\files"
$Host.UI.RawUI.WindowTitle = "IntrinsicFinEd local"

# The real interpreter, not the WindowsApps alias (the alias fails under Start-Process).
$PYTHON = (Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.*\python.exe" -ErrorAction SilentlyContinue |
           Select-Object -First 1 -ExpandProperty FullName)
if (-not $PYTHON) {
    $PYTHON = "C:\Users\Zaki_Mir\AppData\Local\Microsoft\WindowsApps\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\python.exe"
}
$OLLAMA = "C:\Users\Zaki_Mir\AppData\Local\Programs\Ollama\ollama.exe"

# A TCP connect, not Get-NetTCPConnection: that lookup misses these listeners.
# Vite listens on IPv6 (::1) only, so both loopback addresses are tried.
function Test-Port($port) {
    foreach ($addr in @("127.0.0.1", "::1")) {
        $client = New-Object System.Net.Sockets.TcpClient([System.Net.Sockets.AddressFamily]::$(if ($addr -eq "::1") { "InterNetworkV6" } else { "InterNetwork" }))
        try { if ($client.ConnectAsync($addr, $port).Wait(1000) -and $client.Connected) { return $true } }
        catch { }
        finally { $client.Close() }
    }
    return $false
}

function Wait-Port($port, $label, $seconds) {
    for ($i = 0; $i -lt $seconds; $i++) {
        if (Test-Port $port) { Write-Host "  [OK] $label is up (port $port)" -ForegroundColor Green; return }
        Start-Sleep -Seconds 1
    }
    Write-Host "  [!!] $label did not come up on port $port after ${seconds}s. Read the lines above." -ForegroundColor Red
}

function Start-Local($port, $label, $file, $arguments, $dir, $seconds) {
    if (Test-Port $port) {
        Write-Host "$label : already running on port $port (skipped)" -ForegroundColor Yellow
        return
    }
    Write-Host "$label : starting..." -ForegroundColor Cyan
    $p = Start-Process -FilePath $file -ArgumentList $arguments -WorkingDirectory $dir -NoNewWindow -PassThru
    Add-Content -Path $PIDFILE -Value $p.Id
    Wait-Port $port $label $seconds
}

Write-Host ""
Write-Host "=== IntrinsicFinEd local start ===" -ForegroundColor Cyan

# Closing this window can leave the Python services running WITHOUT a console:
# their next log line fails and every AI request then returns an error. So the
# processes the last run started (and their children) are stopped first.
$PIDFILE = "$ROOT\.local_pids"
if (Test-Path $PIDFILE) {
    $old = Get-Content $PIDFILE | Where-Object { $_ -match '^\d+$' } | ForEach-Object { [int]$_ }
    if ($old) {
        # The whole tree: npm starts node, which starts Vite, so children of children count too.
        $procs = @(Get-CimInstance Win32_Process -ErrorAction SilentlyContinue)
        $all = @($old)
        $frontier = @($old)
        while ($frontier.Count -gt 0) {
            $next = @($procs | Where-Object { $frontier -contains [int]$_.ParentProcessId -and $all -notcontains [int]$_.ProcessId } |
                      ForEach-Object { [int]$_.ProcessId })
            $all += $next
            $frontier = $next
        }
        foreach ($id in $all) { Stop-Process -Id $id -Force -ErrorAction SilentlyContinue }
        Write-Host "Stopped the services left over from the last window." -ForegroundColor Yellow
        Start-Sleep -Seconds 2
    }
    Remove-Item $PIDFILE -ErrorAction SilentlyContinue
}

# A service that another window or tool started is not in the PID file. Its port
# answers, so Start-Local would skip it, and the site would keep serving the code
# that process loaded when it started. Stop it, so this start loads the files on disk.
# The backend on 8001 is local only. The RAG server and the AI proxy are shared
# with the public site, so they are stopped only when the public backend (8000) is down.
$staleNames = 'backend\.api:app.*--port\s+8001'
if (-not (Test-Port 8000)) { $staleNames += '|(^|[\s"\\/])(server|ai_proxy)\.py' }
$stale = @(Get-CimInstance Win32_Process -Filter "Name LIKE 'python%'" -ErrorAction SilentlyContinue |
           Where-Object { $_.CommandLine -match $staleNames })
if ($stale.Count -gt 0) {
    foreach ($proc in $stale) { Stop-Process -Id $proc.ProcessId -Force -ErrorAction SilentlyContinue }
    Write-Host "Stopped $($stale.Count) service(s) that ran outside this window, so the newest code loads." -ForegroundColor Yellow
    Start-Sleep -Seconds 2
}

# Settings every child process inherits.
$env:LOCAL_BOOKS = "1"            # book routes on the RAG server and the backend
$env:RAG_VERIFY = "on"
$env:RAG_VERIFY_EXPOSE = "0"
$env:RAG_REWRITE = "on"           # Opus 4.6 rewrites every AI answer in clearer language (local only)
$env:ENV = "development"          # dev mode: allows localhost CORS
Remove-Item Env:ALLOWED_ORIGINS -ErrorAction SilentlyContinue

Start-Local 11434 "Ollama   " $OLLAMA @("serve") $ROOT 30
Start-Local 8001  "Backend  " $PYTHON @("-m", "uvicorn", "backend.api:app", "--host", "127.0.0.1", "--port", "8001") $ROOT 90
Start-Local 3001  "RAG      " $PYTHON @("-u", "server.py") "$ROOT\rag" 90
Start-Local 3002  "AI proxy " $PYTHON @("ai_proxy.py") "$ROOT\rag" 20
Start-Local 5173  "Frontend " "npm.cmd" @("run", "dev") "$ROOT\frontend" 120

Write-Host ""
Write-Host "Website:  http://localhost:5173" -ForegroundColor Green
Write-Host "Backend:  http://127.0.0.1:8001/api/health"
Write-Host "RAG:      http://127.0.0.1:3001/health"
Write-Host "Books:    http://127.0.0.1:3001/local/status"
Write-Host ""
Write-Host "Output from every service appears below. Close this window to stop everything." -ForegroundColor Cyan
Write-Host ""

while ($true) { Start-Sleep -Seconds 3600 }
