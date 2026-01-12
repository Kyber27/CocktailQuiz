# Projet MSI - Cocktail Guesser

## Présenté par les _alcooliques notoires_

## 📖 Description

**Cocktail Guesser** est un jeu interactif où vous devez deviner les ingrédients d'un cocktail aléatoire en un temps limité. Testez vos connaissances et défiez vos amis sur le classement !

## ✨ Fonctionnalités

### 🎮 Deux modes de jeu
- **Mode Facile** : Les images des ingrédients sont affichées pour vous aider
- **Mode Difficile** : Devinez les ingrédients sans indices visuels

### 🌐 Multilingue
- Interface disponible en **Français** et **Anglais**
- Changement de langue en temps réel

### ⏱️ Système de chronomètre
- 60 secondes pour deviner tous les ingrédients
- Redirection automatique vers le classement à la fin du temps

### 🎯 Autocomplétion intelligente
- Suggestions d'ingrédients pendant la saisie
- Navigation au clavier (flèches + Enter)

### 🏆 Système de classement
- Classements séparés pour chaque mode
- Affichage du nombre d'ingrédients trouvés et du temps

## 📁 Structure du projet

```
projet-msi-alcooliques-notoires/
│
├── app.py                      # Application Flask principale
├── score.db                    # Base de données SQLite (générée automatiquement)
├── babel.cfg                   # Configuration Babel pour les traductions
│
├── templates/                 # Templates HTML
│   ├── index.html             # Page d'accueil
│   ├── game.html              # Mode difficile
│   ├── game_easy.html         # Mode facile
│   ├── score.html             # Page de classement
│   └── components/
│       ├── header.html        # Header avec navigation
│       └── footer.html        # Footer
│
└── translations/              # Fichiers de traduction
    └── en/
        └── LC_MESSAGES/
            ├── messages.po    # Traductions anglaises
            └── messages.mo    # Traductions compilées
```

## 🎯 Utilisation

### Jouer une partie

1. **Choisir un mode** : Facile ou Difficile
2. **Deviner les ingrédients** : Tapez un ingrédient et validez
3. **Utiliser l'autocomplétion** : Commencez à taper pour voir les suggestions
4. **Surveiller le chronomètre** : Vous avez 60 secondes
5. **Enregistrer votre score** : Entrez votre nom à la fin

### Changer de langue

Cliquez sur **FR** ou **EN** dans le header pour changer la langue de l'interface.

### Consulter les classements

- Cliquez sur "Voir classement facile" ou "Voir classement difficile" depuis l'accueil
- Ou consultez les classements depuis les onglets en haut de la page de scores

## 🛠️ Technologies utilisées

- **Backend** : Flask (Python)
- **Base de données** : SQLite
- **Frontend** : Bulma CSS
- **API externe** : [TheCocktailDB](https://www.thecocktaildb.com/)
- **Internationalisation** : Flask-Babel

## 📊 Base de données

### Table `scores`

| Colonne               | Type    | Description                        |
|-----------------------|---------|------------------------------------|
| id                    | INTEGER | Identifiant unique (auto-increment)|
| nom                   | TEXT    | Nom du joueur                      |
| cocktail              | TEXT    | Nom du cocktail                    |
| ingredients_trouves   | INTEGER | Nombre d'ingrédients trouvés       |
| ingredients_total     | INTEGER | Nombre total d'ingrédients         |
| temps                 | DECIMAL | Temps restant en secondes          |
| mode                  | TEXT    | Mode de jeu (normal/easy)          |
