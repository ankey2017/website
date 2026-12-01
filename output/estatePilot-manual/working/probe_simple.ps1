$ErrorActionPreference = 'Continue'
$docx = 'E:\vscode\zhouji\webHome\output\estatePilot-manual\stage3\物管通EstatePilot简易手册.docx'
$log  = 'E:\vscode\zhouji\webHome\output\estatePilot-manual\working\page_report_simple.txt'
$pdf  = 'E:\vscode\zhouji\webHome\output\estatePilot-manual\working\preview_simple.pdf'

$sb = New-Object System.Text.StringBuilder
try {
  $w = New-Object -ComObject Word.Application
  $w.Visible = $false
  $w.DisplayAlerts = 0
  $d = $w.Documents.Open($docx, $false, $true)
  [void]$sb.AppendLine('TOTAL=' + $d.ComputeStatistics(2))
  $d.ExportAsFixedFormat($pdf, 17)
  foreach ($p in $d.Paragraphs) {
    $t = $p.Range.Text
    if ($t -eq $null) { continue }
    $tt = $t.Trim()
    if ($tt.Length -eq 0) { continue }
    if ($tt -match '^操作 \d+' -or $tt -match '^[一二三四]、' -or $tt -match '^（[一二]）') {
      [void]$sb.AppendLine(([string]$p.Range.Information(3)) + "`t" + $tt)
    }
  }
  $d.Close(0)
} catch {
  [void]$sb.AppendLine('ERR: ' + $_.Exception.Message)
}
[System.IO.File]::WriteAllText($log, $sb.ToString(), (New-Object System.Text.UTF8Encoding($false)))
try { $w.Quit() } catch {}
