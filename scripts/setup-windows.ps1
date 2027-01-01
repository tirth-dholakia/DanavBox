<#
.SYNOPSIS
    Does the Windows part of DanavBox's HTTPS and wildcard DNS setup in one go, or undoes it.

.DESCRIPTION
    Trusts the mkcert authority for your Windows user, then runs setup-windows-dns.ps1
    as administrator. Run it from a normal PowerShell window, so the certificate goes to
    your own user. Either part is skipped if you leave its value out.
    "./danav doctor --fix-windows" prints this command with the right values filled in.

.EXAMPLE
    .\setup-windows.ps1 -CaFile <path to rootCA.pem> -Tld loc -Nameserver 172.28.217.78
.EXAMPLE
    .\setup-windows.ps1 -CaFile <path to rootCA.pem> -Tld loc -Remove
.EXAMPLE
    Add -WhatIf to either one to see what it would do, without changing anything.
#>
[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$CaFile,

    [ValidatePattern('^\.?[a-z0-9]([a-z0-9.-]*[a-z0-9])?$')]
    [string]$Tld,

    [ipaddress]$Nameserver,

    [switch]$Remove
)

$ErrorActionPreference = 'Stop'

if ($CaFile) {
    # The thumbprint picks out this one certificate, so no other is touched.
    $thumbprint = [Security.Cryptography.X509Certificates.X509Certificate2]::new($CaFile).Thumbprint
    if ($Remove) {
        if (-not (Test-Path "Cert:\CurrentUser\Root\$thumbprint")) {
            Write-Host 'Windows does not trust the mkcert authority, so there is nothing to remove.'
        }
        elseif ($PSCmdlet.ShouldProcess("certificate $thumbprint", 'Remove from your trusted authorities')) {
            certutil -user -delstore Root $thumbprint
            if ($LASTEXITCODE -ne 0) { Write-Host 'The certificate was not removed.' -ForegroundColor Yellow }
        }
    }
    elseif ($PSCmdlet.ShouldProcess($CaFile, 'Trust as an authority for your Windows user')) {
        certutil -user -addstore Root $CaFile
        if ($LASTEXITCODE -ne 0) { Write-Host 'The certificate was not added.' -ForegroundColor Yellow }
    }
}

if ($Tld -and ($Remove -or $Nameserver)) {
    $dns = Join-Path $PSScriptRoot 'setup-windows-dns.ps1'
    $arguments = @('-NoExit', '-ExecutionPolicy', 'Bypass', '-File', "`"$dns`"")
    if ($Remove) { $arguments += '-Remove' }
    else { $arguments += '-Tld', $Tld, '-Nameserver', $Nameserver.IPAddressToString }

    if ($PSCmdlet.ShouldProcess("*.$($Tld.TrimStart('.'))", 'Change the DNS rule as administrator')) {
        try { Start-Process powershell -Verb RunAs -ArgumentList $arguments }
        catch { Write-Host "The DNS rule was not changed: $($_.Exception.Message)" -ForegroundColor Yellow }
    }
}

if (-not $WhatIfPreference) { Write-Host 'Close every browser window, then open your site again.' }
