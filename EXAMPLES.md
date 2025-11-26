# Exemples de Configurations

Configurations prêtes à l'emploi pour différents scénarios d'utilisation.

## 🏠 Scénario 1: Maison familiale avec voiture quotidienne

### Contexte
- Consommation maison: 15-20 kWh/jour
- Production PV: 10-15 kWh/jour (variable)
- Voiture: Utilisée tous les jours, 30-50 km
- Objectif: Maximiser l'autoconsommation

### Configuration recommandée

**Mode:** `time_based` + `balanced`

**priority-rules.json:**
```json
{
  "priority_modes": {
    "time_based": {
      "rules": [
        {
          "condition": "time >= 22:00 OR time < 06:00",
          "action": "charge_car",
          "wattpilot_mode": "scheduled",
          "max_current_a": 10,
          "notes": "Heures creuses - charge lente voiture (2.3kW)"
        },
        {
          "condition": "time >= 06:00 AND time < 09:00",
          "action": "charge_battery",
          "notes": "Matin - préparer batterie pour journée"
        },
        {
          "condition": "time >= 10:00 AND time < 16:00 AND battery_soc >= 40",
          "action": "charge_car_eco",
          "wattpilot_mode": "eco",
          "notes": "Surplus solaire vers voiture"
        },
        {
          "condition": "time >= 16:00 AND time < 22:00",
          "action": "charge_battery",
          "notes": "Fin journée - remplir batterie pour la nuit"
        }
      ]
    }
  },
  "settings": {
    "update_interval_seconds": 15,
    "hysteresis": {
      "soc_percentage": 3,
      "power_watts": 300
    },
    "allow_grid_charging_car": false
  }
}
```

**Résultat attendu:**
- Nuit: Voiture charge doucement (heures creuses)
- Journée: Surplus solaire vers voiture
- Soirée: Batterie pleine pour la nuit
- Autonomie maison: Maximale

---

## ☀️ Scénario 2: Maximum autoconsommation solaire

### Contexte
- Production PV importante (>15 kWh/jour)
- Injection réseau non rémunérée ou limitée
- Voiture: Charge flexible
- Objectif: Zéro export réseau

### Configuration recommandée

**Mode:** `eco_only`

**priority-rules.json:**
```json
{
  "priority_modes": {
    "eco_only": {
      "rules": [
        {
          "condition": "surplus > 1500 AND battery_soc < 90",
          "action": "charge_battery",
          "wattpilot_mode": "stop",
          "notes": "Surplus vers batterie d'abord"
        },
        {
          "condition": "surplus > 1500 AND battery_soc >= 90 AND car_connected",
          "action": "charge_car_eco",
          "wattpilot_mode": "eco",
          "notes": "Batterie pleine, tout vers voiture"
        },
        {
          "condition": "surplus > 3000 AND battery_soc >= 70 AND car_connected",
          "action": "charge_car_eco",
          "wattpilot_mode": "eco",
          "notes": "Beaucoup de surplus, partager"
        }
      ]
    }
  },
  "settings": {
    "grid_setpoint_w": -50,
    "allow_grid_charging_car": false,
    "allow_battery_discharge_for_car": false
  }
}
```

**wattpilot-config.json:**
```json
{
  "wattpilot": {
    "modes": {
      "eco": {
        "min_surplus_w": 1380,
        "hysteresis_w": 150
      }
    }
  }
}
```

**Résultat attendu:**
- Export réseau: ~0W
- Surplus solaire: 100% utilisé
- Batterie: Toujours pleine en fin de journée

---

## 🚗 Scénario 3: Priorité voiture (long trajet prévu)

### Contexte
- Voiture vide (besoin de 40 kWh)
- Départ demain matin
- Production PV: Moyenne
- Objectif: Charger la voiture rapidement

### Configuration temporaire

**Mode:** `car_first`

**priority-rules.json:**
```json
{
  "priority_modes": {
    "car_first": {
      "rules": [
        {
          "condition": "battery_soc < 15",
          "action": "charge_battery",
          "wattpilot_mode": "stop",
          "notes": "Sécurité: minimum vital batterie maison"
        },
        {
          "condition": "battery_soc >= 15 AND car_connected",
          "action": "charge_car",
          "wattpilot_mode": "fast",
          "max_current_a": 32,
          "notes": "Charge maximale 7.4kW"
        }
      ]
    }
  },
  "settings": {
    "allow_grid_charging_car": true,
    "allow_battery_discharge_for_car": false
  }
}
```

