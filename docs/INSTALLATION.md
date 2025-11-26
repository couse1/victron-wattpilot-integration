# Guide d'Installation Complet

Ce guide vous accompagne pas à pas pour installer et configurer l'intégration Victron-Wattpilot.

## Prérequis

- ✅ Victron MultiPlus II GX avec accès SSH activé
- ✅ Batterie Dyness 10kWh connectée
- ✅ Onduleur Fronius Primo 3kW configuré
- ✅ Fronius Wattpilot 22kW (7.4kW en monophasé)
- ✅ Fronius Smart Meter installé
- ✅ Victron ET112 installé
- ✅ Tous les appareils sur le même réseau WiFi

## Étape 1: Activer l'accès SSH sur le Venus OS

1. Sur le MultiPlus II GX, aller dans **Settings** > **General**
2. Activer **SSH on LAN**
3. Noter l'adresse IP du Venus OS (ex: 192.168.1.50)

## Étape 2: Installer Node-RED sur le Venus OS

Node-RED peut être installé directement sur le Venus OS.

### Via SSH

```bash
# Se connecter au Venus OS
ssh root@venus.local
# Mot de passe par défaut (vérifier votre documentation)

# Mettre à jour les paquets
opkg update

# Installer Node-RED
opkg install node-red

# Démarrer Node-RED
/etc/init.d/node-red start

# Activer le démarrage automatique
/etc/init.d/node-red enable
```

### Via l'interface VRM (méthode alternative)

1. Aller sur https://vrm.victronenergy.com
2. Sélectionner votre installation
3. Aller dans **Settings** > **Venus OS Large**
4. Activer **Node-RED**

## Étape 3: Installer les dépendances Python

Les scripts Python nécessitent quelques bibliothèques.

```bash
# Se connecter au Venus OS via SSH
ssh root@venus.local

# Installer pip si nécessaire
opkg install python3-pip

# Créer un dossier pour les scripts
mkdir -p /data/scripts

# Copier requirements.txt (via SCP depuis votre ordinateur)
# Depuis votre ordinateur:
scp requirements.txt root@venus.local:/data/scripts/

# Sur le Venus OS, installer les dépendances
cd /data/scripts
pip3 install -r requirements.txt
```

## Étape 4: Copier les fichiers du projet

### Méthode 1: Via SCP (recommandé)

Depuis votre ordinateur (où vous avez cloné ce projet):

```bash
# Copier les scripts
scp scripts/*.py root@venus.local:/data/scripts/

# Copier les configurations
scp -r config root@venus.local:/data/

# Vérifier que les fichiers sont bien copiés
ssh root@venus.local "ls -l /data/scripts/"
```

### Méthode 2: Via WinSCP (Windows)

1. Télécharger WinSCP: https://winscp.net/
2. Se connecter à `venus.local` avec le compte `root`
3. Naviguer vers `/data/`
4. Créer les dossiers `scripts` et `config`
5. Copier les fichiers depuis votre ordinateur

## Étape 5: Configurer les fichiers de configuration

### Configuration Victron

Éditer `/data/config/victron-config.json`:

```bash
ssh root@venus.local
nano /data/config/victron-config.json
```

Remplir:
- `portal_id`: Votre Portal ID VRM (visible dans VRM sous Settings)
- `api_token`: Générer un token dans VRM > Settings > API Access
- `installation_id`: ID de votre installation

**Comment trouver votre Portal ID:**
1. Aller sur https://vrm.victronenergy.com
2. Se connecter à votre compte
3. Le Portal ID est affiché dans l'URL et dans Settings

### Configuration Wattpilot

Éditer `/data/config/wattpilot-config.json`:

```bash
nano /data/config/wattpilot-config.json
```

