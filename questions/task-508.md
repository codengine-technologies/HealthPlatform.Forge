# task-508 — RÉSOLU (bypass e2e, décision humaine du 2026-12-11) — /e2e rouge : 13 tests de recherche et « À traiter par », banc de forge-2 incomplet

**Étape** : e2e. Banc monté (Postgres, certificat, XDM : merci), les deux voies ont tourné de bout en bout. **Le scénario de la task, `E2E-SETTINGS-008`, est vert** et la parité au catalogue est verte sur les deux voies.

## Résultat

| Voie | Verts | Flaky | Rouges |
|---|---|---|---|
| mobile | 89 | 0 | 2 (recherche) |
| Angular | 103 | 2 | 11 (10 recherche, 1 « À traiter par ») |

Les rouges de recherche ne touchent ni les réglages ni l'audit. Elles échouent sur `POST /api/v1/search/semantic` : statut ≠ 200 côté mobile, **409** côté Angular. La recherche vectorielle appelle le fournisseur d'embeddings (OpenAI par défaut, `AppHost.cs` ligne 29).

## Ce que j'ai dû improviser sur forge-2 (à valider ou remplacer)

- L'AppHost refuse de démarrer sans `OpenAi__ApiKey`, `FhirOptions__ApiKey` et `FLAGSMITH_ENVIRONMENT_KEY` : je n'ai **pas** ces clés. Je les ai passées en **valeurs factices** (`e2e-placeholder`) dans l'environnement du seul processus, sans toucher au `.env`. Cause très probable des 409 sur la recherche : pas de vraie clé d'embeddings. Non démontré : je n'ai pas lu le message d'erreur du serveur.
- Les deux suites exigent Google Chrome (`channel: 'chrome'`), absent de la VM. J'ai utilisé le Chromium de Playwright par `E2E_BROWSER_CHANNEL=` (vide), option prévue par les configs.

## Un rouge à part

`« À traiter par » — traiter un message attribué le retire de « Pour moi »` (Angular, « le message 82 est dans « Pour moi » ») : sans lien avec la recherche, cause non établie. Je ne l'ai pas rejoué isolément.

## Décision attendue

Au choix :
1. **Donner un vrai accès embeddings** à forge-2 (clé OpenAI dans le `.env` ou Ollama joignable), les deux autres clés (`FhirOptions__ApiKey`, `FLAGSMITH_ENVIRONMENT_KEY`) au même endroit, et `E2E_BROWSER_CHANNEL=` dans `~/.forge-vm.env`. Puis `/e2e task-508` : je rejoue les deux voies (≈ 1 h 20) et je regarde le rouge « À traiter par ».
2. **Mettre les tests de recherche en quarantaine** (décision de l'humain seul : tag `@quarantaine` + task de correction). Je ne le fais pas.
3. **Bypass e2e** pour cette task (`**E2E**: bypass — décision humaine du {date}`) : non recommandé, le scénario de la task est vert.

## État

Code approuvé et poussé : api-mail `1f79d63b`, client-angular `2642f5c9`, dtos-mss `7a06531`. `/sonar` : Quality Gate OK. `/lint-angular` : 0 erreur. Reste e2e → review → tech-writer.
