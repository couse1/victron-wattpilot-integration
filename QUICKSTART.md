# Guide de Démarrage Rapide

Installation et configuration en 5 étapes pour votre système Victron MultiPlus II GX + Fronius Wattpilot.

## 🎯 Objectif

Gérer intelligemment la charge entre votre batterie Dyness 10kWh et votre voiture électrique via le Wattpilot, en utilisant Node-RED et Python.

## ⚡ Installation Express (15 minutes)

### Étape 1: Préparer le Venus OS (5 min)

Sur le MultiPlus II GX:

1. **Activer SSH:**
   - Settings > General > SSH on LAN > ON
   - Noter l'adresse IP (ex: 192.168.1.50)

2. **Activer MQTT:**
   - Settings > Services > MQTT on LAN > Enabled

### Étape 2: Copier les fichiers (3 min)

Depuis votre ordinateur Windows:

```powershell
# Remplacer VENUS_IP par l'IP de votre MultiPlus II GX
$VENUS_IP = "192.168.1.50"

# Utiliser SCP ou WinSCP pour copier:
# - scripts/*.py → /data/scripts/
# - config/*.json → /data/config/
# - docs/*.md → /data/docs/
# - node-red/flows.json → /data/node-red/
```

**Avec WinSCP (recommandé pour Windows):**
1. Télécharger WinSCP: https://winscp.net/
2. Connexion: Hôte=`venus.local`, User=`root`, Mot de passe vide
3. Glisser-déposer les dossiers `scripts`, `config`, `docs` vers `/data/`

### Étape 3: Lancer l'installation (5 min)

Via SSH (PuTTY ou PowerShell):

```bash
# Se connecter
ssh root@venus.local

# Rendre le script exécutable
chmod +x /data/scripts/setup.sh

# Lancer l'installation
/data/scripts/setup.sh
```

Le script va:
- ✅ Installer Python3 et pip
- ✅ Installer Node-RED
- ✅ Installer les dépendances (paho-mqtt, websockets)
- ✅ Configurer MQTT
- ✅ Démarrer Node-RED

### Étape 4: Configurer (2 min)

#### A. Configuration Victron

```bash
nano /data/config/victron-config.json
```

Modifier:
```json
{
  "vrm": {
    "portal_id": "VOTRE_PORTAL_ID",  // ← Visible dans VRM
    ...
  }
}
```

**Trouver votre Portal ID:**
- Aller sur https://vrm.victronenergy.com
- Settings > VRM Portal ID

#### B. Configuration Wattpilot

```bash
nano /data/config/wattpilot-config.json
```

Modifier:
```json
{
  "wattpilot": {
    "ip_address": "192.168.1.XXX",  // ← IP du Wattpilot
    "password": "VOTRE_PASSWORD",   // ← Mot de passe Wattpilot
    ...
  }
}
```

**Trouver l'IP du Wattpilot:**
- App Fronius Wattpilot > Paramètres > Réseau

**Mot de passe:**
- Visible dans l'app Wattpilot > Paramètres > Connexion

### Étape 5: Importer Node-RED et tester (2 min)

1. **Ouvrir Node-RED:**
   - Navigateur: `http://venus.local:1880`

2. **Installer les nodes nécessaires:**
   - Menu (☰) > Manage palette > Install
   - Installer `node-red-dashboard` (interface)
   - Installer `node-red-contrib-victron` (OBLIGATOIRE - intégration Victron)

3. **Importer le flow:**
   - Menu (☰) > Import
   - Copier le contenu de `/data/node-red/flows.json`
   - Coller et cliquer Import

4. **Les nodes Victron se configurent automatiquement:**
   - Les devices sont détectés automatiquement
   - Si besoin, double-cliquer sur un node Victron pour sélectionner le bon device
   - Attendre 30s pour l'auto-découverte

5. **Déployer:**
   - Cliquer sur **Deploy** (bouton rouge)

6. **Vérifier:**
   - Onglet Debug (à droite) → Doit afficher des données
   - Dashboard: `http://venus.local:1880/ui`

## 🎮 Utilisation

### Via le Dashboard Node-RED

1. Ouvrir: `http://venus.local:1880/ui`

2. **Sélectionner un mode:**
   - **Équilibré** (recommandé) → Gestion automatique intelligente
   - **Batterie prioritaire** → Charge batterie en premier
   - **Voiture prioritaire** → Charge voiture en premier
   - **Eco uniquement** → Surplus solaire uniquement

