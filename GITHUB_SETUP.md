# 🚀 Publication sur GitHub

Guide pour publier ce projet sur GitHub.

## 📋 Prérequis

1. **Compte GitHub:** https://github.com/signup
2. **Git installé:** https://git-scm.com/downloads
3. **Configuration Git:**
   ```bash
   git config --global user.name "Votre Nom"
   git config --global user.email "votre@email.com"
   ```

## 🔐 Avant de commencer - IMPORTANT!

### ⚠️ Ne JAMAIS commit vos mots de passe!

Le `.gitignore` est configuré pour exclure:
- ❌ `config/victron-config.json` (contient Portal ID)
- ❌ `config/wattpilot-config.json` (contient mot de passe Wattpilot)

**Fichiers inclus dans GitHub:**
- ✅ `config/*.json.example` (templates sans données sensibles)
- ✅ Tout le reste du code

### 🔄 Copier vos configs (si pas déjà fait)

```bash
# Sur votre PC local
cd config

# Créer vos configs réelles à partir des exemples
copy victron-config.json.example victron-config.json
copy wattpilot-config.json.example wattpilot-config.json

# Éditer avec vos vraies valeurs
notepad victron-config.json
notepad wattpilot-config.json
```

Les fichiers `*.json` sont ignorés par Git, seuls les `*.json.example` seront publiés.

## 📦 Étape 1: Créer un dépôt GitHub

### Option A: Via l'interface web (recommandé)

1. **Aller sur GitHub:** https://github.com/new
2. **Remplir:**
   - Repository name: `victron-wattpilot-integration`
   - Description: `Intégration intelligente Victron MultiPlus II + Fronius Wattpilot avec Node-RED`
   - Visibilité: **Public** (pour partager) ou **Private** (personnel)
   - ❌ Ne pas cocher "Initialize with README" (on a déjà un README)
3. **Cliquer:** Create repository
4. **Noter l'URL:** `https://github.com/VOTRE_USERNAME/victron-wattpilot-integration.git`

### Option B: Via GitHub CLI (avancé)

```bash
# Installer GitHub CLI: https://cli.github.com/
gh auth login
gh repo create victron-wattpilot-integration --public --source=. --remote=origin
```

## 🔧 Étape 2: Initialiser Git localement

Ouvrir PowerShell dans le dossier du projet:

```powershell
# Se placer dans le projet
cd C:\Users\sebam\CascadeProjects\windsurf-project-4

# Initialiser Git
git init

# Ajouter tous les fichiers
git add .

# Vérifier les fichiers à commit (vos configs ne doivent PAS apparaître!)
git status

# Premier commit
git commit -m "Initial commit - Victron-Wattpilot Integration v2.0

- Intégration Victron via nodes Node-RED officiels
- Intégration Wattpilot via WebSocket
- 5 modes de gestion des priorités
- Dashboard Node-RED complet
- Scripts Python pour contrôle avancé
- Documentation complète"
```

## 🌐 Étape 3: Pousser sur GitHub

```powershell
# Ajouter le remote GitHub (remplacer VOTRE_USERNAME)
git remote add origin https://github.com/VOTRE_USERNAME/victron-wattpilot-integration.git

# Vérifier le remote
git remote -v

# Pousser vers GitHub
git branch -M main
git push -u origin main
```

**Si demande de login:**
- Username: Votre nom d'utilisateur GitHub
- Password: Utiliser un **Personal Access Token** (pas votre mot de passe!)
  - Créer un token: https://github.com/settings/tokens
  - Permissions: `repo` (full control)

## ✅ Étape 4: Vérifier sur GitHub

1. Aller sur: `https://github.com/VOTRE_USERNAME/victron-wattpilot-integration`
2. Vérifier que tous les fichiers sont là
3. **Vérifier qu'il n'y a PAS:**
   - ❌ `config/victron-config.json`
   - ❌ `config/wattpilot-config.json`
4. **Vérifier qu'il y a bien:**
   - ✅ `config/victron-config.json.example`
   - ✅ `config/wattpilot-config.json.example`

## 📝 Étape 5: Améliorer le dépôt (optionnel)

### Ajouter des badges

Éditer `README.md` et ajouter en haut:

```markdown
# Victron-Wattpilot Integration

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Node-RED](https://img.shields.io/badge/Node--RED-2.0+-red.svg)](https://nodered.org)
[![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)](https://www.python.org)
[![Victron](https://img.shields.io/badge/Victron-Venus%20OS-orange.svg)](https://www.victronenergy.com)

Intégration intelligente Victron MultiPlus II + Fronius Wattpilot avec Node-RED
```

### Ajouter des topics GitHub

Sur GitHub:
1. Aller dans Settings > General
2. Section "Topics"
3. Ajouter:
   - `victron`
   - `node-red`
   - `wattpilot`
   - `fronius`
   - `home-automation`
   - `solar-energy`
   - `ev-charging`

### Créer une LICENSE

```bash
# Ajouter un fichier LICENSE (MIT par exemple)
# Sur GitHub: Add file > Create new file > LICENSE
# Choisir: MIT License
```

## 🔄 Mises à jour futures

Pour pousser des modifications:

```powershell
# Voir les modifications
git status

# Ajouter les fichiers modifiés
git add .

# Commit avec message descriptif
git commit -m "Description des changements"

# Pousser vers GitHub
git push
```

### Exemple de workflow de mise à jour:

```powershell
# 1. Modifier des fichiers (par exemple: améliorer priority-manager.py)

# 2. Vérifier les changements
git status
git diff

# 3. Ajouter et commiter
git add scripts/priority-manager.py
git commit -m "Amélioration: ajout hystérésis sur température batterie"

# 4. Pousser
git push

# 5. Vérifier sur GitHub
```

## 🏷️ Créer une release (version)

Quand vous avez une version stable:

```bash
# Créer un tag
git tag -a v2.0.0 -m "Version 2.0.0 - Nodes Victron natifs"

# Pousser le tag
git push origin v2.0.0
```

Puis sur GitHub:
1. Aller dans "Releases"
2. "Draft a new release"
3. Choisir le tag v2.0.0
4. Ajouter notes de version (copier de CHANGELOG.md)
5. Publier

## 📢 Partager votre projet

### Sur la communauté Victron

Forum: https://community.victronenergy.com/

**Exemple de post:**
```
Titre: [Share] Victron-Wattpilot Integration with Priority Management

Bonjour,

J'ai créé une intégration complète pour gérer intelligemment 
la charge entre une batterie Victron et une borne Fronius Wattpilot.

Fonctionnalités:
- 5 modes de priorité configurables
- Interface Node-RED avec dashboard
- Scripts Python pour contrôle avancé
- Documentation complète

GitHub: https://github.com/VOTRE_USERNAME/victron-wattpilot-integration

N'hésitez pas à tester et donner vos retours!
```

### Sur Node-RED flows

Bibliothèque: https://flows.nodered.org/

Vous pouvez publier votre flow pour que d'autres l'utilisent.

## 🤝 Contribuer

Si vous voulez accepter des contributions:

1. **Créer un CONTRIBUTING.md**
2. **Activer les Issues** sur GitHub
3. **Créer des templates** pour Issues et Pull Requests

## 📊 Statistiques

GitHub vous donnera automatiquement:
- Nombre de vues
- Nombre de clones
- Stars ⭐
- Forks 🍴

## 🆘 Problèmes courants

### Erreur: "remote origin already exists"

```bash
git remote remove origin
git remote add origin https://github.com/VOTRE_USERNAME/victron-wattpilot-integration.git
```

### Erreur: "failed to push some refs"

```bash
# Pull d'abord (si vous avez modifié sur GitHub)
git pull origin main --rebase
git push
```

### J'ai commit un mot de passe par erreur!

```bash
# AVANT de pousser:
git reset HEAD~1  # Annule le dernier commit
# Corriger le problème, puis recommiter

# APRÈS avoir poussé (plus complexe):
# Il faut réécrire l'historique Git
# Voir: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
```

## 🎉 C'est fait!

Votre projet est maintenant sur GitHub! 🚀

**Prochaines étapes:**
- Partager le lien avec la communauté
- Créer des issues pour les améliorations futures
- Accepter des pull requests de contributeurs
- Ajouter des screenshots du dashboard
- Créer un wiki avec tutoriels vidéo

---

**URL de votre projet:**
```
https://github.com/VOTRE_USERNAME/victron-wattpilot-integration
```

**N'oubliez pas de remplacer VOTRE_USERNAME par votre vrai nom d'utilisateur GitHub!**
