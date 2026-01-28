# Vector DB, ChromaDB, and Document Metadata DB Reset Script
# Usage: .\reset_vector_db.ps1

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Complete Database Reset" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

$chromaDbPath = "data\chroma_db"
$documentDbPath = "data\documents.db"

$itemsToDelete = @()

# Check ChromaDB
if (Test-Path $chromaDbPath) {
    $itemCount = (Get-ChildItem -Path $chromaDbPath -Recurse -File | Measure-Object).Count
    $itemsToDelete += "ChromaDB folder ($itemCount files)"
}

# Check Document Metadata DB
if (Test-Path $documentDbPath) {
    $itemsToDelete += "Document Metadata DB (documents.db)"
}

if ($itemsToDelete.Count -eq 0) {
    Write-Host ""
    Write-Host "No databases found to delete." -ForegroundColor Yellow
    Write-Host "ChromaDB: $chromaDbPath" -ForegroundColor Gray
    Write-Host "Document DB: $documentDbPath" -ForegroundColor Gray
    exit 0
}

Write-Host ""
Write-Host "Items to delete:" -ForegroundColor Yellow
foreach ($item in $itemsToDelete) {
    Write-Host "  - $item" -ForegroundColor White
}

$confirm = Read-Host "`nDelete all databases? This will remove ALL document metadata and vector embeddings. (yes/no)"

if ($confirm -eq "yes" -or $confirm -eq "y") {
    try {
        # Delete ChromaDB
        if (Test-Path $chromaDbPath) {
            Remove-Item -Path $chromaDbPath -Recurse -Force
            Write-Host ""
            Write-Host "ChromaDB folder deleted successfully." -ForegroundColor Green
            New-Item -ItemType Directory -Path $chromaDbPath -Force | Out-Null
            Write-Host "Empty ChromaDB folder created." -ForegroundColor Green
        }
        
        # Delete Document Metadata DB
        if (Test-Path $documentDbPath) {
            Remove-Item -Path $documentDbPath -Force
            Write-Host "Document Metadata DB deleted successfully." -ForegroundColor Green
        }
        
        Write-Host ""
        Write-Host "============================================================" -ForegroundColor Cyan
        Write-Host "Reset Complete!" -ForegroundColor Green
        Write-Host "============================================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Next steps:" -ForegroundColor Yellow
        Write-Host "1. Restart the server" -ForegroundColor White
        Write-Host "2. Add documents again" -ForegroundColor White
        Write-Host "3. A new collection will be created with the correct embedding dimension" -ForegroundColor White
    }
    catch {
        Write-Host ""
        Write-Host "Error: $_" -ForegroundColor Red
        exit 1
    }
}
else {
    Write-Host ""
    Write-Host "Reset cancelled." -ForegroundColor Yellow
}
