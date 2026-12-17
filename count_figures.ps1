$text = Get-Content 'C:\Users\JSD\Desktop\organic_제출\report\report.md' -Raw
Write-Output "Figures: $(($text | Select-String -Pattern '!\[' | Measure-Object).Count)"
Write-Output "Sections: $(($text | Select-String -Pattern '^## ' | Measure-Object).Count)"
Write-Output "Chars: $($text.Length)"
