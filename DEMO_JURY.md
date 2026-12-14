# Scénario de Démonstration pour le Jury (3 à 5 Minutes)

Ce scénario pas à pas permet de présenter l'ensemble des 6 fonctionnalités centrales d'InvestMap devant le jury de manière fluide, professionnelle et convaincante.

---

## ⏱️ Vue d'Ensemble du Chronométrage

- **0:00 - 0:45** : Introduction de la plateforme, public MRE et découverte via le Fil de Reels.
- **0:45 - 1:45** : Filtrage territorial (AgriTech & Fès-Meknès) et ouverture de la fiche SmartDrop.
- **1:45 - 3:00** : Démonstration de l'Assistant IA documentaire avec citations de pages exactes et test d'information absente.
- **3:00 - 3:45** : Envoi de la demande de mise en relation et protection anti-doublon.
- **3:45 - 4:45** : Parcours Porteur & Administrateur (dépôt PDF, vérification des faits extraits, modération).

---

## 🎬 Déroulé Pas à Pas

### Étape 1 : Découverte & Fil de Reels (Profil Investisseur)
1. Ouvrez **http://localhost:5173**.
2. Remarquez dans le bandeau supérieur que vous êtes connecté en tant que **Karim Tazi** (Investisseur business angel MRE basé à Paris).
3. Cliquez sur **« Pitchs Reels »** dans la barre de navigation.
4. Le lecteur vertical 9:16 présente le pitch de **SmartDrop** (Fès-Meknès).
   - *Activez le son* avec l'icône de volume ou cliquez sur l'icône document pour faire apparaître la transcription textuelle.
   - Cliquez sur « Suivant » pour voir le Reel d'**Argania Bio** (Souss-Massa) afin de montrer la diversité régionale.
5. Revenez sur SmartDrop et cliquez sur le bouton vert **« Voir le projet »**.

---

### Étape 2 : Catalogue & Filtres Territoriaux
1. Montrez les filtres en haut :
   - Sélectionnez la Région **« Fès-Meknès »** et le Secteur **« AgriTech »**.
   - Le catalogue affine instantanément et met en avant **SmartDrop** avec son montant : **800 000 DH**.
2. Cliquez sur **« Consulter la fiche »**.

---

### Étape 3 : Fiche Projet & Assistant IA avec Citations (Cœur de l'Évaluation)
1. Présentez la fiche : localisation dans le bassin du Saïss, résumé exécutif, équipe fondatrice (profil MRE) et Reel intégré.
2. Portez l'attention sur la colonne de droite : **« Assistant Documentaire IA »**.
3. **Question 1 (Montant recherché)** :
   - Cliquez sur le bouton suggéré : *« Quel montant SmartDrop recherche-t-il ? »*
   - L'assistant répond : *« SmartDrop recherche 800 000 DH... »*
   - **Mettez en valeur la citation encadrée** : `📄 Business Plan SmartDrop.pdf — Page 3`.
4. **Question 2 (Technologie & Économie d'eau)** :
   - Cliquez sur : *« Quelle est la technologie d'irrigation et le gain en eau ? »*
   - L'assistant cite la station solaire, les capteurs et l'économie de 40% en citant la `Page 2`.
5. **Question 3 (Test d'absence d'information — Point clé de rigueur)** :
   - Cliquez sur : *« Quels sont les brevets déposés par SmartDrop en Asie et au Japon ? »*
   - L'assistant indique clairement : **« Cette information est absente des documents disponibles de ce projet. »** (Démontre qu'il n'y a aucune hallucination).
6. **Démonstration de sécurité (Investisseur non habilité)** :
   - Dans le menu supérieur, basculez sur **Mehdi Alami** (Investisseur En Attente).
   - Tentez de poser une question : l'accès est bloqué avec un avertissement de conformité KYC.

---

### Étape 4 : Demande de Mise en Relation (Fin du Parcours Investisseur)
1. Repassez sur **Karim Tazi**.
2. Cliquez sur le bouton **« Demander une mise en relation »**.
3. Le formulaire s'ouvre avec un message pré-rempli.
4. Cliquez sur **« Envoyer la demande »**.
   - Si une demande est déjà en cours, l'application bloque le doublon et affiche le message explicatif.
   - La confirmation s'affiche.

---

### Étape 5 : Côté Porteur de Projet & Administrateur
1. Dans le sélecteur, choisissez **Amine El Fassi** (Porteur de projet).
2. Cliquez sur **« Mon Espace Porteur »** :
   - Montrez la demande de contact reçue avec le badge MRE et cliquez sur **« Accepter »**.
   - Montrez la section **« Mes Projets »** et le bouton **« Revoir la fiche IA »** qui permet de vérifier les faits extraits et les pages sources.
3. Dans le sélecteur, choisissez **Sofia Benjelloun** (Administrateur) :
   - Montrez l'**Espace Admin** : validation des dossiers, modération des Reels, habilitation KYC des investisseurs et journal d'audit.

---

## 🎯 Points Forts à Rappeler au Jury

- ✅ **MVP 100% exécutable en local sur Windows** sans dépendance externe obligatoire.
- ✅ **Respect strict des normes d'investissement** : pas de faux chiffres, montants en DH, citations de pages réelles.
- ✅ **Architecture sécurisée côté serveur** : RBAC complet, protection anti-doublon et isolation des documents confidentiels.
- ✅ **Prise en compte prioritaire des MRE** : badges distinctifs, pitchs vidéo pour fluidifier la prise de contact à distance.
