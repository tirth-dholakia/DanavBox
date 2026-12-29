<#
.SYNOPSIS
    Sends DNS lookups for DanavBox projects (*.loc) to the DanavBox DNS container.

.DESCRIPTION
    Adds one Windows NRPT rule for the project suffix only. All other lookups keep
    using your normal DNS or VPN. Run it again at any time to update the rule.
    "./danav dns windows" prints this command with the right values filled in.

.EXAMPLE
    .\setup-windows-dns.ps1 -Tld loc -Nameserver 172.28.217.78
.EXAMPLE
    .\setup-windows-dns.ps1 -Status
.EXAMPLE
    .\setup-windows-dns.ps1 -Remove
#>
[CmdletBinding(DefaultParameterSetName = 'Add')]
param(
    [Parameter(ParameterSetName = 'Add')]
    [Parameter(ParameterSetName = 'Status')]
    [ValidatePattern('^\.?[a-z0-9]([a-z0-9.-]*[a-z0-9])?$')]
    [string]$Tld = 'loc',

    # In WSL's default network mode this must be WSL's own address:
    # Windows does not pass DNS (UDP) from 127.0.0.1 into WSL.
    [Parameter(ParameterSetName = 'Add')]
    [ipaddress]$Nameserver = '127.0.0.1',

    [Parameter(ParameterSetName = 'Remove', Mandatory = $true)]
    [switch]$Remove,

    [Parameter(ParameterSetName = 'Status', Mandatory = $true)]
    [switch]$Status
)

$ErrorActionPreference = 'Stop'
$RuleName = 'DanavBox'
$Namespace = '.' + $Tld.TrimStart('.').ToLowerInvariant()

function Get-DanavRule {
    @(Get-DnsClientNrptRule | Where-Object { $_.Comment -eq $RuleName })
}

function Test-DanavName {
    $name = "danavbox-check-$(Get-Random)$Namespace"
    $answer = Resolve-DnsName -Name $name -Type A -DnsOnly -ErrorAction SilentlyContinue
    if ($answer.IPAddress -contains '127.0.0.1') {
        Write-Host "Working: $name resolves to 127.0.0.1" -ForegroundColor Green
    }
    else {
        Write-Host "Not working yet: $name did not resolve to 127.0.0.1." -ForegroundColor Yellow
        Write-Host 'In Ubuntu, check that DNS is running with: ./danav dns test'
    }
}

if ($Status) {
    $rules = Get-DanavRule
    if ($rules.Count -eq 0) {
        Write-Host 'No DanavBox DNS rule is installed.'
        return
    }
    foreach ($rule in $rules) {
        Write-Host "Rule: *$($rule.Namespace) -> $($rule.NameServers -join ', ')"
    }
    Test-DanavName
    return
}

$identity = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
if (-not $identity.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Write-Host 'Changing DNS rules needs administrator rights.' -ForegroundColor Red
    Write-Host 'Open PowerShell with "Run as administrator" and run this again.'
    exit 1
}

# Replacing DanavBox's own rule keeps this safe to repeat. Other rules are left alone.
Get-DanavRule | ForEach-Object { Remove-DnsClientNrptRule -Name $_.Name -Force }

if ($Remove) {
    Clear-DnsClientCache
    Write-Host 'Removed the DanavBox DNS rule.' -ForegroundColor Green
    return
}

$others = @(Get-DnsClientNrptRule | Where-Object { $_.Namespace -contains $Namespace })
if ($others.Count -gt 0) {
    Write-Host "Another program already has a DNS rule for *$Namespace, so this may not work." -ForegroundColor Yellow
}

Add-DnsClientNrptRule -Namespace $Namespace -NameServers $Nameserver.IPAddressToString `
    -Comment $RuleName -DisplayName $RuleName
Clear-DnsClientCache
Write-Host "Added: *$Namespace -> $Nameserver" -ForegroundColor Green
Test-DanavName
