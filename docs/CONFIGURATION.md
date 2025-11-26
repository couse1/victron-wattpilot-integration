# Guide de Configuration Avancée

Ce guide explique comment personnaliser les règles de priorité et optimiser le système selon vos besoins.

## Architecture du système

```
┌─────────────────┐
│  Fronius Primo  │ ─┐
│     3kW PV      │  │
└─────────────────┘  │
                     │
┌─────────────────┐  │    ┌──────────────────┐
│ Fronius Smart   │  ├───→│  MultiPlus II GX │
│     Meter       │  │    │   + Dyness 10kW  │
└─────────────────┘  │    └──────────────────┘
                     │             │
┌─────────────────┐  │             │ MQTT
│   Victron       │  │             ↓
│    ET112        │ ─┘    ┌──────────────────┐
└─────────────────┘       │    Node-RED      │
                          │  Priority Mgr    │
                          └──────────────────┘
                                   │ WebSocket
                                   ↓
                          ┌──────────────────┐
                          │   Wattpilot      │
                          │     22kW         │
                          └──────────────────┘
                                   │
                                   ↓
                          ┌──────────────────┐
                          │  Voiture (EV)    │
                          └──────────────────┘
```

## Modes de fonctionnement

### 1. Mode Batterie Prioritaire (`battery_first`)

**Objectif:** Charger la batterie en priorité pour maximiser l'autonomie de la maison.

**Règles par défaut:**
- SOC < 80% → Charge batterie, arrêt Wattpilot
- SOC ≥ 80% → Surplus vers Wattpilot (mode Eco)

**Personnalisation dans `priority-rules.json`:**

```json
{
  "priority_modes": {
    "battery_first": {
      "rules": [
        {
          "condition": "battery_soc < 70",
          "action": "charge_battery",
          "wattpilot_mode": "stop",
          "notes": "Modifier 70 selon vos besoins (50-90)"
        }
      ]
    }
  }
}
```

**Cas d'usage:**
- Maison avec forte consommation nocturne
- Batterie prioritaire pour l'autoconsommation
- Tarif heures pleines/creuses (charger la batterie en heures creuses)

### 2. Mode Voiture Prioritaire (`car_first`)

**Objectif:** Charger la voiture rapidement.

**Règles par défaut:**
- SOC < 20% → Maintenir batterie minimum
- SOC ≥ 20% → Charge voiture maximale (32A)

**Personnalisation:**

```json
{
  "car_first": {
    "rules": [
      {
        "condition": "battery_soc >= 20 AND car_connected",
        "action": "charge_car",
        "wattpilot_mode": "fast",
        "max_current_a": 24,
        "notes": "Limiter à 24A au lieu de 32A si nécessaire"
      }
    ]
  }
}
```

**Cas d'usage:**
- Besoin de recharger rapidement avant un départ
- Production solaire importante
- Batterie surdimensionnée

### 3. Mode Équilibré (`balanced`) - RECOMMANDÉ

**Objectif:** Optimisation intelligente selon l'état de charge.

**Règles par défaut:**
- SOC < 30% → Batterie prioritaire
- 30% ≤ SOC < 50% → Mode partagé (2kW max voiture)
- 50% ≤ SOC < 90% → Surplus vers voiture
- SOC ≥ 90% → Charge rapide voiture

**Personnalisation selon vos besoins:**

#### Exemple 1: Maison avec forte consommation

```json
{
  "balanced": {
    "rules": [
      {
        "condition": "battery_soc < 40",
        "action": "charge_battery",
        "notes": "Augmenter le seuil à 40% au lieu de 30%"
      },
      {
        "condition": "battery_soc >= 40 AND battery_soc < 60",
        "action": "charge_car_shared",
        "max_car_power_w": 1500,
        "notes": "Réduire la puissance voiture à 1.5kW"
      }
    ]
  }
}
```

#### Exemple 2: Maison avec faible consommation

```json
{
  "balanced": {
    "rules": [
      {
        "condition": "battery_soc < 20",
        "action": "charge_battery",
        "notes": "Seuil bas car peu de consommation"
      },
      {
        "condition": "battery_soc >= 20 AND surplus > 1500",
        "action": "charge_car_eco",
        "notes": "Diriger rapidement vers la voiture"
      }
    ]
  }
}
```

### 4. Mode Eco Uniquement (`eco_only`)

**Objectif:** Charge uniquement avec le surplus solaire, aucun prélèvement sur la batterie.

**Règles:**
- Surplus disponible + SOC < 95% → Charge batterie
- Surplus disponible + SOC ≥ 95% → Charge voiture

**Paramètres ajustables:**

```json
{
  "settings": {
    "allow_grid_charging_car": false,
    "allow_battery_discharge_for_car": false,
    "grid_setpoint_w": -100,
    "notes": "grid_setpoint négatif = export minimal vers le réseau"
  }
}
```

**Cas d'usage:**
- Maximiser l'autoconsommation
- Éviter les charges depuis le réseau
- Profiter au maximum du solaire gratuit

### 5. Mode Basé sur les Horaires (`time_based`)

**Objectif:** Gérer selon les heures creuses/pleines ou les habitudes.

**Exemple de configuration:**

