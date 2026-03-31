"""
Agent d'Inventaire Intelligent
Maintient l'état du stock, prédit la demande et décide les commandes
"""

from dataclasses import dataclass, field
from typing import List, Dict
from datetime import datetime, timedelta
from enum import Enum
import statistics


class OrderStatus(Enum):
    """États possibles d'une commande"""
    PENDING = "en attente"
    IN_TRANSIT = "en transit"
    DELIVERED = "livrée"


@dataclass
class Order:
    """Représente une commande"""
    order_id: int
    quantity: int
    order_date: datetime
    expected_delivery: datetime
    status: OrderStatus = OrderStatus.PENDING
    
    def days_until_delivery(self) -> int:
        """Retourne les jours restants avant livraison"""
        return (self.expected_delivery - datetime.now()).days


@dataclass
class SalesEvent:
    """Représente un événement de vente"""
    quantity: int
    date: datetime


@dataclass
class DeliveryEvent:
    """Représente un événement de livraison"""
    quantity: int
    date: datetime


class InventoryAgent:
    """
    Agent intelligent de gestion d'inventaire
    Gère le stock, prédit la demande et décide les commandes
    """
    
    def __init__(
        self,
        initial_stock: int = 100,
        reorder_point: int = 20,
        reorder_quantity: int = 50,
        lead_time_days: int = 5
    ):
        """
        Initialise l'agent d'inventaire
        
        Args:
            initial_stock: Quantité initiale en stock
            reorder_point: Seuil minimal avant de commander
            reorder_quantity: Quantité à commander
            lead_time_days: Délai de livraison moyen en jours
        """
        self.current_stock = initial_stock
        self.reorder_point = reorder_point
        self.reorder_quantity = reorder_quantity
        self.lead_time_days = lead_time_days
        
        # Historique et suivi
        self.sales_history: List[SalesEvent] = []
        self.delivery_history: List[DeliveryEvent] = []
        self.orders: List[Order] = []
        self.alerts: List[str] = []
        
        # Compteur pour les IDs de commande
        self._next_order_id = 1
    
    # ============ MISE À JOUR DU STOCK ============
    
    def record_sale(self, quantity: int) -> bool:
        """
        Enregistre une vente et met à jour le stock
        
        Args:
            quantity: Quantité vendue
            
        Returns:
            True si vente acceptée, False si stock insuffisant
        """
        if quantity > self.current_stock:
            self.alerts.append(
                f"⚠️ ALERTE: Stock insuffisant pour vendre {quantity}. "
                f"Stock actuel: {self.current_stock}"
            )
            return False
        
        # Décrémenter le stock
        self.current_stock -= quantity
        
        # Enregistrer dans l'historique
        self.sales_history.append(SalesEvent(quantity, datetime.now()))
        
        print(f"✓ Vente enregistrée: {quantity} unités | Stock: {self.current_stock}")
        return True
    
    def receive_delivery(self, order_id: int) -> bool:
        """
        Enregistre une livraison et met à jour le stock
        
        Args:
            order_id: ID de la commande livrée
            
        Returns:
            True si livraison réussie, False si commande non trouvée
        """
        # Trouver la commande
        order = next((o for o in self.orders if o.order_id == order_id), None)
        if not order:
            self.alerts.append(f"❌ Commande {order_id} non trouvée")
            return False
        
        # Mettre à jour le stock
        self.current_stock += order.quantity
        order.status = OrderStatus.DELIVERED
        
        # Enregistrer la livraison
        self.delivery_history.append(DeliveryEvent(order.quantity, datetime.now()))
        
        print(f"✓ Livraison reçue: {order.quantity} unités | Stock: {self.current_stock}")
        return True
    
    def get_current_stock(self) -> int:
        """Retourne le stock actuel"""
        return self.current_stock
    
    # ============ PRÉDICTION DE LA DEMANDE ============
    
    def predict_demand(self, window_size: int = 7) -> float:
        """
        Prédit la demande future basée sur l'historique des ventes
        Utilise la moyenne mobile simple
        
        Args:
            window_size: Nombre de jours précédents à considérer
            
        Returns:
            Demande estimée (moyenne des ventes récentes)
        """
        if not self.sales_history:
            print("ℹ️ Pas d'historique de ventes - demande estimée par défaut: 2")
            return 2.0
        
        # Obtenir les ventes du dernier window_size
        cutoff_date = datetime.now() - timedelta(days=window_size)
        recent_sales = [
            s.quantity for s in self.sales_history 
            if s.date >= cutoff_date
        ]
        
        if not recent_sales:
            estimated_demand = self.sales_history[-1].quantity
        else:
            estimated_demand = statistics.mean(recent_sales)
        
        print(f"📊 Demande prédite: {estimated_demand:.1f} unités/jour")
        return estimated_demand
    
    def predict_demand_trend(self) -> str:
        """
        Détecte la tendance de la demande
        
        Returns:
            "hausse", "baisse" ou "stable"
        """
        if len(self.sales_history) < 2:
            return "stable"
        
        # Comparer les 3 derniers jours avec les 3 jours avant
        recent_period = self.sales_history[-3:]
        previous_period = self.sales_history[-6:-3]
        
        if not recent_period or not previous_period:
            return "stable"
        
        recent_avg = statistics.mean([s.quantity for s in recent_period])
        previous_avg = statistics.mean([s.quantity for s in previous_period])
        
        change_percent = ((recent_avg - previous_avg) / previous_avg * 100) if previous_avg > 0 else 0
        
        if change_percent > 10:
            trend = "hausse"
        elif change_percent < -10:
            trend = "baisse"
        else:
            trend = "stable"
        
        print(f"📈 Tendance: {trend} ({change_percent:.1f}%)")
        return trend
    
    # ============ DÉCISION DE COMMANDE ============
    
    def decide_order(self) -> Order | None:
        """
        Décide si une commande est nécessaire basée sur:
        - Stock actuel vs seuil de réapprovisionnement
        - Demande prédite
        - Commandes déjà en cours
        
        Returns:
            Order si commande décidée, None sinon
        """
        # Obtenir la demande prédite
        predicted_demand = self.predict_demand()
        
        # Estimer le stock à la réception de la commande
        # = stock actuel - consommation pendant le délai
        estimated_stock_at_receipt = self.current_stock - (predicted_demand * self.lead_time_days)
        
        # Vérifier les conditions de commande
        should_order = False
        reason = ""
        
        if self.current_stock < self.reorder_point:
            should_order = True
            reason = f"Stock critique ({self.current_stock} < {self.reorder_point})"
        elif estimated_stock_at_receipt < self.reorder_point:
            should_order = True
            reason = f"Stock estimé à réception insuffisant ({estimated_stock_at_receipt:.0f})"
        elif self.predict_demand_trend() == "hausse" and self.current_stock < self.reorder_point * 2:
            should_order = True
            reason = "Demande en hausse - stock préventif"
        
        if should_order:
            return self._create_order(reason)
        else:
            print("ℹ️ Pas de commande nécessaire")
            return None
    
    def _create_order(self, reason: str) -> Order:
        """
        Crée une commande interne
        
        Args:
            reason: Raison de la commande
            
        Returns:
            La commande créée
        """
        order = Order(
            order_id=self._next_order_id,
            quantity=self.reorder_quantity,
            order_date=datetime.now(),
            expected_delivery=datetime.now() + timedelta(days=self.lead_time_days)
        )
        
        self.orders.append(order)
        self._next_order_id += 1
        
        print(f"📦 Commande créée #{order.order_id}: {order.quantity} unités")
        print(f"   Raison: {reason}")
        print(f"   Livraison attendue: {order.expected_delivery.strftime('%Y-%m-%d')}")
        
        return order
    
    # ============ GESTION DES COMMANDES ============
    
    def check_pending_orders(self) -> List[Order]:
        """
        Vérifie l'état des commandes en cours
        Simule les changements d'état
        
        Returns:
            Liste des commandes en attente
        """
        pending_orders = [o for o in self.orders if o.status != OrderStatus.DELIVERED]
        
        if not pending_orders:
            print("ℹ️ Toutes les commandes sont livrées")
            return []
        
        for order in pending_orders:
            # Simulation: mettre à jour le statut selon la date
            days_remaining = order.days_until_delivery()
            
            if days_remaining <= 0:
                # Marquer comme livrée automatiquement
                self.receive_delivery(order.order_id)
            elif days_remaining <= 2:
                order.status = OrderStatus.IN_TRANSIT
                print(f"🚚 Commande #{order.order_id}: En transit ({days_remaining} jours)")
            else:
                print(f"⏳ Commande #{order.order_id}: En attente ({days_remaining} jours)")
        
        return pending_orders
    
    def simulate_delayed_delivery(self, order_id: int, delay_days: int) -> bool:
        """
        Simule un retard de livraison
        
        Args:
            order_id: ID de la commande
            delay_days: Jours de retard à ajouter
            
        Returns:
            True si succès
        """
        order = next((o for o in self.orders if o.order_id == order_id), None)
        if not order:
            return False
        
        order.expected_delivery += timedelta(days=delay_days)
        self.alerts.append(f"🔴 RETARD DÉTECTÉ: Commande #{order_id} retardée de {delay_days} jours!")
        print(f"🔴 Retard simulé: Commande #{order_id} (+{delay_days} jours)")
        return True
    
    def get_orders_status(self) -> Dict:
        """Retourne l'état de toutes les commandes"""
        return {
            'total': len(self.orders),
            'pending': sum(1 for o in self.orders if o.status == OrderStatus.PENDING),
            'in_transit': sum(1 for o in self.orders if o.status == OrderStatus.IN_TRANSIT),
            'delivered': sum(1 for o in self.orders if o.status == OrderStatus.DELIVERED)
        }
    
    # ============ RAPPORT ET DIAGNOSTIQUE ============
    
    def print_status(self):
        """Affiche un rapport complet de l'état de l'inventaire"""
        print("\n" + "="*60)
        print("📊 RAPPORT D'INVENTAIRE")
        print("="*60)
        print(f"Stock actuel: {self.current_stock} unités")
        print(f"Seuil de réapprovisionnement: {self.reorder_point} unités")
        print(f"Délai de livraison: {self.lead_time_days} jours")
        
        orders_status = self.get_orders_status()
        print(f"\nCommandes:")
        print(f"  - Total: {orders_status['total']}")
        print(f"  - En attente: {orders_status['pending']}")
        print(f"  - En transit: {orders_status['in_transit']}")
        print(f"  - Livrées: {orders_status['delivered']}")
        
        print(f"\nHistorique:")
        print(f"  - Ventes enregistrées: {len(self.sales_history)}")
        print(f"  - Livraisons reçues: {len(self.delivery_history)}")
        
        if self.alerts:
            print(f"\n⚠️  Alertes ({len(self.alerts)}):")
            for alert in self.alerts:
                print(f"   {alert}")
        
        print("="*60 + "\n")


