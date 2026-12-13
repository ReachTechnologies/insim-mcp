# Listing copy — insim-mcp

Texts to paste into MCP directories, PyPI and registry forms. English first (directories are in English), French
below. Claims match the 53 tools of version 1.1.1; update this file when tools change.

Server name in the official MCP Registry: `io.github.ReachTechnologies/insim-mcp` (case-sensitive: it must match the
GitHub login exactly). PyPI package: `insim-mcp`. Repository: https://github.com/ReachTechnologies/insim-mcp

---

## English

### Tagline (max 80 characters)

Mobile telephony run by your AI agent, from your own Android phone and SIM

### One sentence (max 160 characters)

Your AI assistant sends and reads SMS, starts calls and runs SMS campaigns from your own Android phone and SIM, under your real number.

### Registry description (max 100 characters, used in `server.json`)

Send and read SMS, start calls and run SMS campaigns from your own Android phone and SIM card.

### Short paragraph

inSIM makes your own Android phone and SIM card the telephony back end of your AI assistant. The assistant sends
and reads SMS, starts calls and runs SMS campaigns from your phone, with no gateway and no new number: recipients
see your usual number and can reply or call you back. It also follows delivery, link clicks and replies, and
manages your contacts, lists and templates.

### Features

**SMS**
- Read incoming and outgoing SMS, filtered by direction, number or date, and the full conversation with a number
- Send an SMS now or at a set time, or a batch to several recipients *(premium)*
- Send a saved template with per-recipient variables (first name, custom fields) *(premium)*
- Check the delivery status of sent messages

**Campaigns**
- Create an SMS campaign on a contact list, a set of contacts or phone numbers, then launch it from your phone *(premium)*
- Cancel a campaign that has not started
- Per-recipient results: delivered or not, link clicks, replies with their text, opt-outs (STOP), with filters such as "clicked but did not reply" *(premium)*

**Calls**
- Call log filtered by type (incoming, outgoing, missed, voicemail), number, date or qualification
- Click-to-call: your phone dials the number, you take the call *(premium)*
- Qualify a call with a category and notes; manage the categories; qualification statistics *(statistics: premium)*
- Call campaigns on a contact list: who was called, who called back, who got or sent an SMS *(premium)*

**Contacts and lists**
- Find a contact by number, or by name with typo-tolerant search
- Add or update contacts in bulk, tag them, delete them, read custom fields
- Create, rename and delete lists; add or remove contacts, or add all contacts at once
- Create, edit and delete SMS templates

**Analytics**
- Overview of SMS sent, received and delivered, calls, link clicks and contacts over a period
- Click details for tracked links *(premium)*

**Team and account**
- Account details: plan, SMS credits, phones connected to the account
- Share a contact with your team or keep it private
- Read or set webhook URLs *(premium)*

**Plans:** reading your SMS, calls, contacts, lists and templates works on the free plan. Sending SMS, click-to-call,
campaigns and detailed statistics need a premium inSIM plan.

### Example prompts

1. "Summarize the SMS I received overnight and draft a reply to each one."
2. "Text Marie Dupont that her appointment moves to Thursday at 10am. Show me the message before sending."
3. "Call back my last missed call."
4. "Qualify my last call as Interested, with the note: wants a quote by Friday."
5. "Put every contact tagged trade-show-2026 in a new list and prepare an SMS campaign inviting them to our open day. Don't launch it before I approve the text."
6. "Who clicked the link in yesterday's campaign but didn't reply? Make a list of them."
7. "How many SMS did I send and receive this month, and how many links were clicked?"
8. "Add these three people as contacts and put them in the Prospects list: ..."

### Categories and tags

- Categories: Communication, Telephony, Marketing, Sales / CRM
- Tags: sms, sms-campaigns, telephony, click-to-call, android, sim, contacts, crm, link-tracking, call-qualification

---

## Français

### Accroche (80 caractères max.)

La téléphonie mobile gérée par votre agent IA, depuis votre propre téléphone

### Une phrase (160 caractères max.)

Votre assistant IA envoie et lit vos SMS, lance vos appels et vos campagnes SMS depuis votre mobile Android et sa SIM, avec votre vrai numéro.

### Paragraphe court

Avec inSIM, votre téléphone Android et sa carte SIM deviennent la ligne de votre assistant IA. Il envoie et lit vos
SMS, lance vos appels et vos campagnes SMS depuis votre mobile, sans passerelle ni nouveau numéro : vos
destinataires voient le numéro qu'ils connaissent et peuvent vous répondre ou vous rappeler. Il suit aussi les
accusés de réception, les clics et les réponses, et tient à jour vos contacts, vos listes et vos modèles.

### Fonctions

**SMS**
- Lire les SMS reçus et envoyés, par sens, numéro ou date, et toute la conversation avec un numéro
- Envoyer un SMS tout de suite ou à l'heure voulue, ou un lot à plusieurs destinataires *(premium)*
- Envoyer un modèle enregistré, personnalisé pour chaque destinataire (prénom, champs perso) *(premium)*
- Vérifier si les messages envoyés ont bien été reçus