```json
{
  "time_based": {
    "rules": [
      {
        "condition": "time >= 22:00 OR time < 06:00",
        "action": "charge_car",
        "wattpilot_mode": "scheduled",
        "max_current_a": 16,
        "notes": "Heures creuses (tarif réduit)"
      },
      {
        "condition": "time >= 06:00 AND time < 10:00",
        "action": "charge_battery",
        "notes": "Matin - préparer la batterie"
      },
      {
        "condition": "time >= 10:00 AND time < 16:00",
        "action": "eco_mode",
        "notes": "Journée - mode eco solaire"
      },
      {
        "condition": "time >= 16:00 AND time < 22:00",
        "action": "battery_first",
        "notes": "Soirée - remplir batterie"
      }
    ]
  }
}
```

## Paramètres avancés

### Hystérésis

L'hystérésis évite les changements trop fréquents qui peuvent user les équipements.

```json
{
  "settings": {
    "hysteresis": {
      "soc_percentage": 2,
      "power_watts": 200
    }
  }
}
```

**Explication:**
- `soc_percentage`: Le SOC doit varier de ±2% avant de changer d'action
- `power_watts`: La puissance doit varier de ±200W avant ajustement

**Ajuster selon vos besoins:**
- Hystérésis faible (1%, 100W) → Réaction rapide mais changements fréquents
- Hystérésis élevée (5%, 500W) → Réaction lente mais stabilité

### Fréquence de mise à jour

```json
{
  "settings": {
    "update_interval_seconds": 10
  }
}
```

**Recommandations:**
- 10s (défaut) → Bon compromis
- 5s → Pour réaction très rapide (utilise plus de ressources)
- 30s → Pour système stable avec peu de variations

### Point de consigne réseau (Grid Setpoint)

```json
{
  "settings": {
    "grid_setpoint_w": 0
  }
}
```

**Options:**
- `0` → Objectif zéro import/export
- `-100` → Exporter légèrement (éviter micro-imports)
- `100` → Accepter un petit import (moins d'ajustements)

## Configuration du Wattpilot

### Modes de charge

Le Wattpilot supporte plusieurs modes que Node-RED peut contrôler:

| Mode | Description | Quand utiliser |
|------|-------------|----------------|
| `stop` | Arrêt charge | Priorité batterie |
| `eco` | Surplus solaire | Production disponible |
| `fast` | Charge maximale | Batterie pleine ou urgence |
| `scheduled` | Programmé | Heures creuses |

### Limites de courant

```json
{
  "wattpilot": {
    "charging": {
      "max_current_a": 32,
      "min_current_a": 6
    }
  }
}
```

**Important:**
- Monophasé 230V: 6-32A (1380W - 7360W)
- Le Wattpilot ajuste automatiquement en mode Eco
- En mode Fast, utilise le max_current_a défini

### Surplus minimum pour démarrage

```json
{
  "wattpilot": {
    "modes": {
      "eco": {
        "min_surplus_w": 1500,
        "hysteresis_w": 200
      }
    }
  }
}
```

**Explication:**
- `min_surplus_w`: Surplus minimum pour démarrer la charge (≥ 1380W pour 6A)
- `hysteresis_w`: Marge pour éviter start/stop répétés

**Ajustements recommandés:**
- Production faible: Réduire à 1380W (6A minimum)
- Production forte: Augmenter à 2000W pour plus de stabilité

## Scénarios de configuration

### Scénario 1: Maison + Voiture quotidienne

**Besoin:**
- Batterie pour la nuit
- Charger la voiture tous les jours

**Configuration recommandée:**
- Mode: `balanced`
- SOC cible batterie: 80%
- Heures creuses: Mode `time_based` pour voiture

```json
{
  "priority_mode": "time_based",
  "rules": [
    {
      "condition": "time >= 22:00 OR time < 06:00",
      "action": "charge_car",
      "max_current_a": 16,
      "notes": "Heures creuses"
    },
    {
      "condition": "time >= 10:00 AND time < 16:00 AND battery_soc >= 50",
      "action": "charge_car_eco",
      "notes": "Journée solaire"
    }
  ]
}
```

### Scénario 2: Maximum autoconsommation

**Besoin:**
- Zéro export réseau
- Utiliser tout le solaire

**Configuration:**
- Mode: `eco_only`
- Grid setpoint: -50W
- Batterie target: 95%

```json
{
  "settings": {
    "grid_setpoint_w": -50,
    "allow_grid_charging_car": false
  }
}
```

### Scénario 3: Charge rapide voiture

**Besoin:**
- Voiture vide, besoin urgent
- Batterie maison peut descendre

**Configuration temporaire:**
- Mode: `car_first` via dashboard
- Limite batterie: 20%
- Autoriser décharge batterie

```json
{
  "settings": {
    "allow_battery_discharge_for_car": true
  }
}
```

**⚠️ Attention:** Remettre en mode `balanced` après la charge!

## Monitoring et optimisation

### Indicateurs à surveiller

Dans le dashboard Node-RED, vérifier:
- **Surplus moyen** → Doit être proche de 0 en mode optimal
- **Changements de mode** → Pas plus de 1-2 par minute (hystérésis)
- **SOC batterie** → Doit osciller dans la plage cible
- **Puissance voiture** → Doit s'ajuster progressivement

### Logs utiles

```bash
# Logs Node-RED
journalctl -u node-red -f

# Logs des scripts Python
tail -f /var/log/messages | grep python
```

### Optimisation fine

Après quelques jours d'utilisation:

1. **Analyser les patterns** dans VRM (courbes)
2. **Ajuster les seuils** de SOC selon la consommation réelle
3. **Affiner l'hystérésis** pour éviter les oscillations
4. **Adapter les horaires** selon vos habitudes

## Support

Pour toute question sur la configuration:
- Vérifier les logs dans Node-RED
- Tester un mode à la fois
- Documenter vos changements dans `priority-rules.json`