# ============ SCÉNARIOS DE TEST ============

def scenario_1_normal_operations():
    """
    Scénario 1: Fonctionnement normal
    Ventes régulières et livraisons ponctuelles
    """
    print("\n" + "🟢 "*20)
    print("SCÉNARIO 1: FONCTIONNEMENT NORMAL")
    print("🟢 "*20 + "\n")
    
    agent = InventoryAgent(
        initial_stock=100,
        reorder_point=20,
        reorder_quantity=50,
        lead_time_days=5
    )
    
    print("Jour 1-3: Ventes régulières")
    agent.record_sale(10)
    agent.record_sale(12)
    agent.record_sale(8)
    
    agent.print_status()
    
    print("Jour 4: Vérification et décision de commande")
    agent.decide_order()
    agent.check_pending_orders()
    
    agent.print_status()


def scenario_2_demand_spike():
    """
    Scénario 2: Pic de demande
    Augmentation soudaine des ventes
    """
    print("\n" + "🟡 "*20)
    print("SCÉNARIO 2: PIC DE DEMANDE")
    print("🟡 "*20 + "\n")
    
    agent = InventoryAgent(
        initial_stock=100,
        reorder_point=20,
        reorder_quantity=50,
        lead_time_days=5
    )
    
    print("Jours 1-3: Ventes normales")
    agent.record_sale(5)
    agent.record_sale(6)
    agent.record_sale(7)
    
    print("\nJour 4: PIC DE DEMANDE SOUDAIN")
    agent.record_sale(30)  # Pic
    agent.record_sale(28)  # Pic continue
    
    agent.print_status()
    
    print("Jour 5: Analyse et action de l'agent")
    trend = agent.predict_demand_trend()
    order = agent.decide_order()
    agent.check_pending_orders()
    
    agent.print_status()