**Utilisation:**
1. Sélectionner "Voiture prioritaire" dans le dashboard
2. Connecter la voiture
3. La charge démarre immédiatement à 32A
4. **Important:** Remettre en mode "Équilibré" après

**Résultat attendu:**
- Temps de charge: ~5-6h (40 kWh à 7.4 kW)
- Batterie maison: Maintenue au minimum (15-20%)
- Prélèvement réseau: Accepté

---

## 🌙 Scénario 4: Heures creuses optimisées

### Contexte
- Tarif heures creuses: 22h-6h (0.15€/kWh)
- Tarif heures pleines: 6h-22h (0.25€/kWh)
- Objectif: Économies maximales

### Configuration recommandée

**Mode:** `time_based`

**priority-rules.json:**
```json
{
  "priority_modes": {
    "time_based": {
      "rules": [
        {
          "condition": "time >= 22:00 OR time < 06:00",
          "action": "charge_all",
          "notes": "Heures creuses",
          "sub_rules": [
            {
              "condition": "battery_soc < 95",
              "action": "charge_battery"
            },
            {
              "condition": "battery_soc >= 95 AND car_connected",
              "action": "charge_car",
              "wattpilot_mode": "fast",
              "max_current_a": 32
            }
          ]
        },
        {
          "condition": "time >= 06:00 AND time < 22:00",
          "action": "solar_only",
          "notes": "Heures pleines - solaire uniquement",
          "sub_rules": [
            {
              "condition": "surplus > 1500",
              "action": "use_surplus"
            },
            {
              "condition": "battery_soc < 20",
              "action": "charge_battery_solar"
            }
          ]
        }
      ]
    }
  },
  "settings": {
    "allow_grid_charging_car": true,
    "time_based": {
      "off_peak_start": "22:00",
      "off_peak_end": "06:00"
    }
  }
}
```

**Économies estimées:**
- Heures creuses: ~8h × 7.4kW × 0.15€ = 8.88€/jour
- Vs heures pleines: ~8h × 7.4kW × 0.25€ = 14.8€/jour
- **Économie: ~6€/jour = 180€/mois**

---

## 🏡 Scénario 5: Petite installation solaire

### Contexte
- Production PV: 3kW (Fronius Primo)
- Batterie: 10 kWh
- Consommation: 10-12 kWh/jour
- Objectif: Optimiser la petite production

### Configuration recommandée

**Mode:** `balanced` avec seuils adaptés

**priority-rules.json:**
```json
{
  "priority_modes": {
    "balanced": {
      "rules": [
        {
          "condition": "battery_soc < 50",
          "action": "charge_battery",
          "wattpilot_mode": "stop",
          "notes": "Seuil haut car petite prod PV"
        },
        {
          "condition": "battery_soc >= 50 AND surplus > 2000",
          "action": "charge_car_eco",
          "wattpilot_mode": "eco",
          "notes": "Surplus significatif requis"
        },
        {
          "condition": "battery_soc >= 80 AND surplus > 1500",
          "action": "charge_car_eco",
          "wattpilot_mode": "eco",
          "notes": "Batterie bien chargée"
        }
      ]
    }
  },
  "settings": {
    "hysteresis": {
      "soc_percentage": 5,
      "power_watts": 400
    }
  }
}
```

**wattpilot-config.json:**
```json
{
  "wattpilot": {
    "modes": {
      "eco": {
        "min_surplus_w": 2000,
        "hysteresis_w": 300
      }
    }
  }
}
```

**Résultat attendu:**
- Batterie: Privilégiée pour autonomie nuit
- Voiture: Charge uniquement avec bon surplus
- Stabilité: Moins de changements (hystérésis élevée)

---

## 🏢 Scénario 6: Bureau/Commerce avec recharge employés

### Contexte
- 2-3 voitures à charger
- Horaires: 8h-18h
- Production PV: 10 kWh
- Objectif: Partager le surplus entre plusieurs voitures

### Configuration recommandée

**Mode:** `balanced` + rotation voitures

**priority-rules.json:**
```json
{
  "priority_modes": {
    "balanced": {
      "rules": [
        {
          "condition": "time >= 08:00 AND time < 18:00 AND battery_soc >= 30",
          "action": "charge_car_eco",
          "wattpilot_mode": "eco",
          "max_current_a": 16,
          "notes": "Limiter à 16A pour partage avec autres charges"
        },
        {
          "condition": "battery_soc < 30",
          "action": "charge_battery",
          "notes": "Maintenir batterie minimum"
        }
      ]
    }
  }
}
```

