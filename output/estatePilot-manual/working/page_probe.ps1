$ErrorActionPreference = 'Stop'
$docx = 'E:\vscode\zhouji\webHome\output\estatePilot-manual\stage3\物管通EstatePilot用户操作手册.docx'
$out  = 'E:\vscode\zhouji\webHome\output\estatePilot-manual\working\page_map.json'
$log  = 'E:\vscode\zhouji\webHome\output\estatePilot-manual\working\page_report.txt'
"start" | Out-File -FilePath $log -Encoding UTF8

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
$doc = $word.Documents.Open($docx, $false, $true)
$doc.Fields.Update() | Out-Null
("TotalPages=" + $doc.ComputeStatistics(2)) | Out-File -FilePath $log -Encoding UTF8 -Append
("Paragraphs=" + $doc.Paragraphs.Count) | Out-File -FilePath $log -Encoding UTF8 -Append

$map = [ordered]@{}
$i = 0
foreach ($p in $doc.Paragraphs) {
  $i++
  $st = $p.Style.NameLocal
  if ($st -match '标题' -or $p.Range.Text -match '^任务 ' -or $p.Range.Text -match '^[一二三四五]、') {
    $t = $p.Range.Text.Trim()
    $pg = $p.Range.Information(3)
    if ($t.Length -gt 0) {
      ("{0} | p{1} | {2}" -f $st, $pg, $t) | Out-File -FilePath $log -Encoding UTF8 -Append
    }
  }
}

# 用与 HTML 相同的标题文本映射到 id
$pairs = @{
 '一、这本手册怎么用'='sec-1';
 '二、上手前先弄清三件事'='sec-2';
 '三、日常操作：按任务走'='sec-3';
 '四、常见报错与处理'='sec-4';
 '五、附录：新手第一周建议怎么做'='sec-5';
 '任务 1：登录与切换账号'='t1';
 '任务 2：查看首页看板，判断今天该干什么'='t2';
 '任务 3：新交付的楼栋，把房屋档案建起来'='t3';
 '任务 4：业主入住，把业主绑定到房屋'='t4';
 '任务 5：收一户的物业费并打印收据'='t5';
 '任务 6：月初批量生成本月应收'='t6';
 '任务 7：找出欠费户，登记一次催缴'='t7';
 '任务 8：业主来电报修，登记一张工单'='t8';
 '任务 9：派单给师傅，以及师傅完工回填'='t9';
 '任务 10：新增车位'='t10';
 '任务 11：登记车辆并绑定车位'='t11';
 '任务 12：查到期的停车费并通知续费'='t12';
 '任务 13：有人来访，登记进与出'='t13';
 '任务 14：发布停水停电公告'='t14';
 '任务 15：记一笔非物业费的收入或支出'='t15';
 '任务 16：月底导出收缴率报表'='t16';
 '任务 17：给新同事开账号、配权限'='t17';
 '任务 18：修改小区名称、收据抬头、催缴天数'='t18';
 '任务 19：查操作日志，弄清数据是谁改的'='t19';
 '任务 20：换电脑 / 备份数据'='t20'
}

$result = [ordered]@{}
$i = 0
foreach ($p in $doc.Paragraphs) {
  $i++
  $t = $p.Range.Text.Trim()
  foreach ($k in $pairs.Keys) {
    if ($t -eq $k -and -not $result.Contains($pairs[$k])) {
      $result[$pairs[$k]] = [int]$p.Range.Information(3)
    }
  }
}

$json = $result | ConvertTo-Json
[System.IO.File]::WriteAllText($out, $json, (New-Object System.Text.UTF8Encoding($false)))
("Mapped=" + $result.Count) | Out-File -FilePath $log -Encoding UTF8 -Append

$doc.Close(0)
$word.Quit()
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
"DONE" | Out-File -FilePath $log -Encoding UTF8 -Append
