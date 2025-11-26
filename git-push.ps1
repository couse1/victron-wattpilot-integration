# Script PowerShell pour pousser vers GitHub
# Victron-Wattpilot Integration

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "🚀 Git Push - Victron-Wattpilot" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Vérifier si Git est initialisé
if (-not (Test-Path ".git")) {
    Write-Host "❌ Pas de repository Git!" -ForegroundColor Red
    Write-Host "Exécutez d'abord: .\git-init.ps1" -ForegroundColor Yellow
    exit 1
}

# Vérifier la branche
$currentBranch = git branch --show-current

if ([string]::IsNullOrWhiteSpace($currentBranch)) {
    Write-Host "📝 Création de la branche 'main'..." -ForegroundColor Yellow
    git branch -M main
    $currentBranch = "main"
}

Write-Host "✓ Branche actuelle: $currentBranch" -ForegroundColor Green
Write-Host ""

# Vérifier le remote
$remoteUrl = git remote get-url origin 2>$null

if ([string]::IsNullOrWhiteSpace($remoteUrl)) {
    Write-Host "❌ Pas de remote 'origin' configuré!" -ForegroundColor Red
    Write-Host "Exécutez d'abord: .\git-init.ps1" -ForegroundColor Yellow
    exit 1
}

Write-Host "✓ Remote origin: $remoteUrl" -ForegroundColor Green
Write-Host ""

# Vérifier qu'il y a quelque chose à pousser
$status = git status --porcelain

if ([string]::IsNullOrWhiteSpace($status)) {
    $ahead = git rev-list --count origin/$currentBranch..$currentBranch 2>$null
    
    if ($ahead -eq "0" -or [string]::IsNullOrWhiteSpace($ahead)) {
        Write-Host "✓ Rien à pousser, tout est à jour!" -ForegroundColor Green
        exit 0
    }
} else {
    Write-Host "⚠ Vous avez des modifications non commitées!" -ForegroundColor Yellow
    Write-Host ""
    git status --short
    Write-Host ""
    
    $commit = Read-Host "Voulez-vous les commiter maintenant? (o/n)"
    
    if ($commit -eq "o" -or $commit -eq "O") {
        Write-Host ""
        $message = Read-Host "Message du commit"
        
        if ([string]::IsNullOrWhiteSpace($message)) {
            $message = "Update - $(Get-Date -Format 'yyyy-MM-dd HH:mm')"
        }
        
        git add .
        git commit -m $message
        Write-Host "  ✓ Commit créé" -ForegroundColor Green
        Write-Host ""
    } else {
        Write-Host "❌ Push annulé" -ForegroundColor Red
        exit 0
    }
}

Write-Host "🚀 Push vers GitHub..." -ForegroundColor Yellow
Write-Host ""

# Tenter le push
try {
    git push -u origin $currentBranch
    
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host "✅ Push réussi!" -ForegroundColor Green
    Write-Host "=====================================" -ForegroundColor Cyan
    Write-Host ""
    
    # Extraire le username et repo name
    if ($remoteUrl -match "github\.com[:/]([^/]+)/([^.]+)") {
        $username = $matches[1]
        $reponame = $matches[2]
        $webUrl = "https://github.com/$username/$reponame"
        
        Write-Host "🌐 Voir sur GitHub:" -ForegroundColor Yellow
        Write-Host "   $webUrl" -ForegroundColor Cyan
        Write-Host ""
        
        $open = Read-Host "Voulez-vous ouvrir dans le navigateur? (o/n)"
        if ($open -eq "o" -or $open -eq "O") {
            Start-Process $webUrl
        }
    }
    
} catch {
    Write-Host ""
    Write-Host "=====================================" -ForegroundColor Red
    Write-Host "❌ Erreur lors du push!" -ForegroundColor Red
    Write-Host "=====================================" -ForegroundColor Red
    Write-Host ""
    
    Write-Host "💡 Solutions possibles:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "1. Si erreur 'repository not found':" -ForegroundColor White
    Write-Host "   - Créez le dépôt sur https://github.com/new" -ForegroundColor Cyan
    Write-Host "   - Nom: victron-wattpilot-integration" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "2. Si erreur d'authentification:" -ForegroundColor White
    Write-Host "   - Créez un Personal Access Token sur:" -ForegroundColor Cyan
    Write-Host "     https://github.com/settings/tokens" -ForegroundColor Cyan
    Write-Host "   - Permissions: 'repo' (full control)" -ForegroundColor Cyan
    Write-Host "   - Utilisez le token comme mot de passe" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "3. Si erreur 'rejected':" -ForegroundColor White
    Write-Host "   - Faites d'abord: git pull origin $currentBranch --rebase" -ForegroundColor Cyan
    Write-Host "   - Puis réessayez le push" -ForegroundColor Cyan
    Write-Host ""
    
    exit 1
}

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "📚 Prochaines étapes:" -ForegroundColor Yellow
Write-Host ""
Write-Host "- Ajouter une description sur GitHub" -ForegroundColor White
Write-Host "- Ajouter des topics (victron, node-red, wattpilot)" -ForegroundColor White
Write-Host "- Créer une release (git tag v2.0.0)" -ForegroundColor White
Write-Host "- Partager sur la communauté Victron" -ForegroundColor White
Write-Host ""
Write-Host "Voir GITHUB_SETUP.md pour plus de détails" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
