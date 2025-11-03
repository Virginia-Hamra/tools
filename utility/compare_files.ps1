
$svnDir = "svn-repo"
$gitDir = "git-repo"

# Get XML files from both folders
$files1 = Get-ChildItem -Path $svnDir -Filter "*.xml"
$files2 = Get-ChildItem -Path $gitDir -Filter "*.xml"

# Compare file counts
if ($files1.Count -eq $files2.Count) {
    Write-Output "Both folders contain the same number of XML files: $($files1.Count) files."
} else {
    Write-Output "Mismatch: svnDir contains $($files1.Count) files, while gitDir contains $($files2.Count) files."
}

# Check for missing or extra files
$fileNames1 = $files1.Name
$fileNames2 = $files2.Name

$missingIngitDir = $fileNames1 | Where-Object { $_ -notin $fileNames2 }
$extraIngitDir = $fileNames2 | Where-Object { $_ -notin $fileNames1 }

if ($missingIngitDir) {
    Write-Output "Missing in gitDir: $($missingIngitDir -join ', ')"
}

if ($extraIngitDir) {
    Write-Output "Extra in gitDir: $($extraIngitDir -join ', ')"
}

if (-not $missingIngitDir -and -not $extraIngitDir) {
    Write-Output "Success: All files match between both folders."
}
