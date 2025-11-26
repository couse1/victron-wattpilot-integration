#!/usr/bin/env python3
"""
Wattpilot API Interface
Permet de contrôler le Fronius Wattpilot via WebSocket et HTTP
"""

import asyncio
import websockets
import json
import requests
import logging
from typing import Dict, Optional, Any
import hashlib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WattpilotAPI:
    """Interface pour communiquer avec le Fronius Wattpilot"""
    
    def __init__(self, ip_address: str, password: str):
        """
        Initialise la connexion au Wattpilot
        
        Args:
            ip_address: Adresse IP du Wattpilot
            password: Mot de passe du Wattpilot
        """
        self.ip_address = ip_address
        self.password = password
        self.ws_url = f"ws://{ip_address}/ws"
        self.http_url = f"http://{ip_address}/api"
        self.websocket = None
        self.connected = False
        
    async def connect(self):
        """Établit la connexion WebSocket avec le Wattpilot"""
        try:
            self.websocket = await websockets.connect(self.ws_url)
            self.connected = True
            logger.info(f"Connecté au Wattpilot à {self.ip_address}")
            
            # Authentification
            await self._authenticate()
            
        except Exception as e:
            logger.error(f"Erreur de connexion au Wattpilot: {e}")
            self.connected = False
            
    async def _authenticate(self):
        """Authentifie la connexion WebSocket"""
        try:
            # Le Wattpilot utilise un hash du mot de passe
            # Format: {"type": "auth", "token": "PASSWORD_HASH"}
            auth_message = {
                "type": "auth",
                "token": self.password
            }
            await self.websocket.send(json.dumps(auth_message))
            response = await self.websocket.recv()
            logger.info(f"Authentification: {response}")
            
        except Exception as e:
            logger.error(f"Erreur d'authentification: {e}")
            
    async def disconnect(self):
        """Ferme la connexion WebSocket"""
        if self.websocket:
            await self.websocket.close()
            self.connected = False
            logger.info("Déconnecté du Wattpilot")
            
    async def get_status(self) -> Dict[str, Any]:
        """
        Récupère l'état actuel du Wattpilot
        
        Returns:
            Dictionnaire contenant l'état du Wattpilot
        """
        if not self.connected:
            await self.connect()
            
        try:
            # Demande l'état complet
            request = {"type": "request", "requestType": "getStatus"}
            await self.websocket.send(json.dumps(request))
            
            response = await self.websocket.recv()
            data = json.loads(response)
            
            return self._parse_status(data)
            
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du status: {e}")
            return {}
            
    def _parse_status(self, raw_data: Dict) -> Dict[str, Any]:
        """
        Parse les données brutes du Wattpilot
        
        Les clés importantes du Wattpilot:
        - car: État de la voiture (1=déconnecté, 2=connecté, 3=en charge, 4=charge terminée)
        - amp: Courant de charge configuré (en A)
        - nrg: Tableau des valeurs énergétiques [V, A, P, ...]
        - wh: Énergie totale chargée (en Wh)
        - eto: Énergie de la session actuelle (en Wh)
        - frc: Mode de charge (0=auto, 1=force on, 2=force off)
        """
        return {
            "car_state": raw_data.get("car", 1),
            "car_connected": raw_data.get("car", 1) >= 2,
            "charging": raw_data.get("car", 1) == 3,
            "current_limit_a": raw_data.get("amp", 6),
            "voltage_v": raw_data.get("nrg", [0])[0] if "nrg" in raw_data else 0,
            "current_a": raw_data.get("nrg", [0, 0])[1] if "nrg" in raw_data else 0,
            "power_w": raw_data.get("nrg", [0, 0, 0])[2] if "nrg" in raw_data else 0,
            "energy_session_wh": raw_data.get("eto", 0),
            "energy_total_wh": raw_data.get("wh", 0),
            "mode": raw_data.get("frc", 0),
            "error": raw_data.get("err", 0),
            "temperature_c": raw_data.get("tma", [0])[0] if "tma" in raw_data else 0,
        }
        
    async def set_current(self, current_a: int):
        """
        Définit le courant de charge
        
        Args:
            current_a: Courant en ampères (6-32A pour monophasé)
        """
        if not 6 <= current_a <= 32:
            logger.warning(f"Courant {current_a}A hors limites (6-32A)")
            current_a = max(6, min(32, current_a))
            
        if not self.connected:
            await self.connect()
            
        try:
            command = {
                "type": "setValue",
                "key": "amp",
                "value": current_a
            }
            await self.websocket.send(json.dumps(command))
            logger.info(f"Courant défini à {current_a}A")
            
        except Exception as e:
            logger.error(f"Erreur lors du réglage du courant: {e}")
            
    async def set_mode(self, mode: str):
        """
        Définit le mode de charge
        
        Args:
            mode: "stop", "eco", "fast", "scheduled"
        """
        mode_mapping = {
            "stop": 2,      # Force arrêt
            "eco": 0,       # Mode auto/eco
            "fast": 1,      # Force charge
            "scheduled": 0  # Mode auto avec programmation
        }
        
        frc_value = mode_mapping.get(mode, 0)
        
        if not self.connected:
            await self.connect()
            
        try:
            command = {
                "type": "setValue",
                "key": "frc",
                "value": frc_value
            }
            await self.websocket.send(json.dumps(command))
            logger.info(f"Mode défini à {mode} (frc={frc_value})")
            
        except Exception as e:
            logger.error(f"Erreur lors du changement de mode: {e}")
            
    async def start_charging(self, current_a: Optional[int] = None):
        """
        Démarre la charge
        
        Args:
            current_a: Courant optionnel (si non spécifié, utilise la valeur actuelle)
        """
        if current_a:
            await self.set_current(current_a)
        await self.set_mode("fast")
        logger.info("Charge démarrée")
        
    async def stop_charging(self):
        """Arrête la charge"""
        await self.set_mode("stop")
        logger.info("Charge arrêtée")
        
    async def set_eco_mode(self, min_surplus_w: int = 1500):
        """
        Active le mode Eco
        
        Args:
            min_surplus_w: Surplus minimum pour démarrer la charge
        """
        await self.set_mode("eco")
        
        # Le Wattpilot en mode eco ajuste automatiquement
        # mais on peut définir un courant minimum
        min_current = max(6, int(min_surplus_w / 230))
        await self.set_current(min_current)
        
        logger.info(f"Mode Eco activé (surplus min: {min_surplus_w}W)")
        
    def calculate_current_from_power(self, power_w: int, voltage_v: int = 230) -> int:
        """
        Calcule le courant nécessaire pour une puissance donnée
        
        Args:
            power_w: Puissance souhaitée en watts
            voltage_v: Tension (défaut 230V monophasé)
            
        Returns:
            Courant en ampères
        """
        current = int(power_w / voltage_v)
        return max(6, min(32, current))
        

async def main():
    """Fonction de test"""
    # Charger la configuration
    with open('../config/wattpilot-config.json', 'r') as f:
        config = json.load(f)
        
    wattpilot = WattpilotAPI(
        ip_address=config['wattpilot']['ip_address'],
        password=config['wattpilot']['password']
    )
    
    try:
        await wattpilot.connect()
        
        # Récupérer le statut
        status = await wattpilot.get_status()
        print("Status Wattpilot:")
        print(json.dumps(status, indent=2))
        
        # Test: définir le courant à 10A
        # await wattpilot.set_current(10)
        
        # Test: mode eco
        # await wattpilot.set_eco_mode(min_surplus_w=2000)
        
    finally:
        await wattpilot.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
