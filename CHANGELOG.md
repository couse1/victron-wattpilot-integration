# Changelog - Intégration Victron-Wattpilot

## Version 2.0 - Nodes Victron natifs (26 Nov 2025)

### ✨ Changements majeurs

**Remplacement des nodes MQTT par les nodes Victron officiels**

#### Avant (v1.0):
```
[mqtt in] → [function parse] → [flow variables]
Topic manuel: N/PORTAL_ID/battery/512/Soc
```

#### Maintenant (v2.0):
```
[victron-input-battery] → [flow variables]
Auto-découverte, pas de configuration manuelle
```

### 🎯 Avantages de cette version

✅ **Configuration simplifiée**
- Plus besoin de chercher le Portal ID
- Plus besoin de configurer manuellement les topics MQTT
- Auto-découverte automatique des devices Victron

✅ **Interface plus claire**
- Nodes spécialisés par type (battery, solarcharger, system)
- Noms de paths explicites (ex: "/Soc" au lieu de topic complet)
- Meilleure organisation visuelle dans Node-RED

✅ **Fiabilité**
- Package officiel Victron Energy
- Maintenu et testé par Victron
- Compatibilité garantie avec Venus OS

✅ **Debugging facilité**
- Status visible sur chaque node
- Erreurs de connexion clairement affichées
- Logs plus explicites

### 📦 Nouveaux prérequis

**Package Node-RED obligatoire:**
- `node-red-contrib-victron` (version >= 1.4.0)

**Installation:**
```
Node-RED > Menu (☰) > Manage palette > Install
Rechercher: node-red-contrib-victron
```

### 🔄 Nodes remplacés

| Ancien (MQTT) | Nouveau (Victron) | Type |
|---------------|-------------------|------|
| mqtt in (battery SOC) | victron-input-battery | /Soc |
| mqtt in (battery power) | victron-input-battery | /Dc/0/Power |
| mqtt in (PV power) | victron-input-solarcharger | /Yield/Power |
| mqtt in (grid power) | victron-input-system | /Ac/Grid/L1/Power |
| mqtt in (consumption) | victron-input-system | /Ac/Consumption/L1/Power |

### 📝 Modifications des fichiers

**Fichiers modifiés:**
- `node-red/flows.json` - Flow complet remplacé
- `docs/INSTALLATION.md` - Instructions simplifiées
- `QUICKSTART.md` - Étapes d'installation mises à jour
- `README.md` - Fonctionnalités actualisées

**Fichiers inchangés:**
- `scripts/*.py` - Scripts Python identiques
- `config/*.json` - Configurations identiques
- `docs/CONFIGURATION.md` - Règles de priorité identiques
- `docs/API.md` - Documentation API identique

### 🚀 Migration depuis v1.0

Si vous aviez installé la version précédente (nodes MQTT):

1. **Installer le package Victron:**
   ```
   Node-RED > Manage palette > Install > node-red-contrib-victron
   ```

2. **Remplacer le flow:**
   - Supprimer l'ancien flow
   - Importer le nouveau `flows.json`
   - Deploy

3. **Vérifier:**
   - Les nodes Victron doivent automatiquement détecter vos devices
   - Si besoin, double-cliquer sur chaque node et sélectionner le bon device

**Temps estimé:** 5 minutes

### ⚠️ Notes importantes

**Compatibilité:**
- Venus OS >= v2.80 recommandé
- Node-RED >= v3.0
- `node-red-contrib-victron` >= v1.4.0

**MQTT reste requis:**
- MQTT doit toujours être activé sur le Venus OS
- Les nodes Victron utilisent MQTT en arrière-plan
- Mais vous n'avez plus à configurer les topics manuellement

**Pas d'impact sur:**
- Les scripts Python (continuent d'utiliser MQTT directement)
- La configuration Wattpilot
- Les règles de priorité
- Le gestionnaire de priorités

### 📚 Documentation mise à jour

Toute la documentation a été actualisée pour refléter ces changements:

- ✅ README.md
- ✅ QUICKSTART.md (installation en 15 min)
- ✅ docs/INSTALLATION.md (guide complet)
- ✅ docs/CONFIGURATION.md (inchangé)
- ✅ docs/API.md (inchangé)
- ✅ EXAMPLES.md (8 scénarios, inchangés)

### 🐛 Dépannage

**Les nodes Victron n'apparaissent pas:**
- Vérifier que le package est bien installé
- Redémarrer Node-RED: `/etc/init.d/node-red restart`

**Les devices ne sont pas détectés:**
- Vérifier que MQTT est activé: Settings > Services > MQTT on LAN
- Attendre 30-60 secondes pour l'auto-découverte
- Vérifier avec: `mosquitto_sub -h venus.local -t "N/#" -v`

**Erreur "victron-system not found":**
- Le package `node-red-contrib-victron` n'est pas installé
- L'installer via Manage palette

---

## Version 1.0 - Release initiale (26 Nov 2025)

### ✨ Fonctionnalités

- Intégration Victron via MQTT
- Intégration Wattpilot via WebSocket
- Gestion des priorités avec 5 modes
- Dashboard Node-RED
- Scripts Python complets
- Documentation complète

---

**Mainteneur:** Solution créée pour système Victron MultiPlus II GX + Fronius Wattpilot  
**Dernière mise à jour:** 26 Novembre 2025
