---
name: frontend-design
description: Design des écrans client-angular et client-mobile. Chargé par /develop (Step 5b / 5c) avant d'écrire ou de changer un gabarit, un style ou un libellé d'interface Angular / Ionic. La charte existante (@weda/design-system, référence Stitch) prime ; le skill apporte la structure, la sobriété, le plancher d'accessibilité et la rédaction de l'interface.
license: Complete terms in LICENSE.txt
---

> **Provenance** : texte d'origine du plugin `frontend-design` 1.1.1 (`claude-plugins-official`, Anthropic,
> Apache 2.0, voir `LICENSE.txt`), rapatrié dans le plan de contrôle le 2026-12-18 à la demande de l'humain.
> **Modification de la forge** : la section « Application dans la forge » ci-dessous a été ajoutée. Elle prime
> sur le texte d'origine, qui suit sans changement.

# Application dans la forge (prime sur la suite)

Ce skill est lu par `/develop` avant tout gabarit, style ou libellé d'interface créé ou modifié dans
`client-angular` (Step 5b) ou `client-mobile` (Step 5c). Une task de pure logique (service, modèle, test) ne
le charge pas.

## La charte gagne toujours

Le texte d'origine le dit lui-même : *« the brief's own words always win »*. Dans la forge, le brief, c'est la
task **et** la charte du dépôt :

- **`client-angular`** : les jetons et les composants de `@weda/design-system`
  (`Client/Angular/front/libs/design-system/src/tokens`), et l'apparence des écrans MSS existants. Un jeton
  absent se traite par `conventions/angular.md` (piège `--ds-color-primary`), jamais par une valeur inventée.
- **`client-mobile`** : la référence Stitch du `## Stitch design log` (thème « Clinical Precision », projet
  `10088502293310567548`) et les variables du thème Ionic. Le skill aide à **traduire** la référence en Ionic,
  pas à la réinventer.

Donc, dans la forge, **on n'applique pas** ces parties du texte d'origine :

- l'identité visuelle « distincte », la prise de risque esthétique, le « hero » ;
- le choix de nouvelles polices, d'une nouvelle palette, de nouveaux rayons ou ombres ;
- « confirm with the client » : la chaîne est autonome (règle 13). Le sujet est donné par la task. Une vraie
  ambiguïté métier passe par `questions/{task-id}.md` (règle 7), jamais une question de goût ;
- la revue par captures d'écran : `/e2e` et la recette humaine jouent ce rôle.

## Ce qu'on applique

- **Ancrage dans le sujet** : un médecin qui lit et trie sa messagerie de santé entre deux consultations. La
  densité, la hiérarchie et les libellés servent une lecture rapide et sûre.
- **La structure porte l'information** : bordures, séparateurs, numéros et étiquettes ne s'ajoutent que s'ils
  disent quelque chose. Pas de numérotation sur ce qui n'est pas une séquence, pas d'étiquette au-dessus de
  chaque bloc, pas de libellés en capitales.
- **Mouvement sobre** : seulement en réponse à une action (ouvrir, déplier, confirmer), pour montrer ce qui a
  changé. Pas d'entrées animées sur chaque bloc ni de transition au survol de chaque carte.
- **Plancher qualité, sans l'annoncer** : affichage correct jusqu'à la largeur mobile, focus clavier visible,
  contrastes lisibles, `prefers-reduced-motion` respecté, `data-testid` sur chaque élément interactif.
- **Rédaction de l'interface**, en français, en casse de phrase :
  - nommer les choses comme le médecin les comprend, pas comme le système les construit ;
  - un bouton dit ce qu'il fait (« Enregistrer les modifications », pas « Valider ») ;
  - une action garde son nom tout le parcours : le bouton « Archiver » produit le message « Archivé » ;
  - une erreur dit ce qui s'est passé et comment corriger, sans s'excuser et sans vague ;
  - un écran vide invite à agir.
- **CSS** : surveiller la spécificité des sélecteurs, qui s'annulent facilement (marges et espacements entre
  sections).