def scenario_3_delivery_delay():
    """
    Scénario 3: Retard de livraison
    Commande non livrée à temps
    """
    print("\n" + "🔴 "*20)
    print("SCÉNARIO 3: RETARD DE LIVRAISON")
    print("🔴 "*20 + "\n")
    
    agent = InventoryAgent(
        initial_stock=100,
        reorder_point=20,
        reorder_quantity=50,
        lead_time_days=5
    )
    
    print("Étapes 1-3: Ventes et commande")
    agent.record_sale(15)
    agent.record_sale(20)
    agent.record_sale(18)
    
    order = agent.decide_order()
    agent.print_status()
    
    print("\nÉtape 4: Retard détecté - simulation du retard")
    if order:
        agent.simulate_delayed_delivery(order.order_id, 3)
    
    print("\nÉtape 5: Ventes continuent pendant le retard")
    agent.record_sale(25)
    agent.record_sale(22)
    
    print("\nÉtape 6: Réaction de l'agent au retard")
    agent.check_pending_orders()
    agent.decide_order()  # L'agent doit réagir au stock critique
    
    agent.print_status()


def scenario_4_critical_stock():
    """
    Scénario 4: Stock critique
    Stock presque vide avec forte demande
    """
    print("\n" + "⚫ "*20)
    print("SCÉNARIO 4: STOCK CRITIQUE")
    print("⚫ "*20 + "\n")
    
    agent = InventoryAgent(
        initial_stock=35,  # Peu de stock initial
        reorder_point=20,
        reorder_quantity=50,
        lead_time_days=5
    )
    
    agent.print_status()
    
    print("\nÉtape 1: Demandes importantes qui épuisent le stock")
    agent.record_sale(25)
    
    print("\nÉtape 2: Stock critique détecté")
    agent.decide_order()
    
    agent.print_status()
    
    print("\nÉtape 3: Plus de demande - situation critique")
    if agent.record_sale(8):
        print("La vente a réussi de justesse")
    else:
        print("Stock insuffisant - demande rejetée")
    
    print("\nÉtape 4: Suivi des commandes urgentes")
    agent.check_pending_orders()
    agent.print_status()
    
    print("\nÉtape 5: Livraison reçue - soulagement")
    orders = agent.get_orders_status()
    if orders['pending'] > 0:
        # Simuler livraison de la première commande
        first_pending = next(o for o in agent.orders if o.status == OrderStatus.PENDING)
        agent.receive_delivery(first_pending.order_id)
    
    agent.print_status()


if __name__ == "__main__":
    """
    Exécution des quatre scénarios
    """
    scenario_1_normal_operations()
    scenario_2_demand_spike()
    scenario_3_delivery_delay()
    scenario_4_critical_stock()
    
    print("\n" + "="*60)
    print("✅ TOUS LES SCÉNARIOS EXÉCUTÉS")
    print("="*60)
