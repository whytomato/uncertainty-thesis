param([string]$Archive,[string]$Fixture,[string]$InputPath)
$ErrorActionPreference='Stop'
$sourceFiles=@(Get-ChildItem -LiteralPath (Join-Path $Archive 'source') -Recurse -File -Filter '*.cs' | ForEach-Object {$_.FullName})
Add-Type -Path ($sourceFiles + @($Fixture)) -IgnoreWarnings -WarningAction SilentlyContinue
$records=@(foreach($item in (Get-Content -LiteralPath $InputPath -Raw | ConvertFrom-Json)){
  [CandidateOrderCheck]::Run($item.id,$item.side,$item.status,$item.action)
})
ConvertTo-Json -InputObject $records -Depth 6 -Compress
