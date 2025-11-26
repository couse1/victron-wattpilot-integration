# Guide des Nodes Victron

Ce document explique l'utilisation des nodes Victron officiels (`node-red-contrib-victron`) dans ce projet.

## 🎯 Pourquoi les nodes Victron?

### Comparaison: MQTT vs Nodes Victron

| Aspect | MQTT pur | Nodes Victron |
|--------|----------|---------------|
| **Configuration** | Manuelle (topics) | Automatique |
| **Portal ID** | Requis | Auto-détecté |
| **Découverte devices** | Manuelle | Automatique |
| **Parsing données** | Manuel (function nodes) | Automatique |
| **Maintenance** | Communautaire | Officiel Victron |
| **Stabilité** | Bonne | Excellente |
| **Debugging** | Topics MQTT | Interface visuelle |
| **Complexité** | ⭐⭐⭐ | ⭐ |

## 📦 Package: node-red-contrib-victron

**Développeur:** Victron Energy  
**Source:** https://github.com/victronenergy/node-red-contrib-victron  
**NPM:** https://www.npmjs.com/package/node-red-contrib-victron  

### Installation

```bash
# Via Node-RED UI (recommandé)
Menu > Manage palette > Install > node-red-contrib-victron

# Via npm (si Node-RED installé via npm)
cd ~/.node-red
npm install node-red-contrib-victron

# Via opkg sur Venus OS
opkg update
opkg install node-red-contrib-victron
```

## 🔌 Types de nodes disponibles

### 1. victron-input-battery

**Utilisation:** Lire les données de la batterie

**Paths disponibles:**
- `/Soc` → État de charge (%)
- `/Dc/0/Power` → Puissance (W)
- `/Dc/0/Voltage` → Tension (V)
- `/Dc/0/Current` → Courant (A)
- `/Dc/0/Temperature` → Température (°C)

**Exemple dans le flow:**
```javascript
Node: "Battery SOC"
Type: victron-input-battery
Service: com.victronenergy.battery
Path: /Soc
Output: msg.payload = 75.5 (%)
```

### 2. victron-input-solarcharger

**Utilisation:** Lire les données du chargeur solaire (Fronius)

**Paths disponibles:**
- `/Yield/Power` → Puissance actuelle (W)
- `/History/Daily/0/Yield` → Production journalière (kWh)
- `/Pv/V` → Tension PV (V)
- `/State` → État du chargeur

**Exemple:**
```javascript
Node: "PV Power"
Type: victron-input-solarcharger
Service: com.victronenergy.solarcharger
Path: /Yield/Power
Output: msg.payload = 2500 (W)
```

### 3. victron-input-system

**Utilisation:** Lire les données du système global

**Paths disponibles:**
- `/Ac/Grid/L1/Power` → Puissance réseau L1 (W)
- `/Ac/Consumption/L1/Power` → Consommation L1 (W)
- `/Dc/Battery/Power` → Puissance batterie totale (W)
- `/Dc/Battery/Soc` → SOC batterie (%)

**Exemple:**
```javascript
Node: "Grid Power"
Type: victron-input-system
Service: com.victronenergy.system
Path: /Ac/Grid/L1/Power
Output: msg.payload = 150 (W, positif = import)
```

### 4. victron-output-* (Non utilisé dans ce projet)

Permet d'écrire des valeurs (changement de setpoints, modes, etc.)

**Note:** Pas utilisé car nous contrôlons uniquement le Wattpilot, pas le système Victron.

### 5. victron-system (Configuration)

**Utilisation:** Configuration globale de la connexion

**Paramètres:**
- Broker MQTT (auto-détecté: venus.local)
- Port (défaut: 1883)
- Client ID

**Dans notre flow:**
```javascript
Node ID: "victron_system"
Type: victron-system
Name: "Venus OS"
```

Ce node est référencé par tous les autres nodes Victron.

## 🔍 Auto-découverte

### Comment ça fonctionne?

1. **Le node `victron-system` se connecte au MQTT**
   - Broker: venus.local (ou IP du GX)
   - Port: 1883

2. **Subscription au topic de découverte**
   - Topic: `N/+/system/0/Serial`
   - Détecte tous les devices disponibles

3. **Énumération des services**
   - Batterie: `com.victronenergy.battery/*`
   - Solaire: `com.victronenergy.solarcharger/*`
   - Système: `com.victronenergy.system/*`

4. **Affichage dans l'interface**
   - Liste déroulante des devices disponibles
   - Sélection manuelle si plusieurs devices du même type

### Délai de découverte

- **Initial:** 10-30 secondes après démarrage Node-RED
- **Après redémarrage:** 5-10 secondes
- **Si problème:** Redémarrer Node-RED et attendre 60s

## 🛠️ Configuration dans Node-RED

### Étape 1: Importer le flow

Le flow contient déjà les nodes pré-configurés:
```json
{
  "type": "victron-input-battery",
  "service": "com.victronenergy.battery",
  "path": "/Soc",
  "name": "Battery SOC"
}
```

