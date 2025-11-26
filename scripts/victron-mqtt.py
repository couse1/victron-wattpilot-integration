#!/usr/bin/env python3
"""
Victron MQTT Interface
Permet de lire les données du système Victron via MQTT
"""

import paho.mqtt.client as mqtt
import json
import logging
from typing import Dict, Callable, Any
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VictronMQTT:
    """Interface MQTT pour le système Victron Energy"""
    
    def __init__(self, broker: str = "venus.local", port: int = 1883, 
                 portal_id: str = None):
        """
        Initialise la connexion MQTT
        
        Args:
            broker: Adresse du broker MQTT (généralement le Venus OS)
            port: Port MQTT (défaut 1883)
            portal_id: ID du portail VRM
        """
        self.broker = broker
        self.port = port
        self.portal_id = portal_id
        self.client = mqtt.Client()
        self.connected = False
        
        # Données en cache
        self.data = {
            "battery_soc": 0,
            "battery_power": 0,
            "battery_voltage": 0,
            "battery_current": 0,
            "grid_power": 0,
            "pv_power": 0,
            "ac_consumption": 0,
            "system_state": 0
        }
        
        # Callbacks personnalisés
        self.callbacks = {}
        
        # Configuration des callbacks MQTT
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = self._on_disconnect
        
    def connect(self):
        """Établit la connexion au broker MQTT"""
        try:
            self.client.connect(self.broker, self.port, 60)
            self.client.loop_start()
            logger.info(f"Connexion MQTT établie vers {self.broker}:{self.port}")
            
        except Exception as e:
            logger.error(f"Erreur de connexion MQTT: {e}")
            
    def disconnect(self):
        """Ferme la connexion MQTT"""
        self.client.loop_stop()
        self.client.disconnect()
        self.connected = False
        logger.info("Déconnecté du broker MQTT")
        
    def _on_connect(self, client, userdata, flags, rc):
        """Callback appelé lors de la connexion"""
        if rc == 0:
            self.connected = True
            logger.info("Connecté au broker MQTT Victron")
            
            # S'abonner aux topics importants
            self._subscribe_to_topics()
        else:
            logger.error(f"Échec de connexion MQTT, code: {rc}")
            
    def _on_disconnect(self, client, userdata, rc):
        """Callback appelé lors de la déconnexion"""
        self.connected = False
        logger.warning(f"Déconnecté du broker MQTT, code: {rc}")
        
    def _on_message(self, client, userdata, msg):
        """Callback appelé lors de la réception d'un message"""
        try:
            topic = msg.topic
            payload = msg.payload.decode('utf-8')
            
            # Parser la valeur (souvent en JSON)
            try:
                value = json.loads(payload)
                if isinstance(value, dict) and 'value' in value:
                    value = value['value']
            except:
                try:
                    value = float(payload)
                except:
                    value = payload
                    
            # Mise à jour du cache de données
            self._update_data(topic, value)
            
            # Appeler les callbacks personnalisés
            for pattern, callback in self.callbacks.items():
                if pattern in topic:
                    callback(topic, value)
                    
        except Exception as e:
            logger.error(f"Erreur lors du traitement du message: {e}")
            
    def _subscribe_to_topics(self):
        """S'abonne aux topics MQTT nécessaires"""
        if not self.portal_id:
            logger.warning("Portal ID non défini, impossible de s'abonner aux topics")
            return
            
        topics = [
            f"N/{self.portal_id}/battery/+/Soc",
            f"N/{self.portal_id}/battery/+/Dc/+/Power",
            f"N/{self.portal_id}/battery/+/Dc/+/Voltage",
            f"N/{self.portal_id}/battery/+/Dc/+/Current",
            f"N/{self.portal_id}/system/0/Ac/Grid/L1/Power",
            f"N/{self.portal_id}/system/0/Ac/Consumption/L1/Power",
            f"N/{self.portal_id}/solarcharger/+/Pv/+/P",
            f"N/{self.portal_id}/vebus/+/Ac/ActiveIn/L1/P",
            f"N/{self.portal_id}/system/0/Dc/Battery/Power",
        ]
        
        for topic in topics:
            self.client.subscribe(topic)
            logger.debug(f"Abonné au topic: {topic}")
            
    def _update_data(self, topic: str, value: Any):
        """Met à jour le cache de données"""
        if "/Soc" in topic:
            self.data["battery_soc"] = float(value)
        elif "/Battery/Power" in topic or "/Dc/0/Power" in topic:
            self.data["battery_power"] = float(value)
        elif "/Voltage" in topic:
            self.data["battery_voltage"] = float(value)
        elif "/Current" in topic:
            self.data["battery_current"] = float(value)
        elif "/Grid/L1/Power" in topic:
            self.data["grid_power"] = float(value)
        elif "/Consumption/L1/Power" in topic:
            self.data["ac_consumption"] = float(value)
        elif "/Pv/" in topic and "/P" in topic:
            self.data["pv_power"] = float(value)
            
    def get_data(self) -> Dict[str, float]:
        """
        Retourne les données actuelles du système
        
        Returns:
            Dictionnaire contenant toutes les données
        """
        return self.data.copy()
        
    def get_battery_soc(self) -> float:
        """Retourne l'état de charge de la batterie (%)"""
        return self.data.get("battery_soc", 0)
        
    def get_battery_power(self) -> float:
        """Retourne la puissance de la batterie (W, positif=charge, négatif=décharge)"""
        return self.data.get("battery_power", 0)
        
    def get_pv_power(self) -> float:
        """Retourne la puissance photovoltaïque (W)"""
        return self.data.get("pv_power", 0)
        
    def get_grid_power(self) -> float:
        """Retourne la puissance du réseau (W, positif=import, négatif=export)"""
        return self.data.get("grid_power", 0)
        
    def get_consumption(self) -> float:
        """Retourne la consommation AC (W)"""
        return self.data.get("ac_consumption", 0)
        
    def calculate_surplus(self) -> float:
        """
        Calcule le surplus d'énergie disponible
        
        Returns:
            Surplus en watts (peut être négatif si déficit)
        """
        pv = self.get_pv_power()
        consumption = self.get_consumption()
        battery = self.get_battery_power()
        
        # Surplus = Production PV - Consommation - Charge batterie
        surplus = pv - consumption - battery
        
        return surplus
        
    def register_callback(self, topic_pattern: str, callback: Callable):
        """
        Enregistre un callback pour un pattern de topic
        
        Args:
            topic_pattern: Pattern de topic (ex: "battery")
            callback: Fonction à appeler (topic, value)
        """
        self.callbacks[topic_pattern] = callback
        logger.info(f"Callback enregistré pour le pattern: {topic_pattern}")
        
    def set_ess_mode(self, mode: int):
        """
        Change le mode ESS (si supporté)
        
        Args:
            mode: Mode ESS (varie selon la configuration)
        """
        # Note: Ceci nécessite des droits en écriture sur MQTT
        topic = f"W/{self.portal_id}/settings/0/Settings/CGwacs/BatteryLife/State"
        self.client.publish(topic, json.dumps({"value": mode}))
        logger.info(f"Mode ESS changé: {mode}")
        

def main():
    """Fonction de test"""
    # Charger la configuration
    with open('../config/victron-config.json', 'r') as f:
        config = json.load(f)
        
    victron = VictronMQTT(
        broker=config['mqtt']['broker'],
        port=config['mqtt']['port'],
        portal_id=config['vrm']['portal_id']
    )
    
    # Callback de test
    def on_battery_update(topic, value):
        print(f"Batterie mise à jour: {topic} = {value}")
        
    victron.register_callback("battery", on_battery_update)
    
    try:
        victron.connect()
        
        # Attendre quelques secondes pour recevoir des données
        time.sleep(5)
        
        # Afficher les données
        data = victron.get_data()
        print("\nDonnées Victron:")
        print(json.dumps(data, indent=2))
        
        print(f"\nSurplus calculé: {victron.calculate_surplus():.0f} W")
        
        # Garder la connexion active
        input("\nAppuyez sur Entrée pour arrêter...")
        
    finally:
        victron.disconnect()


if __name__ == "__main__":
    main()
