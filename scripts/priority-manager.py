#!/usr/bin/env python3
"""
Priority Manager
Gère les priorités de charge entre la batterie et la voiture
"""

import asyncio
import json
import logging
import time
from datetime import datetime
from typing import Dict, Any

from victron_mqtt import VictronMQTT
from wattpilot_api import WattpilotAPI

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PriorityManager:
    """Gestionnaire de priorités entre batterie et voiture"""
    
    def __init__(self, victron: VictronMQTT, wattpilot: WattpilotAPI, 
                 config_file: str = '../config/priority-rules.json'):
        """
        Initialise le gestionnaire
        
        Args:
            victron: Instance VictronMQTT
            wattpilot: Instance WattpilotAPI
            config_file: Fichier de configuration des règles
        """
        self.victron = victron
        self.wattpilot = wattpilot
        
        # Charger les règles de priorité
        with open(config_file, 'r') as f:
            self.rules_config = json.load(f)
            
        self.current_mode = "balanced"
        self.settings = self.rules_config.get('settings', {})
        self.update_interval = self.settings.get('update_interval_seconds', 10)
        
        # État interne
        self.last_action_time = 0
        self.hysteresis_soc = self.settings.get('hysteresis', {}).get('soc_percentage', 2)
        self.hysteresis_power = self.settings.get('hysteresis', {}).get('power_watts', 200)
        
        # Dernières valeurs pour l'hystérésis
        self.last_soc = 0
        self.last_wattpilot_current = 0
        
    def set_mode(self, mode: str):
        """
        Change le mode de priorité
        
        Args:
            mode: "battery_first", "car_first", "balanced", "eco_only", "time_based"
        """
        if mode in self.rules_config['priority_modes']:
            self.current_mode = mode
            logger.info(f"Mode changé: {mode}")
        else:
            logger.warning(f"Mode inconnu: {mode}")
            
    def evaluate_conditions(self, condition: str, context: Dict[str, Any]) -> bool:
        """
        Évalue une condition avec le contexte actuel
        
        Args:
            condition: Condition à évaluer (ex: "battery_soc < 80")
            context: Contexte contenant les variables
            
        Returns:
            True si la condition est remplie
        """
        try:
            # Remplacer les variables par leurs valeurs
            for key, value in context.items():
                condition = condition.replace(key, str(value))
                
            # Évaluer l'expression
            # Note: eval() n'est pas sûr en production, à remplacer par un parser
            result = eval(condition)
            return bool(result)
            
        except Exception as e:
            logger.error(f"Erreur lors de l'évaluation de '{condition}': {e}")
            return False
            
    def get_context(self, wattpilot_status: Dict) -> Dict[str, Any]:
        """
        Construit le contexte pour l'évaluation des règles
        
        Args:
            wattpilot_status: Statut du Wattpilot
            
        Returns:
            Dictionnaire de contexte
        """
        victron_data = self.victron.get_data()
        surplus = self.victron.calculate_surplus()
        
        current_hour = datetime.now().hour
        current_time = datetime.now().strftime("%H:%M")
        
        return {
            "battery_soc": victron_data.get("battery_soc", 0),
            "battery_power": victron_data.get("battery_power", 0),
            "pv_power": victron_data.get("pv_power", 0),
            "grid_power": victron_data.get("grid_power", 0),
            "ac_consumption": victron_data.get("ac_consumption", 0),
            "surplus": surplus,
            "pv_surplus": surplus,
            "car_connected": wattpilot_status.get("car_connected", False),
            "car_charging": wattpilot_status.get("charging", False),
            "car_power": wattpilot_status.get("power_w", 0),
            "time": current_time,
            "hour": current_hour,
            "True": True,
            "False": False
        }
        
    async def apply_action(self, action: str, rule: Dict, context: Dict):
        """
        Applique une action selon la règle
        
        Args:
            action: Type d'action
            rule: Règle contenant les paramètres
            context: Contexte actuel
        """
        try:
            wattpilot_mode = rule.get("wattpilot_mode", "stop")
            
            if action == "charge_battery":
                # Arrêter la charge voiture pour privilégier la batterie
                await self.wattpilot.stop_charging()
                logger.info("Action: Charge batterie prioritaire")
                
            elif action == "charge_car":
                # Charger la voiture
                if context["car_connected"]:
                    if wattpilot_mode == "eco":
                        # Mode eco: ajuster selon le surplus
                        await self.set_car_charging_from_surplus(context["surplus"])
                    elif wattpilot_mode == "fast":
                        # Mode rapide
                        max_current = rule.get("max_current_a", 32)
                        await self.wattpilot.start_charging(current_a=max_current)
                    logger.info(f"Action: Charge voiture ({wattpilot_mode})")
                    
            elif action == "shared":
                # Mode partagé
                max_car_power = rule.get("max_car_power_w", 2000)
                surplus = context["surplus"]
                
                if surplus > 1500:
                    # Limiter la charge voiture
                    car_current = self.wattpilot.calculate_current_from_power(
                        min(max_car_power, surplus - 500)
                    )
                    await self.wattpilot.set_current(car_current)
                    await self.wattpilot.set_mode("eco")
                    logger.info(f"Action: Mode partagé (voiture limitée à {car_current}A)")
                    
            elif action == "stop":
                await self.wattpilot.stop_charging()
                logger.info("Action: Arrêt charge voiture")
                
        except Exception as e:
            logger.error(f"Erreur lors de l'application de l'action '{action}': {e}")
            
    async def set_car_charging_from_surplus(self, surplus_w: float):
        """
        Ajuste la charge voiture selon le surplus disponible
        
        Args:
            surplus_w: Surplus disponible en watts
        """
        # Hystérésis pour éviter les changements trop fréquents
        if abs(surplus_w - self.last_wattpilot_current * 230) < self.hysteresis_power:
            return
            
        if surplus_w < 1500:
            # Pas assez de surplus, arrêter
            await self.wattpilot.stop_charging()
        else:
            # Calculer le courant optimal
            # Garder une marge pour la stabilité
            available_power = surplus_w - 300
            current = self.wattpilot.calculate_current_from_power(available_power)
            
            # Appliquer seulement si changement significatif
            if abs(current - self.last_wattpilot_current) >= 2:
                await self.wattpilot.set_current(current)
                await self.wattpilot.set_mode("eco")
                self.last_wattpilot_current = current
                logger.info(f"Charge voiture ajustée: {current}A (surplus: {surplus_w:.0f}W)")
                
    async def process_rules(self):
        """Traite les règles du mode actuel"""
        # Récupérer les statuts
        wattpilot_status = await self.wattpilot.get_status()
        context = self.get_context(wattpilot_status)
        
        # Appliquer l'hystérésis sur le SOC
        if abs(context["battery_soc"] - self.last_soc) < self.hysteresis_soc:
            # Pas de changement significatif
            return
            
        # Récupérer les règles du mode actuel
        mode_rules = self.rules_config['priority_modes'].get(self.current_mode, {})
        rules = mode_rules.get('rules', [])
        
        # Parcourir les règles dans l'ordre
        for rule in rules:
            condition = rule.get('condition', 'False')
            
            if condition == "default" or self.evaluate_conditions(condition, context):
                # Condition remplie, appliquer l'action
                action = rule.get('action', 'stop')
                await self.apply_action(action, rule, context)
                
                # Sauvegarder le SOC actuel
                self.last_soc = context["battery_soc"]
                
                # Sortir après la première règle qui s'applique
                break
                
    async def run(self):
        """Boucle principale du gestionnaire"""
        logger.info(f"Démarrage du gestionnaire de priorités (mode: {self.current_mode})")
        
        try:
            # Connecter au Wattpilot
            await self.wattpilot.connect()
            
            # Boucle de traitement
            while True:
                try:
                    await self.process_rules()
                except Exception as e:
                    logger.error(f"Erreur dans la boucle de traitement: {e}")
                    
                # Attendre avant la prochaine itération
                await asyncio.sleep(self.update_interval)
                
        except KeyboardInterrupt:
            logger.info("Arrêt du gestionnaire")
        finally:
            await self.wattpilot.disconnect()
            
    def get_status(self) -> Dict[str, Any]:
        """
        Retourne l'état actuel du gestionnaire
        
        Returns:
            Dictionnaire contenant l'état
        """
        return {
            "mode": self.current_mode,
            "victron": self.victron.get_data(),
            "last_soc": self.last_soc,
            "last_wattpilot_current": self.last_wattpilot_current
        }


async def main():
    """Fonction principale"""
    # Charger les configurations
    with open('../config/victron-config.json', 'r') as f:
        victron_config = json.load(f)
        
    with open('../config/wattpilot-config.json', 'r') as f:
        wattpilot_config = json.load(f)
        
    # Initialiser les interfaces
    victron = VictronMQTT(
        broker=victron_config['mqtt']['broker'],
        port=victron_config['mqtt']['port'],
        portal_id=victron_config['vrm']['portal_id']
    )
    
    wattpilot = WattpilotAPI(
        ip_address=wattpilot_config['wattpilot']['ip_address'],
        password=wattpilot_config['wattpilot']['password']
    )
    
    # Démarrer Victron MQTT
    victron.connect()
    
    # Attendre la connexion
    await asyncio.sleep(2)
    
    # Créer et démarrer le gestionnaire
    manager = PriorityManager(victron, wattpilot)
    
    # Choisir le mode (peut être modifié dynamiquement)
    # manager.set_mode("battery_first")
    # manager.set_mode("car_first")
    manager.set_mode("balanced")
    # manager.set_mode("eco_only")
    
    # Lancer la boucle
    await manager.run()


if __name__ == "__main__":
    asyncio.run(main())