Remplir:
- `ip_address`: Adresse IP du Wattpilot (ex: 192.168.1.100)
- `password`: Mot de passe du Wattpilot (visible dans l'app Fronius Wattpilot)
- `serial`: Numéro de série du Wattpilot

**Comment trouver l'adresse IP du Wattpilot:**
1. Ouvrir l'app Fronius Wattpilot
2. Aller dans Paramètres > Réseau
3. Noter l'adresse IP affichée

## Étape 6: Tester les scripts Python

Avant d'importer le flow Node-RED, tester que les scripts fonctionnent:

```bash
ssh root@venus.local
cd /data/scripts

# Tester Victron MQTT
python3 victron-mqtt.py

# Devrait afficher les données Victron
# Appuyer sur Ctrl+C pour arrêter

# Tester Wattpilot API
python3 wattpilot-api.py

# Devrait afficher le statut du Wattpilot
```

Si vous obtenez des erreurs, vérifier:
- Les adresses IP dans les fichiers de configuration
- Que tous les appareils sont bien sur le même réseau
- Que le Wattpilot est allumé et connecté

## Étape 7: Importer le flow Node-RED

1. Ouvrir Node-RED dans un navigateur: http://venus.local:1880
2. Cliquer sur le menu hamburger (☰) en haut à droite
3. Sélectionner **Import**
4. Copier le contenu de `node-red/flows.json`
5. Coller dans la zone de texte
6. Cliquer sur **Import**

### Installer les nodes Node-RED nécessaires

Dans Node-RED:
1. Menu (☰) > **Manage palette**
2. Onglet **Install**
3. Rechercher et installer (OBLIGATOIRE):
   - `node-red-dashboard` (pour l'interface utilisateur)
   - `node-red-contrib-victron` (pour l'intégration Victron native)

**Important:** Le package `node-red-contrib-victron` est OBLIGATOIRE pour ce flow!

## Étape 8: Configurer les nodes Victron

Grâce aux nodes Victron, la configuration est automatique!

1. Dans Node-RED, double-cliquer sur un node Victron (ex: "Battery SOC")
2. Le node détecte automatiquement votre système Victron
3. Sélectionner le device approprié dans la liste déroulante:
   - **Battery** → Sélectionner "Dyness Battery" ou votre batterie
   - **Solar Charger** → Sélectionner "Fronius Primo"
   - **System** → Sélectionner "Venus OS System"

**Note:** Si les devices n'apparaissent pas:
- Vérifier que MQTT est activé sur le Venus OS
- Redémarrer Node-RED: `/etc/init.d/node-red restart`
- Attendre 30 secondes pour l'auto-découverte

## Étape 9: Déployer et tester

1. Cliquer sur **Deploy** (bouton rouge en haut à droite)
2. Aller dans l'onglet **Debug** à droite
3. Vérifier que des messages arrivent
4. Ouvrir le dashboard: http://venus.local:1880/ui

Vous devriez voir:
- Les données Victron (SOC batterie, puissance PV, etc.)
- Le statut du Wattpilot
- Le sélecteur de mode de priorité

## Étape 10: Tester les modes de priorité

1. Dans le dashboard, sélectionner un mode (ex: "Équilibré")
2. Observer les logs dans l'onglet Debug
3. Vérifier que le Wattpilot réagit correctement

**Test recommandé:**
1. Connecter la voiture au Wattpilot
2. Sélectionner le mode "Eco uniquement"
3. Vérifier que la charge démarre uniquement quand il y a du surplus solaire

## Dépannage

### Node-RED ne démarre pas

```bash
# Vérifier le statut
/etc/init.d/node-red status

# Voir les logs
journalctl -u node-red -f
```

### Les scripts Python ne fonctionnent pas

```bash
# Vérifier que Python 3 est installé
python3 --version

# Vérifier les dépendances
pip3 list | grep paho
pip3 list | grep websockets
```

### Le Wattpilot ne répond pas

1. Vérifier que le Wattpilot est sur le même réseau
2. Faire un ping: `ping 192.168.1.XXX`
3. Vérifier le mot de passe dans la configuration
4. Redémarrer le Wattpilot

### Les nodes Victron ne détectent pas les devices

1. Vérifier que MQTT est activé sur le Venus OS:
   - Settings > Services > MQTT on LAN > Enabled
2. Redémarrer Node-RED:
   ```bash
   /etc/init.d/node-red restart
   ```
3. Attendre 30-60 secondes pour l'auto-découverte
4. Vérifier la connexion MQTT:
   ```bash
   mosquitto_sub -h venus.local -t "N/#" -v
   ```
5. Dans Node-RED, vérifier le node "victron-system" (configuration)

## Prochaines étapes

Consultez:
- [CONFIGURATION.md](CONFIGURATION.md) pour personnaliser les règles de priorité
- [API.md](API.md) pour comprendre les API utilisées

## Support

Si vous rencontrez des problèmes:
1. Vérifier les logs dans Node-RED (onglet Debug)
2. Vérifier les logs système: `journalctl -f`
3. Consulter la documentation Victron: https://www.victronenergy.com/live/
