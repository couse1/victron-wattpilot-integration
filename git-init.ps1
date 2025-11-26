# Script PowerShell pour initialiser et pousser vers GitHub
# Victron-Wattpilot Integration

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "🚀 Git Init - Victron-Wattpilot" -ForegroundColor Cyan
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

# Vérifier si Git est installé
try {
    $gitVersion = git --version
    Write-Host "✓ Git détecté: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git n'est pas installé!" -ForegroundColor Red
    Write-Host "Téléchargez-le sur: https://git-scm.com/downloads" -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Demander le nom d'utilisateur GitHub
Write-Host "📝 Configuration GitHub" -ForegroundColor Yellow
Write-Host ""
$githubUsername = Read-Host "Entrez votre nom d'utilisateur GitHub"

if ([string]::IsNullOrWhiteSpace($githubUsername)) {
    Write-Host "❌ Nom d'utilisateur requis!" -ForegroundColor Red
    exit 1
}

$repoUrl = "https://github.com/$githubUsername/victron-wattpilot-integration.git"

Write-Host ""
Write-Host "🔍 Vérification avant commit..." -ForegroundColor Yellow

# Vérifier que les fichiers sensibles existent mais seront ignorés
$sensitiveFiles = @(
    "config\victron-config.json",
    "config\wattpilot-config.json"
)

foreach ($file in $sensitiveFiles) {
    if (Test-Path $file) {
        Write-Host "  ✓ $file trouvé (sera ignoré par Git)" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ $file n'existe pas encore" -ForegroundColor Yellow
    }
}

Write-Host ""
Write-Host "📦 Initialisation du dépôt Git..." -ForegroundColor Yellow

# Initialiser Git si pas déjà fait
if (-not (Test-Path ".git")) {
    git init
    Write-Host "  ✓ Repository Git initialisé" -ForegroundColor Green
} else {
    Write-Host "  ✓ Repository Git déjà initialisé" -ForegroundColor Green
}

Write-Host ""
Write-Host "📝 Ajout des fichiers..." -ForegroundColor Yellow

# Ajouter tous les fichiers
git add .

# Afficher le status
Write-Host ""
Write-Host "📊 Fichiers à commiter:" -ForegroundColor Cyan
git status --short

Write-Host ""
$confirm = Read-Host "Voulez-vous continuer? (o/n)"

if ($confirm -ne "o" -and $confirm -ne "O") {
    Write-Host "❌ Annulé" -ForegroundColor Red
    exit 0
}

Write-Host ""
Write-Host "💾 Création du commit..." -ForegroundColor Yellow

# Premier commit - Message sur plusieurs lignes
$commitMessage = @"
Initial commit - Victron-Wattpilot Integration v2.0

Fonctionnalites:
- Integration Victron via nodes Node-RED officiels
- Integration Wattpilot via WebSocket
- 5 modes de gestion des priorites
- Dashboard Node-RED complet
- Scripts Python pour controle avance
- Documentation complete
"@

git commit -m $commitMessage

Write-Host "  ✓ Commit créé" -ForegroundColor Green

Write-Host ""
Write-Host "🌐 Configuration du remote GitHub..." -ForegroundColor Yellow

# Vérifier si le remote existe déjà
$remoteExists = git remote get-url origin 2>$null

if ($remoteExists) {
    Write-Host "  ⚠ Remote 'origin' existe déjà: $remoteExists" -ForegroundColor Yellow
    $replace = Read-Host "Voulez-vous le remplacer? (o/n)"
    
    if ($replace -eq "o" -or $replace -eq "O") {
        git remote remove origin
        git remote add origin $repoUrl
        Write-Host "  ✓ Remote remplacé" -ForegroundColor Green
    }
} else {
    git remote add origin $repoUrl
    Write-Host "  ✓ Remote ajouté: $repoUrl" -ForegroundColor Green
}

Write-Host ""
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "✅ Git initialisé avec succès!" -ForegroundColor Green
Write-Host "=====================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "📋 Prochaines étapes:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Créez le dépôt sur GitHub:" -ForegroundColor White
Write-Host "   https://github.com/new" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Nom du dépôt: victron-wattpilot-integration" -ForegroundColor White
Write-Host ""
Write-Host "3. Ne PAS cocher 'Initialize with README'" -ForegroundColor White
Write-Host ""
Write-Host "4. Puis exécutez:" -ForegroundColor White
Write-Host "   git branch -M main" -ForegroundColor Cyan
Write-Host "   git push -u origin main" -ForegroundColor Cyan
Write-Host ""
Write-Host "5. Ou utilisez le script:" -ForegroundColor White
Write-Host "   .\git-push.ps1" -ForegroundColor Cyan
Write-Host ""

Write-Host "=====================================" -ForegroundColor Cyan
Write-Host "📚 Documentation:" -ForegroundColor Yellow
Write-Host "   Voir GITHUB_SETUP.md pour plus de détails" -ForegroundColor White
Write-Host "=====================================" -ForegroundColor Cyan
