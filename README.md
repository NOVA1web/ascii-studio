# ASCII Studio

Convertissez une vidéo en animation ASCII couleur et regardez-la dans votre terminal. ASCII Studio traite les images en local et crée un script Python autonome que vous pouvez partager.

[**Télécharger ASCII Studio 4.0 pour Windows, macOS et Linux**](https://github.com/NOVA1web/ascii-studio/releases/download/v4.0/ASCII_Studio_Desktop.zip) · [Archive d’origine](https://github.com/NOVA1web/ascii-studio/releases/download/v4.0/ASCII_Studio_TUI.zip)

![Interface d’ASCII Studio 4.0 dans le terminal avec la démo animée de nébuleuse, le menu et le journal](docs/ascii-studio.png)

## Fonctionnalités

- Aperçu en caractères ASCII et en couleurs RVB 24 bits, avec lecture plein écran.
- Réglage automatique de la résolution et de la cadence selon la vidéo.
- Bibliothèque locale pour retrouver et relire les conversions.
- Export dans un fichier `.py` qui contient l’animation et son lecteur. Seul Python 3 est nécessaire pour le lire.

La conversion ne conserve pas le son. Les formats acceptés dépendent des codecs disponibles dans OpenCV.

## Installation

Installez [Python 3](https://www.python.org/downloads/) (3.12 recommandé), puis décompressez **ASCII_Studio_Desktop.zip** dans un dossier où vous pouvez écrire. Ouvrez le dossier **ASCII_Studio_Desktop**. Si vous avez cloné le dépôt, utilisez la racine du clone.

| Système | Démarrage |
| --- | --- |
| Windows 10 ou 11 | Double-cliquez sur `Lancer.bat` ou lancez `.\Lancer.bat` dans Windows Terminal avec PowerShell. |
| macOS | Dans Terminal, exécutez `bash Lancer.command`. |
| Linux | Dans un terminal avec Bash, exécutez `bash Lancer.command`. Sur Debian ou Ubuntu, installez `python3-venv` si nécessaire. |

Par exemple, sur macOS ou Linux si le dossier se trouve dans `Downloads` :

```bash
cd ~/Downloads/ASCII_Studio_Desktop
bash Lancer.command
```

Au premier démarrage, le lanceur crée un environnement local `.venv` et installe NumPy et OpenCV. Une connexion Internet est nécessaire pour cette étape. Les conversions se font ensuite en local.

Le dossier `windows/` adapte le clavier et le terminal Windows. Les deux lanceurs utilisent les mêmes fichiers Python d’origine. Le fichier `LISEZ-MOI.txt` est la notice historique pour macOS et Linux.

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
python3 exports/NOM_ascii.py  # macOS et Linux
py -3 exports/NOM_ascii.py    # Windows avec le lanceur Python
```