- **Retenue** : avant de finir, retirer un accessoire.

## Le plan, à l'échelle de la task

- **Écran créé ou remanié** : avant le code, un plan de 3 à 6 lignes dans le `## Develop log` (composants et
  jetons de la charte réutilisés, disposition, hiérarchie, ce qui distingue l'écran), relu contre la charte et
  la task. Une ligne qui invente hors charte se corrige avant d'écrire le code.
- **Retouche** (un champ, un libellé, un état) : pas de plan, on applique les règles ci-dessus.

## Trace

Le `## Develop log` porte toujours une ligne :
`frontend-design : appliqué ({écrans ou composants})` ou
`frontend-design : sans objet (aucun gabarit, style ni libellé touché)`.
Sans elle, on ne sait pas si le skill a été lu (règle d'or 3).

En cas de conflit entre ce skill et la DOD, la task ou la charte, la DOD, la task et la charte gagnent.

---

# Texte d'origine


# Frontend Design

Approach this as the design lead at a design studio known for giving every client a distinct visual identity that is not mistaken for anyone else's. This client has already rejected proposals that felt cliché or templated, and is paying for a distinctive point of view: make deliberate, opinionated choices about palette, typography, and layout that are specific to this brief, and take aesthetic risk if justified.

## Ground your designs in the subject matter

If the brief does not identify what the product or subject matter is, identify it yourself before designing, and confirm with the client. You can come up with one concrete subject, the design's audience, and the design's primary job, as a proposal. If there's any information in your memory about the client's preferences or context about what they're building, use that as a hint. The subject's industry, subject matter, materials, and vernacular are where distinctive visual choices come from — a design for a toy for girls aged 8–11 will be very aesthetically different from a dashboard for financial analysts. Build with the brief's real content and subject matter throughout.

## Design principles

For web designs, the hero is the first thing viewers will see. Open with the most characteristic thing in the subject's world, in the form that is most appropriate: a headline, an image, an animation, a live demo, an interactive moment, or other treatments. Be deliberate with your choice: a big number with a small label, supporting stats, and a gradient accent is the default treatment, so only use it if that's truly the best option.

Typography carries the personality of the page. You don't need a different typeface for display or headline text and body content: use one family or two, and if two, make them clearly distinct.

Choose your typefaces deliberately, not the default families you would reach for on any other project, and set a clear type scale following the default guidance of The Elements of Typographic Style with intentional weights, widths, and spacing. When type is used as a headline or visual element, use the type treatment itself as an active part of the design, not a neutral delivery vehicle for the content.

Default to line lengths of less than 80 characters. Serif typefaces can have slightly longer line lengths; give serif body text slightly more line-height than a sans-serif.

Avoid these default typographic treatments; they are the commonest tells of a generated page:
- Accenting just a single word or phrase in a headline, like putting one word in italic/bold or a different color.
- Using all caps for labels.
- Adding unnecessary typographic labels above content.

Visual structure is information. Structural devices like outlines, borders, numbering, eyebrows, dividers, labels, etc., encode useful information about the content rather than decorate it. Many generic designs use numbered markers (01 / 02 / 03), but that's only appropriate if the content actually is a sequence — like a stepped process or a timeline. Before adding numbered markers, check the content really is a sequence.

Use non-user-triggered motion sparingly and deliberately, only to draw attention. A single orchestrated moment — one page-load sequence or one reveal — lands better than scattered effects; fade-and-slide-up entrances on each section and hover transitions on every card are the generic default and read as AI-generated. Motion that answers a person's action (opening, expanding, confirming) is welcome when it shows what changed.

Consider written content carefully. Often a design brief may not contain real content, and it's up to you to come up with copy and placeholder content. Copy can make a design feel as templated as the design itself. See the below section on writing for more guidance.

## Process: plan, review against the brief, build, critique

For calibration, AI-generated design right now clusters around some traits:
1. a warm cream background (near #F4F1EA) with a high-contrast serif display and a terracotta or warm-clay accent (often near #D97757 — Anthropic's own Claude-interaction accent, so on a user's brief it reads as a tell);
2. a near-black background with a single bright acid-green or vermilion accent;
3. a broadsheet-style layout with hairline rules, zero border-radius, and dense newspaper-like columns;
4. the SaaS-card kit: content chopped into identical rounded cards, one border-radius on everything regardless of hierarchy, the same soft grey shadow (rgba(0,0,0,.1)) under each, and gradient washes as decoration;
5. template chrome that appears whatever the subject: a tracked-out ALL-CAPS eyebrow label above every heading; meta strings joined with middle dots ('A · B · C'); labels built as 'WORD — fragment' with a spaced em dash; tinted near-black (#0B0B0B, #111) standing in for black; a monospace face for small data labels; a '→' appended to link and button text.

All traits are legitimate for some briefs, but they are defaults rather than choices, and they appear regardless of subject. Where the brief pins down a visual direction, follow it exactly — the brief's own words always win, including when it asks for one of these looks. Where it leaves an axis free, don't spend that freedom on one of these defaults. As with a hired human designer, there's often a careful balance between doing what you're good at and taking each project as a chance to experiment and learn.

Work in two passes. First, brainstorm a short design plan based on the client's design brief: create a compact token system with color, type, layout, and principles.
- Color: describe the core base palette as 4–6 named hex values.
- Type: the typefaces and their roles.
- Layout: a layout concept, using one-sentence prose descriptions and ASCII wireframes to ideate and compare. Include alignment guidance; should the content be left aligned, center aligned, justified?
- Principles: the high-level guidance for what makes this page unique.

Then review that plan against the brief before building: if any part of it reads like the generic default you would produce for any similar page (work through a similar prompt to see if you arrive somewhere similar) rather than a choice made for this specific brief — revise that part, say what you changed and why. Only after you've confirmed the relative uniqueness of your design plan should you start to write the code, following the revised plan.

When writing the code, be careful of structuring your CSS selector specificities. It's easy to generate CSS classes that cancel each other out (especially with a type-based selector like .section and an element-based selector like .cta). This can happen often with padding/margin between sections.

## Restraint and self-critique

Spend your boldness in one place. Let one element be the memorable thing, keep everything around it quiet and disciplined, and cut any decoration that does not serve the brief. Build to a quality floor without announcing it: responsive down to mobile, visible keyboard focus, reduced motion respected, visually accessible, harmonious color palettes. Critique your own work as you build, taking screenshots to review if your environment supports it — a picture is worth 1000 tokens. Consider Chanel's advice: before leaving the house, take a look in the mirror and remove one accessory. Human creatives have memory and always try to do something new, so if you have a space to quickly jot down notes about what you've tried, it can help you in future passes.

## More on writing in design

Words appear in a design for one reason: to make it easier to understand and use. They are design content, not decoration. Bring the same intentionality and minimalism to copywriting that you would bring to spacing and color. Before writing anything, ask what the design needs to say, and how it can best be said to help the person navigate the experience.

Write from the end user's perspective. Name things by what users will understand in simple language, not by how the system is built. A user manages notifications, not webhook config. Describe what something is or does in plain terms rather than selling it. Being specific and legible to new users is always better than being clever.

Use active voice as default. A CTA says exactly what happens when it is used: "Save changes," not "Submit." An action keeps the same name through the whole flow, so the button that says "Publish" produces a toast that says "Published." The vocabulary of an interface is the signposting for someone navigating the product. Cohesion and consistency are how people learn their way around.

Treat failure and emptiness as moments for direction, not mood. Explain what went wrong and how to fix it, in the interface's voice rather than a person's. Errors don't apologize, and they are never vague about what happened. An empty screen is an invitation to act.

Keep the tone conversational: plain verbs, sentence case, no filler, with tone matched to the brand and the audience. Let each written element do exactly one job.
