# Architecture Technique et Sécurité — InvestMap

Ce document synthétise les choix d'ingénierie logicielle, les flux de traitement documentaire, le modèle de données et les règles de sécurité par rôle appliqués dans le MVP d'InvestMap.

---

## 1. Principes d'Architecture

![Architecture technique InvestMap](architecture_investmap.png)

L'interface React 19 communique avec l'API FastAPI en JSON, avec un jeton JWT pour les opérations authentifiées. Le serveur applique les droits par rôle, traite les PDF avec `pypdf`, indexe des passages citables et conserve les fichiers PDF/MP4 dans `storage/`. Les données du lancement local résident dans SQLite via SQLAlchemy. L'assistant utilise une réponse extraite du dossier en mode démo ; un appel Groq est possible si une clé est configurée et que le mode démo est désactivé.

Le schéma représente le **MVP effectivement implémenté**. Le système multi-agents du croquis de référence n'existe pas dans le code. PostgreSQL figure dans une configuration Docker, mais la base utilisée au lancement local actuel est SQLite.

### Architecture cible simplifiée

![Architecture cible simplifiée InvestMap](architecture_cible_simplifiee.png)

Cette vue reprend l'architecture proposée avec React et TypeScript, Supabase Auth, FastAPI, l'assistant RAG, PostgreSQL, un stockage privé, quatre étapes de préparation, la lecture PDF avec OCR et les modèles IA. FastAPI déclenche directement la lecture et la préparation des documents. L'OCR reste prévu pour les PDF scannés ; `pypdf` assure la lecture des PDF textuels. Les composants de cette vue ne doivent pas être confondus avec ceux du MVP déjà implémenté.

Le [workflow combiné](WORKFLOW.md) associe chaque étape du parcours porteur, administrateur et investisseur aux composants de cette architecture cible.

---

## 2. Modèle de Données et Entités

1. **User (`users`)** :
   - `id`, `email`, `full_name`, `role` (`porteur`, `investisseur`, `admin`), `investor_status` (`none`, `pending`, `validated`, `rejected`), `organization`, `is_mre`.
2. **Project (`projects`)** :
   - `id`, `title`, `slug`, `sector`, `region`, `city`, `stage`, `target_amount_dh`, `status` (`draft`, `submitted`, `changes_requested`, `published`, `withdrawn`), `owner_id`, `current_version_id`.
3. **ProjectVersion (`project_versions`)** :
   - Versionnement immuable des fiches. `summary`, `detailed_description`, `team_description`, `target_amount_dh`, `extracted_facts` (JSON), `missing_fields`, `clarification_questions`, `status`.
4. **Document (`documents`)** :
   - Fichiers PDF attachés. `file_path`, `file_size_bytes`, `page_count`, `processing_status` (`pending`, `processing`, `completed`, `failed`), `extracted_text_by_page` (JSON).
5. **Passage (`passages`)** :
   - Segments textuels indexés avec `page_number`, `document_id`, `project_id`, `version_id`.
6. **Reel (`reels`)** :
   - Vidéos verticales de pitch. `video_path`, `duration_seconds` (≤ 60s), `width`, `height`, `is_vertical`, `transcript`, `status` (`draft`, `submitted`, `changes_requested`, `published`, `withdrawn`).
7. **InvestorAuthorization (`investor_authorizations`)** :
   - Droits d'accès accordés par l'administrateur aux documents confidentiels pour un investisseur validé.
8. **ContactRequest (`contact_requests`)** :
   - Demande de mise en relation : `investor_id`, `project_id`, `message`, `status` (`pending`, `accepted`, `rejected`), `response_message`.
9. **AuditLog (`audit_logs`)** :
   - Historique horodaté des décisions administratives et transitions de statuts.

---

## 3. Matrice des Rôles et Contrôles d'Accès Côté Serveur (RBAC)

| Ressource / Action | Porteur de projet | Investisseur Non Validé | Investisseur Validé & Autorisé | Administrateur |
| :--- | :---: | :---: | :---: | :---: |
| **Créer un projet** | ✅ | ❌ (403) | ❌ (403) | ✅ |
| **Téléverser un PDF / Reel** | ✅ (ses projets) | ❌ (403) | ❌ (403) | ✅ |
| **Voir catalogue public** | ✅ (ses projets + publiés) | ✅ (publiés uniquement) | ✅ (publiés uniquement) | ✅ (tous) |
| **Télécharger PDF confidentiel** | ✅ (ses projets) | ❌ (403) | ✅ (projet autorisé) | ✅ (tous) |
| **Assistant IA avec citations** | ✅ (ses projets) | ❌ (403) | ✅ (projet autorisé) | ✅ (tous) |
| **Demande de contact** | ❌ (répond aux demandes) | ✅ | ✅ (anti-doublon) | ❌ |
| **Valider / Publier projet** | ❌ (403) | ❌ (403) | ❌ (403) | ✅ |
| **Habiliter investisseurs (KYC)** | ❌ (403) | ❌ (403) | ❌ (403) | ✅ |

### Règle d'Escalade de Privilège
Les utilisateurs ne peuvent jamais modifier leur propre rôle (`role`) ou leur statut de validation (`investor_status`). Seul un administrateur authentifié peut modifier ces champs via l'endpoint dédié.

---

## 4. Pipeline de Traitement des Documents PDF

Le traitement s'exécute en 4 étapes bien délimitées (`PDFProcessingPipeline`) :

1. **Lecture** : Découpage paginé avec extraction du texte et conservation rigoureuse des numéros de page réels (`page_number`).
2. **Extraction** : Détection des 7 faits structurés (Nom, Activité, Secteur, Région marocaine, Équipe fondatrice, Stade, Montant en DH) avec rattachement systématique de chaque fait à sa page source.
3. **Résumé** : Synthèse d'une accroche exécutive pour les investisseurs et d'une description détaillée.
4. **Contrôle & Audit** : Détection automatique des contradictions, des champs manquants ou incertains (marqués « À confirmer »), et génération des questions de clarification pour le porteur.

### Idempotence et Relance
Lorsqu'un traitement est relancé suite à une erreur, les passages et faits précédemment enregistrés pour cette version sont purgés avant ré-insertion. Aucun doublon n'est créé en base.

---

## 5. Moteur de Citations et Assistant IA

1. L'investisseur pose une question via `/api/assistant/ask`.
2. Le backend vérifie :
   - Que `user.role == "investisseur"` ET `user.investor_status == "validated"`.
   - Qu'une autorisation active existe dans `investor_authorizations` pour ce projet.
3. Recherche des passages textuels pertinents de la version publiée.
4. Génération de la réponse :
   - Si la réponse est présente dans le document : formulation claire citant le document et le numéro de page.
   - **Si l'information est absente** (ex : brevets déposés en Asie) : le moteur déclare formellement que l'information est absente du dossier, conformément aux exigences d'audit.

---

## 6. Règles Métier des Reels

1. **Durée maximale** : 60 secondes.
2. **Taille maximale** : 50 Mo.
3. **Format** : MP4 vertical (hauteur > largeur).
4. **Dépendance de publication** : Un Reel ne peut être publié que si sa fiche projet parente est dans l'état `published`. Si la fiche est retirée ou renvoyée en correction, le Reel est masqué du fil public de découverte.
