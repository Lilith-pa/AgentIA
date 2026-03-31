# AgentIA 🤖

Un **agent intelligent basé sur modèle** pour gérer automatiquement un inventaire : prédire la demande, optimiser le stock et décider quand commander.

---

## 📋 Vue d'ensemble

**AgentIA** est un système de gestion d'inventaire autonome qui :
- 📊 **Maintient l'état du stock** en temps réel
- 🔮 **Prédit la demande future** via analyse de tendances
- 📦 **Prend des décisions de commande** intelligentes
- ⏱️ **Suit les livraisons** et gère les délais

L'agent fonctionne sans intervention manuelle et s'adapte à différents scénarios réalistes (pics de demande, retards, stock critique).

---

## 🎯 Fonctionnalités principales

### 1️⃣ Mise à jour du stock
- Enregistre les ventes et met à jour le stock en temps réel
- Traite les livraisons et les ajoute à l'inventaire
- Maintient un historique pour l'analyse

### 2️⃣ Prédiction de la demande
- **Moyenne mobile (7 jours)** : lisse les variations naturelles
- **Tendance** : détecte les hausses/baisses/stabilité
- S'adapte aux changements de comportement des clients

### 3️⃣ Décision de commande intelligente
- Commande si : `stock < seuil critique` OU `demande prédite élevée`
- Ajuste les quantités en fonction de la tendance
- Minimise les ruptures de stock tout en évitant l'over-stock

### 4️⃣ Gestion des commandes
- Suit les commandes en attente, en transit, livrées
- Gère les retards de livraison
- Déclenchche des commandes d'urgence si nécessaire

---

## 📈 Scénarios traités

| Scénario | Situation | Réaction |
|----------|-----------|----------|
| **Normal** | Ventes régulières, livraisons ponctuelles | ✅ Stock équilibré, peu de commandes |
| **Pic de demande** | Augmentation soudaine des ventes | 🚀 Détection rapide, commande accrue |
| **Retard livraison** | Commande non reçue à temps | ⚠️ Alerte, commande d'urgence |
| **Stock critique** | Inventaire presque vide | 🔴 Priorité maximale, commande immédiate |

---

## 📁 Structure du projet

```
AgentIA/
│
├── data/                    # Datasets (ignoré par git)
├── notebooks/               # Tests et exploration (Jupyter)
├── src/                     # Code principal
│   ├── __init__.py
│   ├── inventory_agent.py   # Agent d'inventaire 🎯
│   ├── main.py              # Point d'entrée
│   ├── preprocessing.py      # Prétraitement des données
│   └── model.py              # Modèles
│
├── requirements.txt         # Dépendances Python
├── README.md               # Ce fichier
└── .gitignore              # Fichiers à ignorer
```

---

## 🚀 Installation

### Prérequis
- Python 3.8+
- pip

### Étapes

1. **Cloner le repository**
```bash
git clone https://github.com/Lilith-pa/AgentIA.git
cd AgentIA
```

2. **Créer un environnement virtuel** (optionnel mais recommandé)
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

---

## 💻 Utilisation

### Exécution rapide

```bash
python src/inventory_agent.py
```

Cela lance une démo des 4 scénarios avec logs détaillés.

### Utilisation en tant que module

```python
from src.inventory_agent import InventoryAgent

# Créer un agent
agent = InventoryAgent(
    initial_stock=100,
    lead_time_days=5,
    reorder_point=20,
    reorder_quantity=50
)

# Enregistrer une vente
agent.record_sale(10)

# Prédire la demande
demand = agent.predict_demand()

# Décider une commande
order = agent.decide_order()
```

---

## 📊 Exemple de sortie

```
=== SCÉNARIO 1 : FONCTIONNEMENT NORMAL ===
Jour 1: Vente de 10 unités | Stock: 90 | Commandes: []
Jour 2: Vente de 12 unités | Stock: 78 | Commandes: []
...
Jour 7: Demande estimée (7j): 10.0 unités | Tendance: Stable
Action: Aucune commande nécessaire - Stock suffisant

=== SCÉNARIO 2 : PIC DE DEMANDE ===
Jour 1-3: Ventes régulières
Jour 4: AUGMENTATION SOUDAINE - 58 unités vendues!
...
Tendance: HAUSSE DÉTECTÉE
Action: 📦 NOUVELLE COMMANDE - Qty: 150 unités
```

---

## 🔧 Classes et méthodes clés

### `InventoryAgent`

| Méthode | Description |
|---------|-------------|
| `record_sale(qty)` | Enregistre une vente |
| `receive_delivery(order_id, qty)` | Traite une livraison |
| `predict_demand()` | Calcule la demande moyenne |
| `predict_demand_trend()` | Détecte hausse/baisse/stabilité |
| `decide_order()` | Crée une commande si nécessaire |
| `check_pending_orders()` | Vérifie l'état des commandes |

---

## 🧪 Tests

Le script principal inclut 4 scénarios testés pour valider :
- ✅ Mise à jour correcte du stock
- ✅ Prédictions précises
- ✅ Décisions adaptées aux conditions
- ✅ Gestion des cas limites

Exécutez les scénarios :
```bash
python src/inventory_agent.py
```

---

## 📝 Licence

MIT - Libre d'utilisation

---

## 👤 Auteur

**Lilith-pa** - [GitHub](https://github.com/Lilith-pa/AgentIA)

---

## 📮 Contribution

Les contributions sont bienvenues ! Ouvrez une issue ou un PR pour suggérer des améliorations.

---

**Dernière mise à jour:** Janvier 2026