3. **Surveiller:**
   - État batterie (SOC, puissance)
   - Production PV
   - Puissance réseau
   - État Wattpilot (connecté, en charge, puissance)

### Via les scripts Python

```bash
# Test Victron
python3 /data/scripts/victron-mqtt.py

# Test Wattpilot
python3 /data/scripts/wattpilot-api.py

# Lancer le gestionnaire de priorités
python3 /data/scripts/priority-manager.py
```

## 🔧 Modes de fonctionnement

### Mode Équilibré (par défaut)

**Logique:**
- SOC < 30% → Batterie prioritaire
- 30-50% → Partage (2kW max voiture)
- 50-90% → Surplus vers voiture
- SOC > 90% → Charge rapide voiture

**Utiliser quand:** Utilisation quotidienne normale

### Mode Batterie Prioritaire

**Logique:**
- SOC < 80% → Batterie uniquement
- SOC ≥ 80% → Surplus vers voiture

**Utiliser quand:** Vous privilégiez l'autonomie de la maison

### Mode Voiture Prioritaire

**Logique:**
- SOC < 20% → Batterie (minimum vital)
- SOC ≥ 20% → Voiture en charge rapide (32A)

**Utiliser quand:** Besoin urgent de recharger la voiture

### Mode Eco Uniquement

**Logique:**
- Charge uniquement avec le surplus solaire
- Pas de prélèvement sur batterie
- Pas de charge depuis le réseau

**Utiliser quand:** Maximiser l'autoconsommation solaire

## 📊 Vérification

### Tout fonctionne si:

✅ **Node-RED Dashboard** affiche:
- SOC batterie (%)
- Production PV (W)
- État Wattpilot

✅ **Debug Node-RED** affiche:
- Messages MQTT Victron
- Statut Wattpilot
- Décisions de priorité

✅ **Wattpilot** réagit:
- Démarre quand surplus disponible
- S'arrête quand batterie prioritaire
- Ajuste le courant selon le mode

### Problèmes courants

#### ❌ Pas de données Victron

**Solution:**
- Vérifier que MQTT est activé sur le Venus OS (Settings > Services > MQTT on LAN)
- Vérifier que `node-red-contrib-victron` est bien installé
- Redémarrer Node-RED: `/etc/init.d/node-red restart`
- Attendre 30s pour l'auto-découverte des devices
- Test: `mosquitto_sub -h venus.local -t "N/#" -v`

#### ❌ Wattpilot ne répond pas

**Solution:**
- Vérifier l'IP dans `wattpilot-config.json`
- Vérifier le mot de passe
- Test: `ping IP_DU_WATTPILOT`

#### ❌ Node-RED ne démarre pas

**Solution:**
- SSH: `/etc/init.d/node-red restart`
- Logs: `journalctl -u node-red -f`

## 🎓 Personnalisation

Pour aller plus loin:

1. **Modifier les seuils de SOC:**
   - Éditer `/data/config/priority-rules.json`
   - Changer les valeurs de `battery_soc`

2. **Ajuster les horaires:**
   - Mode `time_based` dans `priority-rules.json`
   - Définir heures creuses/pleines

3. **Créer vos propres règles:**
   - Consulter [docs/CONFIGURATION.md](docs/CONFIGURATION.md)

## 📚 Documentation complète

- [INSTALLATION.md](docs/INSTALLATION.md) - Installation détaillée
- [CONFIGURATION.md](docs/CONFIGURATION.md) - Configuration avancée
- [API.md](docs/API.md) - Documentation des API

## 🆘 Support

**Logs utiles:**
```bash
# Node-RED
journalctl -u node-red -f

# Scripts Python
tail -f /var/log/messages

# MQTT
mosquitto_sub -h venus.local -t "N/#" -v
```

**Ressources:**
- Victron Community: https://community.victronenergy.com/
- Fronius Wattpilot: Documentation dans l'app
- Node-RED: https://nodered.org/docs/

## ✨ Fonctionnalités futures

- [ ] Intégration avec les prévisions météo
- [ ] Programmation horaire avancée
- [ ] Notifications push (charge terminée, etc.)
- [ ] Dashboard mobile optimisé
- [ ] Export des statistiques

---

**Bon contrôle de charge! ⚡🚗🔋**