### Étape 2: Vérifier la détection

1. Ouvrir Node-RED
2. Double-cliquer sur un node Victron
3. Vérifier que le dropdown "Service" affiche vos devices

**Si vide:**
- MQTT pas activé sur Venus OS
- Node-RED pas encore connecté
- Attendre 30s de plus

### Étape 3: Sélectionner le bon device (si besoin)

Si vous avez plusieurs batteries ou plusieurs chargeurs solaires:

1. Double-cliquer sur le node
2. Sélectionner le device dans le dropdown
3. Exemple: "Dyness Battery [278]" au lieu de "Battery [512]"

### Étape 4: Déployer

Cliquer sur "Deploy" → Les données commencent à arriver

## 📊 Monitoring et Debug

### Status des nodes

Chaque node Victron affiche son status:
- 🟢 **Connecté** → Données reçues
- 🟡 **Connecting** → Connexion en cours
- 🔴 **Disconnected** → Problème de connexion
- ⚪ **No data** → Device pas trouvé

### Debug des données

```javascript
// Ajouter un node debug après un node Victron
msg.payload // Valeur directe (ex: 75.5)
msg.topic   // Topic MQTT original
msg.device  // Info sur le device
```

### Logs Node-RED

```bash
# Voir les logs en temps réel
journalctl -u node-red -f

# Chercher des erreurs Victron
journalctl -u node-red | grep victron
```

## 🔧 Dépannage

### Problème: Nodes grisés / "unknown type"

**Cause:** Package `node-red-contrib-victron` pas installé

**Solution:**
```bash
# Via UI
Menu > Manage palette > Install > node-red-contrib-victron

# Via ligne de commande
/etc/init.d/node-red stop
cd /data/node-red
npm install node-red-contrib-victron
/etc/init.d/node-red start
```

### Problème: Aucun device détecté

**Cause:** MQTT pas activé ou problème réseau

**Solution:**
```bash
# 1. Vérifier MQTT sur Venus OS
# Settings > Services > MQTT on LAN > Enabled

# 2. Tester MQTT
mosquitto_sub -h venus.local -t "N/#" -v

# 3. Redémarrer Node-RED
/etc/init.d/node-red restart

# 4. Attendre 60s
```

### Problème: Données pas mises à jour

**Cause:** Node configuré avec "Only changes = true"

**Solution:**
1. Double-cliquer sur le node
2. Décocher "Only on change"
3. Redéployer

### Problème: Erreur "Cannot read property 'value'"

**Cause:** Les nodes Victron envoient directement la valeur dans `msg.payload`

**Solution:**
```javascript
// ANCIEN code MQTT
const value = msg.payload.value || msg.payload;

// NOUVEAU code (nodes Victron)
const value = msg.payload; // C'est tout!
```

## 🎨 Personnalisation

### Ajouter d'autres données

Pour ajouter d'autres mesures Victron:

1. **Glisser un node Victron** depuis la palette
2. **Choisir le type:**
   - `victron-input-battery` pour batterie
   - `victron-input-solarcharger` pour PV
   - `victron-input-system` pour système
3. **Sélectionner le path:**
   - Double-cliquer sur le node
   - Dropdown "Path" → Choisir la mesure
4. **Connecter** à votre logique

### Exemples de paths utiles

**Batterie:**
```
/Dc/0/Temperature → Température batterie
/TimeToGo → Temps d'autonomie restant
/ConsumedAmphours → Ah consommés
```

**Système:**
```
/Dc/Pv/Power → Puissance PV totale
/Ac/PvOnOutput/L1/Power → PV sur sortie AC
/Relay/0/State → État relais
```

**VEBus (MultiPlus):**
```
/Ac/Out/L1/P → Puissance sortie AC
/Mode → Mode de fonctionnement
/State → État
```

## 📚 Ressources

### Documentation officielle

- **GitHub:** https://github.com/victronenergy/node-red-contrib-victron
- **Wiki Victron:** https://github.com/victronenergy/venus/wiki/Node-RED
- **Community:** https://community.victronenergy.com/

### Exemples de flows

- **Flows library:** https://flows.nodered.org/?term=victron
- **Exemples Victron:** https://github.com/victronenergy/node-red-contrib-victron/tree/master/examples

### Paths MQTT complets

Pour référence, les paths MQTT sous-jacents:

```
Battery SOC:
  Node: victron-input-battery /Soc
  MQTT: N/{portalId}/battery/{instance}/Soc

PV Power:
  Node: victron-input-solarcharger /Yield/Power
  MQTT: N/{portalId}/solarcharger/{instance}/Yield/Power

Grid Power:
  Node: victron-input-system /Ac/Grid/L1/Power
  MQTT: N/{portalId}/system/0/Ac/Grid/L1/Power
```

Les nodes Victron gèrent automatiquement le portal ID et l'instance!

---

**Note:** Ce document est spécifique à l'utilisation dans le projet Victron-Wattpilot Manager. Pour une documentation complète, consultez le GitHub officiel de Victron.
