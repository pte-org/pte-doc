<#
.SYNOPSIS
  Open every report in Word/Excel, refresh its tables of contents and figures in memory,
  count pages and optionally export PDF previews. The report files are never modified.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File tools/verify_office.ps1
  powershell -ExecutionPolicy Bypass -File tools/verify_office.ps1 -ExportPdf
  powershell -ExecutionPolicy Bypass -File tools/verify_office.ps1 -Filter 'Report 4*'

  Results go to tools/out/<timestamp>/office-verification.json (and the PDFs when -ExportPdf).
  Close the reports in Word/Excel first. Adapted from SmartDroneInspection-Docs/tools/verify_office_reports.ps1.
#>
param(
    [switch]$ExportPdf,
    [string]$Filter = '*'
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$reportDir = Join-Path $root 'Report'
$outDir = Join-Path $PSScriptRoot ('out\' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -Path $outDir -ItemType Directory -Force | Out-Null

$files = Get-ChildItem -LiteralPath $reportDir -File |
    Where-Object { $_.Extension -in '.docx', '.xlsx' -and -not $_.Name.StartsWith('~$') } |
    Where-Object { $_.Name -like $Filter } |
    Sort-Object Name
$results = @()
$failed = 0
$word = $null
$excel = $null

function Release($comObject) {
    if ($comObject) { [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($comObject) }
}

try {
    foreach ($file in $files) {
        $path = $file.FullName
        $pdfPath = Join-Path $outDir ($file.BaseName + '.pdf')
        $before = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
        $result = [ordered]@{ file = $file.Name; opened = $false }
        $document = $null
        $workbook = $null
        try {
            if ($file.Extension -eq '.docx') {
                if (-not $word) {
                    $word = New-Object -ComObject Word.Application
                    $word.Visible = $false
                    $word.DisplayAlerts = 0
                    $word.AutomationSecurity = 3   # disable macros
                    $word.Options.UpdateLinksAtOpen = $false
                }
                Write-Output ($file.Name + ': opening in Word')
                # ConfirmConversions=false, ReadOnly=true, AddToRecentFiles=false.
                $document = $word.Documents.Open($path, $false, $true, $false)
                $pagesBefore = $document.ComputeStatistics(2)
                foreach ($toc in @($document.TablesOfContents)) { $toc.Update(); Release $toc }
                foreach ($tof in @($document.TablesOfFigures)) { $tof.Update(); Release $tof }
                $document.Repaginate()
                $result.opened = $true
                $result.pages = $document.ComputeStatistics(2)
                $result.pagesBeforeRefresh = $pagesBefore
                $result.tablesOfContents = $document.TablesOfContents.Count
                $result.tablesOfFigures = $document.TablesOfFigures.Count
                $result.inlineImages = $document.InlineShapes.Count
                $result.brokenFields = @($document.Fields | Where-Object { $_.Result.Text -like 'Error!*' } |
                    ForEach-Object { $_.Code.Text.Trim() })
                if ($ExportPdf) {
                    $document.ExportAsFixedFormat($pdfPath, 17)   # wdExportFormatPDF
                    $result.pdf = $pdfPath
                }
                Write-Output ('  {0} pages ({1} before refreshing the tables), {2} TOC, {3} broken fields' -f
                    $result.pages, $pagesBefore, $result.tablesOfContents, $result.brokenFields.Count)
            }
            else {
                if (-not $excel) {
                    $excel = New-Object -ComObject Excel.Application
                    $excel.Visible = $false
                    $excel.DisplayAlerts = $false
                    $excel.AskToUpdateLinks = $false
                    $excel.AutomationSecurity = 3
                }
                Write-Output ($file.Name + ': opening in Excel')
                $workbook = $excel.Workbooks.Open($path, 0, $true)   # UpdateLinks=0, ReadOnly=true
                $excel.CalculateFullRebuild()
                $sheets = @()
                $errorCells = @()
                foreach ($sheet in $workbook.Worksheets) {
                    $sheets += $sheet.Name
                    try {
                        # xlCellTypeFormulas (-4123) with xlErrors (16): formulas that evaluate to #REF!, #N/A, ...
                        $cells = $sheet.UsedRange.SpecialCells(-4123, 16)
                        foreach ($c in $cells) { $errorCells += ('{0}!{1} {2}' -f $sheet.Name, $c.Address($false, $false), $c.Text) }
                    }
                    catch { }   # SpecialCells throws when no cell matches
                    if ($ExportPdf) {
                        $sheet.PageSetup.Zoom = $false
                        $sheet.PageSetup.FitToPagesWide = 1
                        $sheet.PageSetup.FitToPagesTall = $false
                    }
                    Release $sheet
                }
                $result.opened = $true
                $result.sheets = $sheets
                $result.formulaErrors = $errorCells
                if ($ExportPdf) {
                    $workbook.ExportAsFixedFormat(0, $pdfPath)
                    $result.pdf = $pdfPath
                }
                Write-Output ('  {0} sheets, {1} formula errors after recalculation' -f $sheets.Count, $errorCells.Count)
            }
        }
        catch {
            $failed++
            $result.error = $_.Exception.Message
            Write-Warning ($file.Name + ': ' + $_.Exception.Message)
        }
        finally {
            if ($document) { $document.Close(0); Release $document }   # wdDoNotSaveChanges
            if ($workbook) { $workbook.Close($false); Release $workbook }
        }
        if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $before) {
            $failed++
            $result.error = 'Office modified the report file.'
            Write-Warning ($file.Name + ': Office modified the report file.')
        }
        $results += [pscustomobject]$result
    }
}
finally {
    if ($word) { try { $word.Quit() } catch { }; Release $word }
    if ($excel) { try { $excel.Quit() } catch { }; Release $excel }
}

$json = Join-Path $outDir 'office-verification.json'
$results | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $json -Encoding UTF8
Write-Output ('Checked {0} files, {1} failed. Results: {2}' -f $results.Count, $failed, $json)
if ($failed) { exit 1 }
