# Runs CharacterSheet.jsx inside Illustrator
$root = (Resolve-Path "$PSScriptRoot\..\..").Path -replace '\\', '/'
$ai = New-Object -ComObject Illustrator.Application
$ai.UserInteractionLevel = -1
$ai.DoJavaScript("var ROOT = '$root';`n" + (Get-Content "$PSScriptRoot\CharacterSheet.jsx" -Raw))