**Programmation manuelle:**
1. Voiture 1: 8h-11h (charge 3h × 3.68kW = 11 kWh)
2. Voiture 2: 11h-14h (charge 3h × 3.68kW = 11 kWh)
3. Voiture 3: 14h-17h (charge 3h × 3.68kW = 11 kWh)

**Note:** Pour gérer plusieurs bornes, dupliquer les scripts et flows Node-RED.

---

## 🌤️ Scénario 7: Météo variable

### Contexte
- Production PV très variable (nuages)
- Objectif: S'adapter rapidement

### Configuration recommandée

**Mode:** `balanced` avec réactivité élevée

**priority-rules.json:**
```json
{
  "priority_modes": {
    "balanced": {
      "rules": [
        {
          "condition": "pv_power > 2500 AND battery_soc >= 40",
          "action": "charge_car_eco",
          "wattpilot_mode": "eco",
          "notes": "Profiter des éclaircies"
        },
        {
          "condition": "pv_power < 1000",
          "action": "stop_car",
          "wattpilot_mode": "stop",
          "notes": "Nuages - arrêter voiture"
        }
      ]
    }
  },
  "settings": {
    "update_interval_seconds": 5,
    "hysteresis": {
      "soc_percentage": 1,
      "power_watts": 100
    }
  }
}
```

**Résultat attendu:**
- Réaction rapide aux variations
- Charge voiture: Démarre/arrête selon ensoleillement
- Plus de cycles: Acceptable pour batteries Li-ion

---

## 🔋 Scénario 8: Batterie de backup prioritaire

### Contexte
- Coupures réseau fréquentes
- Batterie doit rester chargée
- Objectif: Sécurité électrique maison

### Configuration recommandée

**Mode:** `battery_first` strict

**priority-rules.json:**
```json
{
  "priority_modes": {
    "battery_first": {
      "rules": [
        {
          "condition": "battery_soc < 90",
          "action": "charge_battery",
          "wattpilot_mode": "stop",
          "notes": "Batterie toujours proche de 100%"
        },
        {
          "condition": "battery_soc >= 90 AND surplus > 2500",
          "action": "charge_car_eco",
          "wattpilot_mode": "eco",
          "notes": "Surplus important uniquement"
        }
      ]
    }
  },
  "settings": {
    "allow_battery_discharge_for_car": false,
    "battery": {
      "min_soc": 30,
      "target_soc": 90
    }
  }
}
```

**Résultat attendu:**
- Batterie: Toujours >85%
- Voiture: Charge occasionnelle
- Autonomie maison: Maximale

---

## 📊 Tableau comparatif des scénarios

| Scénario | Mode | Priorité Batterie | Priorité Voiture | Économies | Complexité |
|----------|------|-------------------|------------------|-----------|------------|
| Maison familiale | time_based | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ |
| Max autoconso | eco_only | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ |
| Priorité voiture | car_first | ⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐ |
| Heures creuses | time_based | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| Petite install | balanced | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| Bureau/Commerce | balanced | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| Météo variable | balanced | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |
| Backup | battery_first | ⭐⭐⭐⭐⭐ | ⭐ | ⭐⭐ | ⭐⭐ |

---

## 🛠️ Comment appliquer une configuration

### Méthode 1: Via Node-RED Dashboard

1. Ouvrir le dashboard: `http://venus.local:1880/ui`
2. Sélectionner le mode dans le dropdown
3. Le système applique automatiquement

### Méthode 2: Modifier priority-rules.json

```bash
ssh root@venus.local
nano /data/config/priority-rules.json
# Copier-coller la configuration souhaitée
# Sauvegarder: Ctrl+X, Y, Enter

# Redémarrer le gestionnaire (si lancé)
pkill -f priority-manager
python3 /data/scripts/priority-manager.py &
```

### Méthode 3: Créer plusieurs profils

Créer des fichiers séparés:
```bash
/data/config/priority-rules-famille.json
/data/config/priority-rules-eco.json
/data/config/priority-rules-urgence.json
```

Charger selon besoin dans Node-RED.

---

**Adaptez ces exemples à vos besoins spécifiques! 🚀**