**Campagnes**
- Préparer une campagne SMS sur une liste, des contacts ou des numéros, puis la lancer depuis votre mobile *(premium)*
- Annuler une campagne pas encore partie
- Résultats par destinataire : reçu ou non, clics sur le lien, réponse et son texte, désinscription (STOP), avec des filtres comme « a cliqué sans répondre » *(premium)*

**Appels**
- Journal d'appels par type (entrant, sortant, manqué, messagerie), numéro, date ou qualification
- Appel en un clic : votre téléphone compose le numéro, vous prenez l'appel *(premium)*
- Qualifier un appel avec une catégorie et une note, gérer les catégories, statistiques de qualification *(statistiques : premium)*
- Campagnes d'appels sur une liste : qui a été appelé, qui a rappelé, qui a reçu ou envoyé un SMS *(premium)*

**Contacts et listes**
- Retrouver un contact par son numéro, ou par son nom même mal orthographié
- Ajouter ou mettre à jour des contacts en masse, les étiqueter, les supprimer, lire les champs perso
- Créer, renommer et supprimer des listes ; y ajouter ou en retirer des contacts, ou y mettre tous les contacts d'un coup
- Créer, modifier et supprimer des modèles de SMS

**Statistiques**
- Vue d'ensemble sur une période : SMS envoyés, reçus et remis, appels, clics, contacts
- Détail des clics sur les liens suivis *(premium)*

**Équipe et compte**
- Infos du compte : offre, crédits SMS, téléphones connectés au compte
- Partager un contact avec l'équipe ou le garder privé
- Lire ou régler les URL de webhooks *(premium)*

**Offres :** la lecture des SMS, appels, contacts, listes et modèles fonctionne avec l'offre gratuite. L'envoi de
SMS, l'appel en un clic, les campagnes et les statistiques détaillées demandent une offre premium inSIM.

### Exemples de demandes

1. « Résume-moi les SMS reçus cette nuit et propose une réponse pour chacun. »
2. « Envoie un SMS à Marie Dupont pour lui dire que son rendez-vous passe à jeudi 10 h. Montre-moi le message avant de l'envoyer. »
3. « Rappelle mon dernier appel manqué. »
4. « Qualifie mon dernier appel en Intéressé, avec la note : veut un devis avant vendredi. »
5. « Mets tous les contacts étiquetés salon-2026 dans une nouvelle liste et prépare une campagne SMS pour les inviter à nos portes ouvertes. Ne la lance pas avant que j'aie validé le texte. »
6. « Qui a cliqué sur le lien de la campagne d'hier sans répondre ? Fais-en une liste. »
7. « Combien de SMS ai-je envoyés et reçus ce mois-ci, et combien de clics sur les liens ? »
8. « Ajoute ces trois personnes à mes contacts et mets-les dans la liste Prospects : ... »

### Catégories et mots-clés

- Catégories : Communication, Téléphonie, Marketing, Ventes / CRM
- Mots-clés : sms, campagnes sms, téléphonie, appel en un clic, android, sim, contacts, crm, suivi des clics, qualification d'appels

---

## Required configuration / Configuration requise

| Variable | Required | Value |
|----------|----------|-------|
| `INSIM_LOGIN` | yes | E-mail address of the inSIM account |
| `INSIM_ACCESS_KEY` | yes, secret | Access key. inSIM web app (https://www.insim.app): **Settings > Integrations > API key** (FR: **Paramètres > Intégrations > Clé API**) |
| `INSIM_BASE_URL` | no | API base URL, default `https://www.insim.app`; must start with `https://` |

Also needed: an inSIM account and the **Ardary inSIM** app on an Android phone signed in to it
(https://play.google.com/store/apps/details?id=com.wstechnologies.ardarysolo), plus `uv` or Python 3.10+.

```json
{
  "mcpServers": {
    "insim": {
      "command": "uvx",
      "args": ["insim-mcp"],
      "env": {
        "INSIM_LOGIN": "your@email.com",
        "INSIM_ACCESS_KEY": "your-access-key"
      }
    }
  }
}
```

---

## Ready-to-paste entries

**punkpeye/awesome-mcp-servers**, section "💬 Communication", in alphabetical order (the Glama badge only renders
once Glama has listed the server; the PR must mention the Glama listing backlink):

```markdown
- [ReachTechnologies/insim-mcp](https://github.com/ReachTechnologies/insim-mcp) [![ReachTechnologies/insim-mcp MCP server](https://glama.ai/mcp/servers/ReachTechnologies/insim-mcp/badges/score.svg)](https://glama.ai/mcp/servers/ReachTechnologies/insim-mcp) 🎖️ 🐍 ☁️ 🍎 🪟 🐧 - SMS, calls and SMS campaigns from your own Android phone and SIM via inSIM: read and send SMS, click-to-call, campaign results per recipient (delivery, clicks, replies), contacts, lists, templates and call qualification.
```

**Glama and mcpservers.org forms:** name `inSIM`, short description = the English one-sentence description above,
category Communication, repository `https://github.com/ReachTechnologies/insim-mcp`, official MCP Registry name
`io.github.ReachTechnologies/insim-mcp`, remote connections: no.
