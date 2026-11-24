param([string]$SourceDir,[string]$Fixture,[string]$Transfers,[string]$Inputs)
$ErrorActionPreference='Stop'
$domain=@(Get-ChildItem -LiteralPath $SourceDir -Recurse -File -Filter '*.cs' | ForEach-Object FullName)
Add-Type -Path ($domain + @($Fixture,$Transfers)) -IgnoreWarnings -WarningAction SilentlyContinue
$rows=@(
  foreach($item in (Get-Content -LiteralPath $Inputs -Encoding utf8 -Raw | ConvertFrom-Json)){
    $result=[CandidateOrderCheck]::Run('audit',0,$item.before,$item.action)
    [pscustomobject]@{system='eshop';input=$item;output=$result.output;after=$result.after;trace=@([BranchWitness]::Hits)}
  }
  foreach($codes in @(@(201,201),@(400),@(201,400))){
    [BranchWitness]::Hits.Clear()
    $result=[TransferCheck]::Run([int[]]$codes)
    [pscustomobject]@{system='banking';input=$codes;output=$result;trace=@([BranchWitness]::Hits)}
  }
)
ConvertTo-Json -InputObject $rows -Depth 9 -Compress
