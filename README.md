# ASCII Studio

Convertissez une vidéo en animation ASCII couleur et regardez-la dans votre terminal. ASCII Studio traite les images en local et crée un script Python autonome que vous pouvez partager.

[**Télécharger ASCII Studio 4.0 pour macOS**](https://github.com/NOVA1web/ascii-studio/releases/download/v4.0/ASCII_Studio_TUI.zip) · [Notes de version](https://github.com/NOVA1web/ascii-studio/releases/tag/v4.0)

![Interface d’ASCII Studio 4.0 dans le terminal avec la démo animée de nébuleuse, le menu et le journal](docs/ascii-studio.png)

## Fonctionnalités

- Aperçu en caractères ASCII et en couleurs RVB 24 bits, avec lecture plein écran.
- Réglage automatique de la résolution et de la cadence selon la vidéo.
- Bibliothèque locale pour retrouver et relire les conversions.
- Export dans un fichier `.py` qui contient l’animation et son lecteur. Seul Python 3 est nécessaire pour le lire.

La conversion ne conserve pas le son. Les formats acceptés dépendent des codecs disponibles dans OpenCV.

## Installation sur macOS

1. Installez [Python 3 pour macOS](https://www.python.org/downloads/macos/) si nécessaire.
2. Téléchargez **ASCII_Studio_TUI.zip** depuis la release et décompressez-le dans **Téléchargements**.
3. Ouvrez Terminal et lancez les commandes suivantes.

```bash
cd ~/Downloads/ASCII_Studio_TUI
bash Lancer.command
```

Au premier démarrage, le lanceur crée un environnement local `.venv` et installe NumPy et OpenCV. Cette étape nécessite une connexion Internet. Pour les lancements suivants, réutilisez les mêmes commandes.

Si vous avez cloné le dépôt, exécutez `bash Lancer.command` à la racine du clone.

Pour profiter des couleurs, utilisez un terminal compatible TrueColor comme iTerm2. Prévoyez au moins 64 colonnes et 23 lignes. Une fenêtre de 150 colonnes sur 45 lignes offre un aperçu plus détaillé.

## Première conversion

Appuyez sur **1**, glissez une vidéo dans le terminal et validez avec **Entrée**. ASCII Studio enregistre automatiquement le résultat dans `exports/`.

| Touche | Action |
| --- | --- |
| ↑ / ↓ puis Entrée | Choisir une option |
| 2 ou 3 | Ouvrir les conversions enregistrées |
| 4 ou F | Passer en plein écran |
| Espace | Mettre en pause ou reprendre |
| R | Rejouer depuis le début |
| Échap | Fermer la liste des conversions |
| Q | Quitter |

Pour lire un export indépendamment de l’application, remplacez le nom ci-dessous par celui du fichier créé.

```bash
python3 exports/NOM_ascii.py
```
