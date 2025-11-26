# Documentation API

Ce document décrit les API utilisées pour communiquer avec le système Victron et le Wattpilot.

## Victron MQTT API

Le MultiPlus II GX expose ses données via MQTT sur le port 1883.

### Broker MQTT

- **Adresse:** `venus.local` ou l'IP du MultiPlus II GX
- **Port:** 1883
- **Authentification:** Aucune (par défaut)
- **Protocol:** MQTT v3.1.1

### Format des topics

```
N/<portal_id>/<service>/<device_instance>/<path>
```

**Exemples:**
- `N/c0619ab12345/battery/512/Soc` → État de charge batterie (%)
- `N/c0619ab12345/system/0/Dc/Battery/Power` → Puissance batterie (W)
- `N/c0619ab12345/solarcharger/258/Pv/0/P` → Puissance PV (W)

### Topics importants

#### Batterie

| Topic | Description | Unité | Type |
|-------|-------------|-------|------|
| `N/{id}/battery/{instance}/Soc` | État de charge | % | float |
| `N/{id}/battery/{instance}/Dc/0/Power` | Puissance | W | float |
| `N/{id}/battery/{instance}/Dc/0/Voltage` | Tension | V | float |
| `N/{id}/battery/{instance}/Dc/0/Current` | Courant | A | float |
| `N/{id}/battery/{instance}/Dc/0/Temperature` | Température | °C | float |

**Valeurs typiques (Dyness 10kWh):**
- SOC: 0-100%
- Power: -3000 à +3000W (négatif = décharge, positif = charge)
- Voltage: 48-58V (nominal 51.2V)

#### Système

| Topic | Description | Unité |
|-------|-------------|-------|
| `N/{id}/system/0/Dc/Battery/Power` | Puissance batterie totale | W |
| `N/{id}/system/0/Ac/Grid/L1/Power` | Puissance réseau L1 | W |
| `N/{id}/system/0/Ac/Consumption/L1/Power` | Consommation AC L1 | W |
| `N/{id}/system/0/Ac/PvOnGrid/L1/Power` | PV sur réseau L1 | W |

#### Solaire (Fronius Primo)

| Topic | Description | Unité |
|-------|-------------|-------|
| `N/{id}/solarcharger/{instance}/Pv/0/P` | Puissance PV | W |
| `N/{id}/solarcharger/{instance}/Yield/Power` | Production actuelle | W |
| `N/{id}/solarcharger/{instance}/History/Daily/0/Yield` | Production journalière | kWh |

### Format des messages

Les messages MQTT sont au format JSON:

```json
{
  "value": 75.5
}
```

Ou directement la valeur:
```
75.5
```

### Exemples Python

```python
import paho.mqtt.client as mqtt
import json

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload)
        value = data.get('value', data)
    except:
        value = float(msg.payload)
    
    print(f"{msg.topic}: {value}")

client = mqtt.Client()
client.on_message = on_message
client.connect("venus.local", 1883, 60)
client.subscribe("N/+/battery/+/Soc")
client.loop_forever()
```

### Écriture de valeurs

Pour modifier des paramètres (nécessite des droits):

```
W/<portal_id>/<service>/<device_instance>/<path>
```

**Exemple:**
```python
import json

payload = {"value": 50}
client.publish("W/c0619ab12345/settings/0/Settings/CGwacs/BatteryLife/MinimumSocLimit", 
               json.dumps(payload))
```

⚠️ **Attention:** L'écriture peut affecter le système. Utiliser avec précaution.

## Fronius Wattpilot API

Le Wattpilot utilise une API WebSocket pour le contrôle en temps réel.

### Connexion WebSocket

```
ws://<wattpilot_ip>/ws
```

**Exemple:** `ws://192.168.1.100/ws`

### Authentification

Le Wattpilot nécessite une authentification par mot de passe:

```json
{
  "type": "auth",
  "token": "your_password"
}
```

### Messages de requête

#### Récupérer l'état

```json
{
  "type": "request",
  "requestType": "getStatus"
}
```

**Réponse:**
```json
{
  "type": "response",
  "status": "success",
  "car": 3,
  "amp": 16,
  "nrg": [230, 16, 3680, ...],
  "wh": 12500,
  "eto": 5000,
  "frc": 0,
  ...
}
```

#### Définir le courant

```json
{
  "type": "setValue",
  "key": "amp",
  "value": 16
}
```

#### Définir le mode de charge

```json
{
  "type": "setValue",
  "key": "frc",
  "value": 0
}
```

**Valeurs de `frc` (Force):**
- `0` → Auto/Eco (suit le surplus)
- `1` → Force ON (charge maximale)
- `2` → Force OFF (arrêt charge)

### Données importantes

