# Intégration Victron MultiPlus II GX + Fronius + Wattpilot

Ce projet permet d'intégrer votre borne de recharge Fronius Wattpilot avec votre système Victron et de gérer intelligemment les priorités de charge entre la batterie résidentielle et votre véhicule électrique.

## Configuration matérielle

- **Victron MultiPlus II GX** avec batterie Dyness 10kWh
- **Fronius Primo 3kW** (onduleur solaire)
- **Fronius Wattpilot 22kW** (limité à 7.4kW en monophasé)
- **Fronius Smart Meter**
- **Victron ET112** (compteur)

## Fonctionnalités

✅ Intégration native Victron via nodes Node-RED officiels  
✅ Intégration du Wattpilot via WebSocket API  
✅ Gestion dynamique des priorités (batterie vs voiture)  
✅ Contrôle automatique basé sur l'état de charge de la batterie  
✅ Modes de fonctionnement configurables  
✅ Surveillance en temps réel via dashboard Node-RED  
✅ Auto-découverte des devices Victron  

## Structure du projet

```
.
├── README.md                           # Ce fichier
├── config/
│   ├── victron-config.json            # Configuration Victron
│   ├── wattpilot-config.json          # Configuration Wattpilot
│   └── priority-rules.json            # Règles de priorité
├── node-red/
│   ├── flows.json                     # Flow Node-RED principal
│   └── settings.js                    # Configuration Node-RED
├── scripts/
│   ├── wattpilot-api.py               # Interface API Wattpilot
│   ├── victron-mqtt.py                # Interface MQTT Victron
│   └── priority-manager.py            # Gestionnaire de priorités
├── docs/
│   ├── INSTALLATION.md                # Guide d'installation
│   ├── CONFIGURATION.md               # Guide de configuration
│   └── API.md                         # Documentation API
└── requirements.txt                   # Dépendances Python
```

## Installation rapide

1. **Installer Node-RED sur le Venus OS**
   ```bash
   # Via SSH sur le MultiPlus II GX
   opkg update
   opkg install node-red
   ```

2. **Installer les dépendances Python**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configurer les fichiers de configuration**
   - Éditer `config/victron-config.json`
   - Éditer `config/wattpilot-config.json`
   - Éditer `config/priority-rules.json`

4. **Importer le flow Node-RED**
   - Ouvrir Node-RED (http://venus.local:1880)
   - Importer `node-red/flows.json`
   - Déployer

## Modes de fonctionnement

### Mode 1: Batterie prioritaire
- Charge la batterie en priorité jusqu'à SOC cible (ex: 80%)
- Surplus ensuite dirigé vers le Wattpilot

### Mode 2: Voiture prioritaire
- Charge la voiture en priorité
- Maintient la batterie au SOC minimum (ex: 20%)

### Mode 3: Équilibré
- Partage intelligent selon l'heure et le SOC
- Privilégie la batterie en heures creuses
- Privilégie la voiture en heures pleines

### Mode 4: Eco
- Charge uniquement avec le surplus solaire
- Pas de décharge de la batterie pour la voiture

## Configuration détaillée

Consultez les fichiers dans `/docs` pour plus d'informations :
- [INSTALLATION.md](docs/INSTALLATION.md) - Installation complète pas à pas
- [CONFIGURATION.md](docs/CONFIGURATION.md) - Configuration avancée
- [API.md](docs/API.md) - Documentation de l'API
- [VICTRON_NODES.md](docs/VICTRON_NODES.md) - Guide des nodes Victron

**Autres documents:**
- [CHANGELOG.md](CHANGELOG.md) - Historique des versions
- [EXAMPLES.md](EXAMPLES.md) - 8 scénarios de configuration prêts

## Support

Pour toute question ou problème, consultez la documentation dans le dossier `/docs`.
