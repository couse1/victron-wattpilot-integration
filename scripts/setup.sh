#!/bin/bash
# Script d'installation automatique pour Venus OS
# À exécuter sur le MultiPlus II GX via SSH

echo "=== Installation Victron-Wattpilot Integration ==="
echo ""

# Vérifier si on est sur Venus OS
if [ ! -f /opt/victronenergy/version ]; then
    echo "❌ Erreur: Ce script doit être exécuté sur Venus OS"
    exit 1
fi

echo "✓ Venus OS détecté"
VENUS_VERSION=$(cat /opt/victronenergy/version)
echo "  Version: $VENUS_VERSION"
echo ""

# Créer les dossiers nécessaires
echo "📁 Création des dossiers..."
mkdir -p /data/scripts
mkdir -p /data/config
mkdir -p /data/node-red
mkdir -p /data/logs
echo "✓ Dossiers créés"
echo ""

# Mettre à jour les paquets
echo "📦 Mise à jour des paquets..."
opkg update
echo "✓ Paquets mis à jour"
echo ""

# Installer Python3 et pip si nécessaire
if ! command -v python3 &> /dev/null; then
    echo "🐍 Installation de Python3..."
    opkg install python3
    opkg install python3-pip
    echo "✓ Python3 installé"
else
    echo "✓ Python3 déjà installé"
fi
echo ""

# Installer Node-RED si nécessaire
if ! command -v node-red &> /dev/null; then
    echo "🔴 Installation de Node-RED..."
    opkg install node-red
    echo "✓ Node-RED installé"
else
    echo "✓ Node-RED déjà installé"
fi
echo ""

# Installer les dépendances Python
echo "📚 Installation des dépendances Python..."
if [ -f /data/scripts/requirements.txt ]; then
    pip3 install -r /data/scripts/requirements.txt
    echo "✓ Dépendances installées"
else
    echo "⚠️  requirements.txt non trouvé"
    echo "   Installation manuelle des dépendances..."
    pip3 install paho-mqtt websockets requests python-dateutil
    echo "✓ Dépendances installées"
fi
echo ""

# Configurer Node-RED
echo "⚙️  Configuration de Node-RED..."
if [ ! -f /data/node-red/settings.js ]; then
    echo "module.exports = {
    uiPort: process.env.PORT || 1880,
    httpAdminRoot: '/',
    httpNodeRoot: '/api',
    functionGlobalContext: {},
    logging: {
        console: {
            level: 'info',
            metrics: false,
            audit: false
        }
    }
};" > /data/node-red/settings.js
    echo "✓ Fichier settings.js créé"
else
    echo "✓ settings.js existe déjà"
fi
echo ""

# Activer MQTT sur le Venus OS
echo "📡 Activation de MQTT..."
dbus -y com.victronenergy.settings /Settings/Services/Mqtt SetValue 1
echo "✓ MQTT activé"
echo ""

# Démarrer Node-RED
echo "🚀 Démarrage de Node-RED..."
/etc/init.d/node-red start
/etc/init.d/node-red enable
echo "✓ Node-RED démarré et activé au boot"
echo ""

# Afficher les informations de connexion
VENUS_IP=$(hostname -I | awk '{print $1}')
PORTAL_ID=$(dbus -y com.victronenergy.system /Serial GetValue)

echo ""
echo "================================"
echo "✅ Installation terminée!"
echo "================================"
echo ""
echo "📋 Informations importantes:"
echo ""
echo "  Venus OS IP: $VENUS_IP"
echo "  Portal ID: $PORTAL_ID"
echo "  Node-RED: http://$VENUS_IP:1880"
echo "  Dashboard: http://$VENUS_IP:1880/ui"
echo ""
echo "📝 Prochaines étapes:"
echo ""
echo "  1. Éditer /data/config/victron-config.json"
echo "     → Remplir le Portal ID: $PORTAL_ID"
echo ""
echo "  2. Éditer /data/config/wattpilot-config.json"
echo "     → Remplir l'IP et le mot de passe du Wattpilot"
echo ""
echo "  3. Importer le flow Node-RED:"
echo "     → Ouvrir http://$VENUS_IP:1880"
echo "     → Menu > Import > Coller flows.json"
echo ""
echo "  4. Tester les scripts:"
echo "     cd /data/scripts"
echo "     python3 victron-mqtt.py"
echo "     python3 wattpilot-api.py"
echo ""
echo "📚 Documentation:"
echo "  /data/docs/INSTALLATION.md"
echo "  /data/docs/CONFIGURATION.md"
echo "  /data/docs/API.md"
echo ""
echo "================================"