| Clé | Description | Valeurs possibles |
|-----|-------------|-------------------|
| `car` | État voiture | 1=déconnecté, 2=connecté, 3=en charge, 4=terminé |
| `amp` | Courant configuré | 6-32 (A) |
| `frc` | Mode force | 0=auto, 1=on, 2=off |
| `nrg` | Array valeurs | [V, A, W, ...] |
| `wh` | Énergie totale | Wh |
| `eto` | Énergie session | Wh |
| `err` | Code erreur | 0=OK |
| `tma` | Température | [°C, °C, °C] |

### Exemples Python (avec websockets)

```python
import asyncio
import websockets
import json

async def control_wattpilot():
    uri = "ws://192.168.1.100/ws"
    
    async with websockets.connect(uri) as websocket:
        # Authentification
        auth = {"type": "auth", "token": "password"}
        await websocket.send(json.dumps(auth))
        response = await websocket.recv()
        print(f"Auth: {response}")
        
        # Récupérer le statut
        request = {"type": "request", "requestType": "getStatus"}
        await websocket.send(json.dumps(request))
        status = await websocket.recv()
        data = json.loads(status)
        print(f"Car state: {data.get('car')}")
        
        # Définir le courant à 10A
        set_current = {"type": "setValue", "key": "amp", "value": 10}
        await websocket.send(json.dumps(set_current))
        
        # Activer le mode Eco
        set_mode = {"type": "setValue", "key": "frc", "value": 0}
        await websocket.send(json.dumps(set_mode))

asyncio.run(control_wattpilot())
```

### API HTTP (alternative)

Le Wattpilot expose aussi une API HTTP REST limitée:

```
GET http://<wattpilot_ip>/api/status
POST http://<wattpilot_ip>/api/set?amp=16
```

⚠️ L'API WebSocket est recommandée pour un contrôle en temps réel.

## API VRM (Victron Remote Management)

Pour des données historiques et le monitoring distant.

### Authentification

```python
import requests

VRM_API = "https://vrmapi.victronenergy.com/v2"
TOKEN = "your_vrm_api_token"

headers = {
    "X-Authorization": f"Token {TOKEN}"
}

# Récupérer les installations
r = requests.get(f"{VRM_API}/users/{user_id}/installations", headers=headers)
installations = r.json()
```

### Endpoints utiles

| Endpoint | Description |
|----------|-------------|
| `/users/{id}/installations` | Liste des installations |
| `/installations/{id}/stats` | Statistiques |
| `/installations/{id}/widgets/Graph` | Données graphiques |
| `/installations/{id}/diagnostics` | Diagnostic système |

**Exemple - Récupérer les stats:**

```python
installation_id = 12345
r = requests.get(
    f"{VRM_API}/installations/{installation_id}/stats",
    headers=headers,
    params={
        "type": "custom",
        "start": 1640995200,  # timestamp
        "end": 1641081600,
        "interval": "hours"
    }
)
stats = r.json()
```

## Calculs utiles

### Surplus disponible

```python
surplus = pv_power - ac_consumption - battery_power
```

**Explication:**
- Si `battery_power > 0` → batterie en charge
- Si `battery_power < 0` → batterie en décharge
- Le surplus est ce qui reste pour la voiture

### Courant nécessaire (monophasé)

```python
current_a = power_w / 230  # voltage nominal
current_a = max(6, min(32, int(current_a)))  # limiter 6-32A
```

### Puissance maximale Wattpilot

```python
# Monophasé
max_power = 32 * 230 = 7360W

# Avec limitation à 16A
power_16a = 16 * 230 = 3680W
```

### Énergie chargée

```python
# Pour charger une batterie de 50kWh de 20% à 80%
energy_needed = 50 * 0.6 = 30 kWh

# À 3.68kW (16A monophasé)
time_hours = 30 / 3.68 ≈ 8.15 heures
```

## Limites et contraintes

### Victron MQTT
- Fréquence de mise à jour: ~1 seconde
- Pas de garantie de livraison (QoS 0 par défaut)
- Les valeurs peuvent être nulles si le device est indisponible

### Wattpilot WebSocket
- Connexion peut se fermer après inactivité
- Besoin de reconnexion périodique
- Délai de réaction: 1-2 secondes
- Changements de courant limités: max 1 changement toutes les 5 secondes

### Recommandations
- Implémenter une reconnexion automatique
- Utiliser l'hystérésis pour éviter les changements fréquents
- Logger les erreurs pour debugging
- Tester en conditions réelles (nuages, charges variables)

## Exemples de scripts

Consultez les fichiers dans `/scripts/`:
- `victron-mqtt.py` → Interface MQTT complète
- `wattpilot-api.py` → Interface WebSocket Wattpilot
- `priority-manager.py` → Gestionnaire de priorités

## Ressources

- **Victron MQTT:** https://github.com/victronenergy/dbus-mqtt
- **Fronius Wattpilot:** Documentation dans l'app mobile
- **VRM API:** https://vrm-api-docs.victronenergy.com/
- **Node-RED Victron:** https://flows.nodered.org/node/node-red-contrib-victron
