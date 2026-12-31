# devis-api

## Sommaire

1. [Présentation du projet](#1-présentation-du-projet)
2. [Lancer l’application et le pipeline](#2-lancer-lapplication-et-le-pipeline)
3. [Schéma du pipeline](#3-schéma-du-pipeline)
4. [Démonstration vidéo](#4-démonstration-vidéo)
5. [Outils choisis](#5-outils-choisis)
6. [Règles de sécurité](#6-règles-de-sécurité)
7. [Correspondance ISO 27001 / DORA](#7-correspondance-iso-27001--dora)
8. [Réponses aux questions](#8-réponses-aux-questions)
9. [Difficultés rencontrées](#9-difficultés-rencontrées)
10. [Mon apprentissage](#10-mon-apprentissage)
11. [Améliorations possibles](#11-améliorations-possibles)
12. [Utilisation de l’IA](#12-utilisation-de-lia)
13. [Conclusion](#13-conclusion)

---

## 1. Présentation du projet

Ce projet vise à sécuriser la chaîne de livraison d’une application de devis en ligne destinée à une compagnie d’assurance, en intégrant les principes du DevSecOps. Sans contrôle de sécurité automatisé, un secret exposé ou une bibliothèque vulnérable pourrait atteindre la production sans être détecté.

L’objectif est de mettre en place un pipeline CI/CD avec GitHub Actions, capable de détecter ces risques au plus tôt, à chaque `push` et `pull request`.

Le pipeline permet de :

- détecter les secrets dans le code et l’historique Git avec Gitleaks ;
- identifier les vulnérabilités de l’image Docker avec Trivy ;
- générer un inventaire des composants (SBOM) avec Syft, puis l’analyser avec Grype ;
- analyser le code source (SAST) avec Semgrep ;
- échouer lorsqu’un secret ou une vulnérabilité critique corrigeable est détecté ;
- conserver les rapports comme preuves d’audit.

Le projet comprend également :

- la publication des images sur GitHub Container Registry (GHCR), avec signature par Cosign ;
- un déploiement GitOps avec Argo CD sur un cluster Kubernetes local (kind) ;
- la détection à l’exécution avec Falco ;
- un tableau de bord Grafana présentant les résultats du pipeline ;
- la création d’une issue GitHub en cas d’échec des contrôles.

Ce projet s’inscrit dans une démarche de *Security by Design*, de traçabilité et d’amélioration continue, en contribuant aux exigences des référentiels ISO/IEC 27001 et DORA.

---

## 2. Lancer l’application et le pipeline

### 2.1 Lancer l’application avec Docker Compose

Pour construire l’image Docker et démarrer l’application :

```bash
docker compose up --build
```

L’application est accessible à l’adresse :

- [http://localhost:8000](http://localhost:8000)
- Vérification de santé : [http://localhost:8000/health](http://localhost:8000/health)

### 2.2 Déployer sur Kubernetes avec kind

Créer le cluster Kubernetes local :

```bash
kind create cluster --name devis --config kind-config.yaml
```

Déployer les ressources Kubernetes :

```bash
kubectl apply -f k8s/
```

Vérifier l’état des pods :

```bash
kubectl get pods
```

Accéder à l’application :

```bash
kubectl port-forward service/devis-api 8000:8000
```

L’application est ensuite accessible sur [http://localhost:8000](http://localhost:8000).

### 2.3 Configurer Argo CD

Après l’installation d’Argo CD, appliquer la configuration de l’application :

```bash
kubectl apply -f argocd/application.yaml
```

Argo CD surveille le dépôt Git et synchronise les ressources Kubernetes avec l’état défini dans le dépôt.

### 2.4 Installer Falco

Falco permet de détecter des comportements suspects à l’exécution dans le cluster Kubernetes.

Installation avec Helm :

```bash
helm install falco falcosecurity/falco \
  -n falco \
  --create-namespace \
  --set driver.kind=modern_ebpf \
  --set tty=true
```

### 2.5 Lancer le tableau de bord Grafana

La collecte des résultats du pipeline est automatisée grâce à un conteneur Docker dédié appelé **Collector**. Il exécute le script Python toutes les 30 secondes afin de récupérer les résultats des workflows GitHub Actions et de mettre à jour les fichiers CSV.

Le tableau de bord repose sur trois services :

- **Collector :** exécute automatiquement le script de collecte toutes les 30 secondes.
- **Nginx :** expose les fichiers CSV générés par le Collector.
- **Grafana :** récupère les données et affiche les résultats dans le tableau de bord.

Configurer les variables d'environnement nécessaires dans le fichier `.env` :

```env
GH_TOKEN=VOTRE_GITHUB_TOKEN

```

Construire et démarrer les services :

```bash
docker compose -f dashboard/compose.yaml up -d --build
```

Vérifier l'état des conteneurs :

```bash
docker compose -f dashboard/compose.yaml ps
```

Consulter les logs du Collector :

```bash
docker compose -f dashboard/compose.yaml logs -f collector
```

Les fichiers générés sont :

- `dashboard/data/vulns.csv` : résultats des vulnérabilités détectées par Trivy.
- `dashboard/data/controls.csv` : résultats des contrôles de sécurité.

Les fichiers CSV sont partagés entre les services Docker grâce à un volume commun.

Le tableau de bord est accessible sur :

[http://localhost:3000](http://localhost:3000)

### 2.6 Exécution du pipeline CI/CD

Le pipeline GitHub Actions se déclenche automatiquement lors d’un `push` ou d’une `pull request`.

Les rapports générés sont conservés comme artefacts GitHub pendant 90 jours.

La publication de l’image sur GHCR, sa signature avec Cosign et la mise à jour des manifestes Kubernetes sont réalisées sur la branche `main`, lorsque les conditions du workflow sont respectées.

En cas d’échec d’un contrôle de sécurité, une issue GitHub est créée afin de faciliter le suivi du problème.

---

## 3. Schéma du pipeline


![Architecture du pipeline CI/CD sécurisé DevSecOps](docs/pipeline-devsecops.png)


*Le schéma présente les différentes étapes du pipeline, depuis le déclenchement GitHub jusqu’au déploiement Kubernetes et à la surveillance de l’application.*

---

## 4. Démonstration vidéo

Cette vidéo présente le fonctionnement global du projet, depuis le déclenchement du pipeline CI/CD jusqu'au déploiement et à la surveillance de l'application.

Elle montre notamment :

- L'exécution du pipeline GitHub Actions.
- Un échec du pipeline sur une vulnérabilité critique corrigeable, puis sa correction.
- Les contrôles de sécurité avec Gitleaks, Trivy, Syft, Grype et Semgrep.
- La génération et la conservation des rapports de sécurité.
- La publication de l'image Docker sur GHCR et sa signature avec Cosign.
- Le déploiement sur Kubernetes avec Argo CD.
- La détection des comportements suspects avec Falco.
- La visualisation des résultats avec Grafana.

[▶ Voir la démonstration du pipeline DevSecOps](https://drive.google.com/file/d/1ijHittuLxAFsPlJk3pbvspXhBzNQHjJH/view?usp=sharing)

---

## 5. Outils choisis

| Outil                       | Rôle                                  | Pourquoi ce choix ?                                                   |
| --------------------------- | ------------------------------------- | --------------------------------------------------------------------- |
| Docker (multistage, `slim`) | Conteneurisation                      | Image légère, version fixée et utilisateur non root                   |
| GitHub Actions              | CI/CD                                 | Demandé par le test et intégré au dépôt                               |
| Gitleaks                    | Détection des secrets                 | Analyse également l'historique Git                                    |
| Trivy                       | Analyse des vulnérabilités de l'image | Permet de bloquer selon la gravité et la disponibilité d'un correctif |
| Syft                        | Génération du SBOM                    | Produit un inventaire des composants au format CycloneDX              |
| Grype                       | Analyse du SBOM                       | Identifie les vulnérabilités présentes dans les composants            |
| Semgrep                     | Analyse du code source                | Repère des pratiques de programmation potentiellement risquées        |
| Cosign et GHCR              | Signature et registre                 | Permettent de publier et signer les images Docker                     |
| kind                        | Kubernetes local                      | Permet de tester un cluster Kubernetes localement                     |
| Argo CD                     | Déploiement GitOps                    | Synchronise le cluster avec les fichiers présents dans Git            |
| Falco                       | Sécurité à l'exécution                | Détecte les comportements suspects dans le cluster                    |
| Grafana                     | Tableau de bord                       | Visualise l'évolution des résultats Trivy d'un build à l'autre        |

---

## 6. Règles de sécurité

| Outil    | Règle appliquée                                                           | Justification                                                  |
| -------- | ------------------------------------------------------------------------- | -------------------------------------------------------------- |
| Gitleaks | Le pipeline échoue si un secret est détecté                               | Un secret exposé dans Git peut permettre un accès non autorisé |
| Trivy    | Le pipeline bloque les vulnérabilités critiques avec correctif disponible | Une version corrigée existe et permet de réduire le risque     |
| Syft     | Génération du SBOM à chaque build                                         | Permet de connaître les composants et leurs versions           |
| Grype    | Analyse informative du SBOM                                               | Fournit une deuxième analyse des vulnérabilités                |
| Semgrep  | Analyse informative du code source                                        | Les résultats nécessitent une validation humaine               |

Les permissions du workflow sont limitées au strict nécessaire. Les permissions par défaut sont en lecture seule et les permissions d’écriture sont accordées uniquement aux jobs qui en ont besoin.

Les actions GitHub utilisées sont référencées par leur SHA afin de garantir une version précise.

Pour les vulnérabilités critiques sans correctif disponible, une approche basée sur l’évaluation des risques est nécessaire. Il faut analyser le risque, limiter les accès concernés et renforcer la surveillance en attendant la disponibilité d'une version corrigée.

---

## 7. Correspondance ISO 27001 / DORA


| Contrôle | ISO 27001 (annexe A) | DORA | Preuve |
|---|---|---|---|
| Détection des secrets (Gitleaks) | A.5.17 – Informations d’authentification | [Article 9](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32022R2554#art_9) : protection et prévention | `gitleaks.json` |
| Analyse des vulnérabilités de l’image (Trivy) | A.8.8 – Gestion des vulnérabilités techniques | [Article 25](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32022R2554#art_25) : tests des outils et systèmes de TIC | `trivy.json` |
| Inventaire des composants (Syft) | A.5.9 – Inventaire des informations et autres actifs associés | [Article 8](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32022R2554#art_8) : identification | `sbom.cdx.json` |
| Analyse du SBOM (Grype) | A.8.8 – Gestion des vulnérabilités techniques | [Article 25](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32022R2554#art_25) : tests des outils et systèmes de TIC | `grype.json` |
| Analyse du code (Semgrep) | A.8.28 – Codage sécurisé | [Article 25](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32022R2554#art_25) : tests des outils et systèmes de TIC | `semgrep.json` |



**Références officielles :**

- [ISO/IEC 27001 – Sécurité de l'information](https://www.iso.org/standard/27001)
- [Règlement DORA (UE 2022/2554)](https://eur-lex.europa.eu/legal-content/FR/TXT/?uri=CELEX:32022R2554)

*Cette correspondance est indicative. La mise en place de ces contrôles ne constitue pas, à elle seule, une preuve de conformité aux référentiels.*

---

## 8. Réponses aux questions

### Question 1 : Pourquoi bloquer uniquement les vulnérabilités critiques qui ont un correctif ? Que faire d’une vulnérabilité critique sans correctif ?

Je bloque seulement les vulnérabilités critiques avec correctif, car une version corrigée existe déjà : on peut agir en mettant à jour.

Pour les vulnérabilités critiques sans correctif, je choisis une approche basée sur l’évaluation des risques. J’analyse les risques, je limite les accès et je renforce la surveillance afin de minimiser les risques d’exploitation.

### Question 2 : Trivy, Syft et Grype : à quoi sert chacun, et en quoi se recoupent-ils ?

Syft crée le SBOM : la liste des composants de l'image avec leurs versions. Grype analyse ce SBOM pour identifier les vulnérabilités, à titre informatif.

Trivy analyse directement l'image Docker et bloque le pipeline s'il trouve une vulnérabilité critique avec correctif.

Grype et Trivy se recoupent, car ils détectent tous deux des vulnérabilités, avec des résultats parfois différents. Trivy est plus généraliste : il peut aussi produire un SBOM, comme Syft, ou détecter des secrets et des erreurs de configuration.

### Question 3 : Une faille critique est publiée dans une bibliothèque très utilisée. Comment le SBOM aide-t-il à savoir si l'application est concernée ?

Le SBOM liste les composants de mon image avec leurs versions. Quand une faille est publiée, je cherche la bibliothèque concernée dans le SBOM, puis je compare ma version avec les versions vulnérables.

Si je suis concernée, je la mets à jour, je relance le pipeline et je redéploie. Sinon, le SBOM sert de preuve que j'ai vérifié.

---

## 9. Difficultés rencontrées

### 1. Analyse de l'historique Git avec Gitleaks

Au début, Gitleaks n'analysait pas tout l'historique Git, car le dépôt récupéré par GitHub Actions était limité au dernier commit.

J'ai ajouté `fetch-depth: 0` dans l'étape de récupération du code pour permettre l'analyse complète de l'historique.

### 2. Conservation des rapports en cas d'échec

Lorsqu'un contrôle Trivy échouait, les étapes suivantes n'étaient pas exécutées et certains rapports n'étaient donc pas générés ou conservés.

J'ai séparé la génération des rapports de l'étape de blocage du pipeline et utilisé `if: always()` pour conserver les rapports même en cas d'échec.

### 3. Conservation des rapports

Les runners GitHub Actions sont temporaires. Les fichiers générés ne sont donc pas conservés automatiquement après l'exécution.

J'ai utilisé les artefacts GitHub Actions pour conserver les rapports pendant 90 jours.

### 4. Automatisation de la collecte des résultats pour Grafana

Au début, la collecte des résultats du pipeline nécessitait l'exécution manuelle du script Python `dashboard/collect.py`.

Pour automatiser cette tâche, j'ai remplacé cette exécution manuelle par un conteneur Docker dédié, appelé Collector. Ce conteneur exécute automatiquement le script toutes les 30 secondes afin de récupérer les résultats des workflows GitHub Actions et de mettre à jour les fichiers CSV.

J'ai également utilisé un volume partagé entre les conteneurs Collector et Nginx pour rendre les fichiers CSV accessibles à Grafana.

---

## 10. Mon apprentissage

### Ce que je connaissais déjà

- Les principes du DevSecOps.
- Docker et Git.
- Le fonctionnement général d'un pipeline CI/CD.
- Les bases de Kubernetes.
- Les tests de sécurité avec Trivy et Semgrep.

### Ce que j'ai appris

- Le principe du SBOM et sa génération avec Syft.
- L'analyse d'un SBOM avec Grype pour identifier les vulnérabilités des composants.
- La correspondance entre les résultats des contrôles techniques et les exigences ISO 27001 et DORA.

### Ce que je souhaite approfondir

- La partie SOC : collecte et analyse des événements de sécurité, surveillance de Kubernetes et détection des comportements suspects.
- La sécurité Kubernetes, notamment RBAC et Network Policies.

---

## 11. Améliorations possibles

Plusieurs améliorations peuvent être envisagées pour renforcer davantage la sécurité du projet :

- **Archivage des rapports :** conserver les rapports de sécurité dans un stockage externe à GitHub.
- **Renforcement Kubernetes :** ajouter des politiques Kyverno, par exemple pour empêcher l'exécution de conteneurs en tant que root.
- **Tests DAST :** intégrer un outil comme OWASP ZAP pour tester dynamiquement l'application en cours d'exécution, détecter les vulnérabilités exploitables au niveau HTTP et compléter les analyses SAST et des dépendances.

---

## 12. Utilisation de l’IA

J'ai utilisé l'IA comme un outil d'assistance tout au long du projet pour :

- Comprendre le fonctionnement des outils utilisés, surtout Syft et Grype.
- M'aider à rédiger et améliorer le code du workflow GitHub Actions.
- Analyser et résoudre certaines erreurs rencontrées pendant la mise en place du pipeline.
- Organiser et améliorer la documentation du projet.

---

## 13. Conclusion

Ce projet m'a permis de mettre en pratique les principes du DevSecOps en intégrant plusieurs contrôles de sécurité dans un pipeline CI/CD avec GitHub Actions.

J'ai pu découvrir et utiliser différents outils pour détecter les secrets, analyser les vulnérabilités, générer un SBOM et sécuriser les images Docker. J'ai également travaillé sur la signature des images avec Cosign, le déploiement GitOps avec Argo CD et la détection à l'exécution avec Falco.

Au-delà de la mise en place technique, ce projet m'a permis de mieux comprendre l'importance de la traçabilité, de la gestion des vulnérabilités et du lien entre les contrôles techniques et les exigences de sécurité.
