"""Impact d'une task sur les consommateurs du contrat d'api-mail : api-mcp, client-mobile, client-angular.

Aucun de ces trois consommateurs ne dépend d'un paquet NuGet d'api-mail ou de dtos-mss :
- api-mcp lit api-mail en HTTP par des contrats locaux minimaux (records C#) ;
- client-mobile et client-angular recopient à la main les contrats dans leurs modèles TypeScript.
Un changement d'api-mail ou de dtos-mss ne les casse donc pas à la compilation. Il peut pourtant leur
faire perdre un champ, une route, une valeur d'énumération ou un code d'erreur : l'écran affiche alors un
vide, sans rouge. Cet outil déduit la surface lue **du code de chaque consommateur**, puis la compare à ce
que la branche courante change dans api-mail et dtos-mss, par rapport à origin/develop.

    python Tools/contracts/contract_impact.py check                         # verdict par consommateur
    python Tools/contracts/contract_impact.py surface --consumer client-mobile

Codes de sortie de check : 0 aucun consommateur touché ; 1 au moins un impact (raisons listées) ;
2 erreur d'outil (surface introuvable sur origin/develop : un analyseur ou une déclaration est périmé,
jamais un feu vert silencieux).

Tests : python -m unittest Tools/contracts/test_contract_impact.py Tools/contracts/test_mcp_impact.py
"""
from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[2]
BASE = 'origin/develop'
BACKSLASH = chr(92)

REPOS = {'api-mail': Path('Api/Mail'), 'dtos-mss': Path('Dtos')}

# Toute modification d'une ligne qui porte l'un de ces jetons change la forme du JSON lu par TOUS les
# consommateurs.
JSON_SHAPE_TOKENS = ('PropertyNamingPolicy', 'JsonStringEnumConverter', 'DefaultIgnoreCondition', 'JsonNamingPolicy')


@dataclass
class Surface:
    fields: dict[str, set[str]]                 # classe dtos-mss -> champs lus (minuscules)
    routes: set[tuple[str, str]]                # (verbe, gabarit normalisé) ; verbe « * » s'il n'est pas lisible
    error_codes: set[str] = field(default_factory=set)
    enums: tuple[str, ...] = ()                 # énumérations décodées par rang
    sent_tokens: tuple[str, ...] = ()
    readers: dict[str, str] = field(default_factory=dict)   # classe -> fichier du consommateur qui la lit
    local_models: dict[str, str] = field(default_factory=dict)  # modèle de vue local -> fichier
    outside_dtos: dict[str, str] = field(default_factory=dict)  # *Dto sans classe dtos-mss -> raison
    codes_must_exist: bool = True               # api-mcp : un code introuvable est une erreur d'outil


@dataclass
class Report:
    reasons: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Consumer:
    name: str
    git_mode: str                               # « pushable » (affiché par `surface` ; client-angular l'est depuis le 2026-12-10)
    derive: Callable[[Path], Surface]
    source: Path                                # dossier dont la présence est exigée


# --- Lecture d'api-mcp -------------------------------------------------------------------------

MCP_API_MAIL = Path('Api/Mcp/src/HealthPlatform.Api.Mcp/ApiMail')

# Chaque contrat local d'api-mcp et la classe de dtos-mss qu'il lit. Un contrat absent de cette
# table fait échouer l'outil : un nouveau contrat dans api-mcp doit y être déclaré.
RECORD_TO_DTO = {
    'ApiMailbox': 'MailboxDto',
    'ApiFolder': 'FolderDto',
    'ApiAddress': 'MailAddressDto',
    'ApiMailHeader': 'MailDto',
    'ApiSearchRequest': 'SearchRequestDto',
    'ApiSearchResponse': 'SearchResponseDto',
    'ApiSearchHit': 'SearchHitDto',
    # task-479 — read_message : la liste des pièces jointes (sans leur contenu) et le contenu par la route de l'assistant.
    'ApiAttachment': 'AttachmentDto',
    'ApiMailContent': 'MailContentDto',
    # task-510 — les filtres de la recherche (SearchRequestDto.Filters) et la page « À traiter ».
    'ApiSearchFilters': 'SearchFilterDto',
    'ApiFieldFilters': 'SearchFilterFieldDto',
    'ApiStatusFilters': 'SearchFilterStatusDto',
    'ApiDateFilters': 'SearchFilterDateDto',
    'ApiContentFilters': 'SearchFilterContentTypeDto',
    'ApiUidPage': 'PagedResultDto',
    # task-511 — get_thread (le fil) et get_mailbox_overview (les compteurs de travail).
    'ApiMailThread': 'MailThreadInfoDto',
    'ApiThreadItem': 'MailThreadItemDto',
    'ApiWorkCounters': 'DashboardWorkCountersDto',
    'ApiWorkCounter': 'WorkCounterDto',
    'ApiBiologyWorkCounter': 'BiologyWorkCounterDto',
    # task-512 — search_directory et search_contacts : l'annuaire, sa nomenclature des spécialités, les contacts.
    'ApiPractitioner': 'PractitionerDto',
    # Les critères envoyés en paramètres de requête ([FromQuery]) : un champ retiré du DTO prive api-mcp d'un critère.
    'ApiPractitionerSearchQuery': 'PractitionerSearchQueryDto',
    'ApiReferenceCode': 'ReferenceCodeDto',
    'ApiContact': 'ContactDto',
    # task-513 — create_draft, update_draft, get_draft, list_drafts, send_draft : le brouillon écrit et lu, et la
    # signature par défaut ajoutée au texte.
    'ApiSaveDraft': 'SaveDraftDto',
    'ApiDraft': 'DraftDto',
    'ApiSignature': 'MailSignatureDto',
    # task-514 — reply_to_message et forward_message : le brouillon écrit, ses pièces jointes par référence, la réponse.
    'ApiDraftAttachment': 'AttachmentDto',
    'ApiDraftResult': 'DraftResultDto',
    # task-515 — delete_messages et restore_messages : l'action groupée, sa requête et son résultat.
    'ApiBulkMailActionRequest': 'BulkMailActionRequestDto',
    'ApiMailKey': 'MailKeyDto',
    'ApiBulkMailActionResult': 'BulkMailActionResultDto',
    'ApiBulkMailActionFailure': 'BulkMailActionFailureDto',
    # task-517 — mark_messages : le résultat de « traité » en groupe, et l'état de traitement lu dans l'en-tête.
    'ApiMailHandlingBulkResult': 'MailHandlingBulkResultDto',
    'ApiMailHandling': 'MailHandlingDto',
    # task-518 — list_tags, list_messages_by_tag, tag_messages : l'étiquette (aussi lue sur chaque en-tête), la page des
    # messages d'une étiquette, et la demande d'ajout, déclarée dans MailController et non dans dtos-mss (missing_from_base
    # cherche aussi dans les contrôleurs).
    'ApiTag': 'TagDto',
    'ApiMailPage': 'PagedResultDto',
    'ApiAddTagRequest': 'AddTagRequest',
    # task-488 — reply_to_message : la citation d'une réponse, découpée par api-mail (texte propre ou message entier).
    'ApiReplyQuote': 'ReplyQuoteDto',
}

# Énumérations qu'api-mcp décode par leur rang (api-mail les sérialise en nombres).
ENUMS_BY_RANK = ('FolderType', 'FolderSource', 'ContactType',
                 # task-515 — l'action groupée, envoyée par sa valeur explicite (Move 5, Trash 6).
                 'BulkMailActionType',
                 # task-513 — DraftStatusDto : update_draft refuse un brouillon au rang 1 (Sending, en cours d'envoi).
                 'DraftStatusDto')

# Routes construites par une méthode d'ApiMailRoutes déjà mergée sur develop : la méthode doit exister, sinon cette
# déclaration est périmée (code 2). Une route qu'ajoute une task EN COURS va dans BUILT_ROUTES_IF_PRESENT tant que sa
# PR api-mcp n'est pas mergée : les autres couloirs lisent un api-mcp qui n'a pas encore la méthode, et une entrée ici
# y ferait échouer l'outil (task-510 et task-511, 2026-12-11). Elle remonte ici au merge.
BUILT_ROUTES = {
    'Folder': ('GET', 'api/v1/mail/folders/{}'),
    'Headers': ('GET', 'api/v1/mail/folders/{}/emails/{}'),
    # task-479 — le contenu d'un message, par la route d'api-mail réservée à l'assistant IA.
    'AssistantContent': ('GET', 'api/v1/assistant/folders/{}/emails/{}/content'),
}

# task-511 — routes construites par une méthode qu'un api-mcp d'avant la task n'a pas encore (branche d'un autre
# couloir) : lues si la méthode existe, comme MCP_GET_CONSTANTS. Le fil d'un message, par son Message-ID.
BUILT_ROUTES_IF_PRESENT = {
    'Thread': ('GET', 'api/v1/mail/thread/{}'),
    # task-510 — la page des UID « À traiter », la route de la vue « À traiter » de l'application.
    'ToHandlePage': ('GET', 'api/v1/mail/folders/{}/emails/to-handle/page'),
    # task-488 — la citation d'une réponse (texte propre du message), lue par reply_to_message.
    'ReplyQuote': ('GET', 'api/v1/mail/{}/reply-quote'),
}

# task-513 — les routes d'écriture des brouillons, lues si la méthode ou la constante existe (même règle que
# BUILT_ROUTES_IF_PRESENT, mais plusieurs verbes par route). Elles remontent dans BUILT_ROUTES au merge de task-513.
DRAFT_ROUTES_IF_PRESENT = {
    'Drafts': (('GET', 'api/v1/mail/drafts'), ('POST', 'api/v1/mail/drafts')),
    'Draft': (('GET', 'api/v1/mail/drafts/{}'), ('PUT', 'api/v1/mail/drafts/{}'), ('DELETE', 'api/v1/mail/drafts/{}')),
    'DraftSend': (('POST', 'api/v1/mail/drafts/{}/send'),),
    'DefaultSignature': (('GET', 'api/v1/signature/default'),),
    # task-517 — mark_messages : « traité » en groupe et « remettre à traiter », un message à la fois (les drapeaux passent
    # par l'action groupée, MCP_POST_CONSTANTS). Elles remontent dans BUILT_ROUTES au merge de task-517.
    'BulkStatus': (('PUT', 'api/v1/mail/folders/{}/emails/bulk/status/handled'),),
    'MessageStatus': (('PUT', 'api/v1/mail/folders/{}/emails/{}/status/to-handle'),),
    # task-518 — tag_messages : poser une étiquette sur un message, la retirer par son code. Elles remontent dans BUILT_ROUTES
    # au merge de task-518.
    'MessageTags': (('POST', 'api/v1/mail/folders/{}/emails/{}/tags'),),
    'MessageTag': (('DELETE', 'api/v1/mail/folders/{}/emails/{}/tags/{}'),),
}

# task-512 — les routes de lecture qu'ApiMailRoutes déclare en constante : la disparition de l'une est un impact.
MCP_GET_CONSTANTS = ('DirectorySearch', 'DirectorySpecialties', 'ContactSearch',
                     # task-511 — les compteurs de travail, lus par get_mailbox_overview.
                     'WorkCounters',
                     # task-518 — les étiquettes de la boîte et la page des messages d'une étiquette.
                     'Tags', 'TagEmails')

# Les routes d'écriture qu'ApiMailRoutes déclare en constante (lues si la constante existe) : task-514,
# l'enregistrement d'un brouillon ; task-515, l'action groupée de delete_messages et restore_messages.
MCP_POST_CONSTANTS = ('Drafts', 'BulkActions')

# task-512 — ce qu'api-mcp lit ou envoie hors des DTO : l'en-tête d'issue de la recherche dans l'annuaire
# (DirectorySearchHeaders.Outcome) et le paramètre q de la recherche de contacts. Retiré, une panne partielle passerait
# pour « aucun résultat », ou la recherche de contacts ne recevrait plus ses termes.
# L'émission de l'en-tête est surveillée à part : la constante peut survivre (CORS) alors que l'en-tête n'est plus posé.
MCP_READ_TOKENS = ('X-Directory-Search-Outcome', 'Response.Headers[DirectorySearchHeaders.Outcome]', '[FromQuery] string q,')

# Ce qu'api-mcp envoie à api-mail : la disparition de l'un de ces jetons le prive d'un réglage.
SENT_TOKENS = ('Client-Email', 'Client-Session-Id', 'X-Correlation-Id', 'proxy_session_id', 'includeThreadCounts',
               'X-Assistant-Channel-Key')


def split_top_level(text: str) -> list[str]:
    parts, depth, current = [], 0, []
    for ch in text:
        if ch in '<([':
            depth += 1
        elif ch in '>)]':
            depth -= 1
        if ch == ',' and depth == 0:
            parts.append(''.join(current))
            current = []
        else:
            current.append(ch)
    if ''.join(current).strip():
        parts.append(''.join(current))
    return parts


def parse_records(source: str) -> dict[str, list[str]]:
    """Les records positionnels du fichier, avec le nom de leurs paramètres."""
    records = {}
    for match in re.finditer(r'record\s+(\w+)\s*\((.*?)\);', source, re.S):
        names = []
        for part in split_top_level(match.group(2)):
            declaration = part.split('=')[0].strip()
            if declaration:
                names.append(declaration.split()[-1])
        records[match.group(1)] = names
    return records


def parse_string_constants(source: str, owner: str) -> dict[str, str]:
    """Les constantes chaîne d'une classe statique."""
    block = re.search(r'class\s+' + owner + r'\b.*?\{(.*?)\n\}', source, re.S)
    if not block:
        return {}
    return dict(re.findall(r'const\s+string\s+(\w+)\s*=\s*"([^"]*)"', block.group(1)))


def normalize_route(route: str) -> str:
    route = route.split('?')[0].strip('/').lower()
    route = re.sub(r'\{[^}]*\}', '{}', route)
    return route.replace('api/v{}', 'api/v1')


def derive_mcp_surface(root: Path = ROOT) -> Surface:
    contracts = (root / MCP_API_MAIL / 'ApiMailContracts.cs').read_text(encoding='utf-8')
    routes_source = (root / MCP_API_MAIL / 'ApiMailRoutes.cs').read_text(encoding='utf-8')

    fields: dict[str, set[str]] = {}
    for record, params in parse_records(contracts).items():
        if record not in RECORD_TO_DTO:
            raise LookupError(f'contrat api-mcp « {record} » sans classe dtos-mss déclarée dans RECORD_TO_DTO')
        fields.setdefault(RECORD_TO_DTO[record], set()).update(p.lower() for p in params)

    constants = parse_string_constants(routes_source, 'ApiMailRoutes')
    routes = {('GET', normalize_route(constants['Mailboxes'])),
              ('GET', normalize_route(constants['Folders'])),
              ('POST', normalize_route(constants['Search']))}
    # task-512 — l'annuaire et les contacts, lus par search_directory et search_contacts.
    # Une constante absente (api-mcp d'avant task-512, sur un autre couloir) n'est pas lue : ce n'est pas un retrait
    # d'api-mail, c'est un api-mcp qui n'appelle pas encore la route.
    routes |= {('GET', normalize_route(constants[name])) for name in MCP_GET_CONSTANTS if name in constants}
    routes |= {('POST', normalize_route(constants[name])) for name in MCP_POST_CONSTANTS if name in constants}
    for method, (verb, template) in BUILT_ROUTES.items():
        if not re.search(r'static\s+string\s+' + method + r'\s*\(', routes_source):
            raise LookupError(f'ApiMailRoutes.{method}() introuvable : BUILT_ROUTES est périmé')
        routes.add((verb, template))
    routes |= {route for method, route in BUILT_ROUTES_IF_PRESENT.items()
               if re.search(r'static\s+string\s+' + method + r'\s*\(', routes_source)}
    for name, verbs in DRAFT_ROUTES_IF_PRESENT.items():
        if name in constants or re.search(r'static\s+string\s+' + name + r'\s*\(', routes_source):
            routes.update(verbs)

    codes = set(parse_string_constants(contracts, 'ApiMailErrorCodes').values())
    return Surface(fields=fields, routes=routes, error_codes=codes, enums=ENUMS_BY_RANK,
                   sent_tokens=SENT_TOKENS + MCP_READ_TOKENS, readers={dto: 'api-mcp' for dto in fields})


# --- Lecture des clients TypeScript -------------------------------------------------------------

# Modèles client dont le nom diffère de leur classe dtos-mss. Un modèle en *Dto qui n'est ni ici, ni le
# nom d'une classe de dtos-mss, ni dans CLIENT_OUTSIDE_DTOS fait échouer l'outil (code 2) : son contrat
# a été renommé ou supprimé, et l'oublier serait un feu vert silencieux.
CLIENT_ALIASES = {
    'Mailbox': 'MailboxDto',
    'DirectoryMailbox': 'DirectoryMailboxDto',
    'DirectorySearchQuery': 'PractitionerSearchQueryDto',
    'ContactSearchFilter': 'ContactSearchFilterDto',
    'SignatureDto': 'MailSignatureDto',
    'CreateSignatureDto': 'CreateMailSignatureDto',
    'UpdateSignatureDto': 'UpdateMailSignatureDto',
    'SseActionDto': 'AiActionDto',
    'SseDataDto': 'AiStreamEventDto',
    'OutgoingMailDto': 'MailDto',
    'AuditTraceDto': 'MssAuditTraceDto',
    'DetectPlaceholdersResponse': 'DetectPlaceholdersResponseDto',
    'ImproveTextResponse': 'ImproveTextResponseDto',
    'GenerateTemplateResponse': 'GenerateTemplateResponseDto',
    'MssProbeErrorResponse': 'MssImapTestErrorResponse',
}

# Modèles client en *Dto qu'aucune classe de dtos-mss ne décrit (relevé du 2026-11-20). Ils restent hors
# surface, listés à part par « surface ».
CLIENT_OUTSIDE_DTOS = {
    'SendMailResultDto': 'réponse de l\'envoi, sans classe dans dtos-mss ni api-mail',
    'PendingEmailSendResultDto': 'réponse de l\'envoi d\'un message en attente, sans classe dans dtos-mss ni api-mail',
    'ConfirmPendingEmailResultDto': 'réponse de l\'envoi d\'un message en attente, sans classe dans dtos-mss ni api-mail',
    'SpecialtyDto': 'référentiel de l\'Annuaire Santé relayé tel quel, sans classe dans dtos-mss ni api-mail',
}

CLIENT_MOBILE_MODELS = Path('Client/Mobile/src/app/core/models')
CLIENT_MOBILE_SOURCES = Path('Client/Mobile/src')
CLIENT_ANGULAR_MODELS = Path('Client/Angular/front/libs/mss/src/core/models')
CLIENT_ANGULAR_SOURCES = Path('Client/Angular/front/libs/mss/src')

HTTP_CALL = re.compile(r'\.(get|post|put|delete|patch)\s*(?:<[^()]*?>)?\s*\(\s*$', re.I)
ERROR_CODE = re.compile(r'^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+$')


def ts_literals(src: str) -> list[tuple[int, str]]:
    """Les chaînes et gabarits d'un fichier TypeScript : (position, texte). Les commentaires sont sautés,
    et un gabarit garde ses ${…} tels quels. Un vrai lexeur plutôt qu'une expression régulière : un accent
    grave fermant pris pour une ouverture fait déborder le motif d'un littéral au suivant."""
    out: list[tuple[int, str]] = []
    n = len(src)

    def template(i: int) -> int:
        while i < n:
            c = src[i]
            if c == BACKSLASH:
                i += 2
                continue
            if c == '`':
                return i + 1
            if c == '$' and i + 1 < n and src[i + 1] == '{':
                i = code(i + 2, '}')
                continue
            i += 1
        return n

    def code(i: int, stop: str | None) -> int:
        depth = 0
        while i < n:
            c = src[i]
            if src.startswith('//', i):
                j = src.find('\n', i)
                i = n if j < 0 else j
                continue
            if src.startswith('/*', i):
                j = src.find('*/', i)
                i = n if j < 0 else j + 2
                continue
            if c in '\'"':
                j = i + 1
                while j < n and src[j] != c and src[j] != '\n':
                    j += 2 if src[j] == BACKSLASH else 1
                out.append((i, src[i + 1:j]))
                i = j + 1
                continue
            if c == '`':
                j = template(i + 1)
                out.append((i, src[i + 1:j - 1]))
                i = j
                continue
            if c == '{':
                depth += 1
            elif c == '}':
                if depth == 0 and stop == '}':
                    return i + 1
                depth -= 1
            i += 1
        return n

    code(0, None)
    return out


def client_route(literal: str) -> str:
    """Le gabarit normalisé d'une URL client : `${base}/api/v1/mail/folders/${f}${query}` -> api/v1/mail/folders/{}."""
    route = literal[literal.index('/api/v1/') + 1:]
    route = re.sub(r'/\$\{[^}]*\}', '/{}', route)
    route = re.sub(r'\$\{[^}]*\}', '', route)
    return normalize_route(route)


def ts_sources(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob('*.ts') if not p.name.endswith('.spec.ts'))


def strip_ts_comments(source: str) -> str:
    source = re.sub(r'/\*.*?\*/', '', source, flags=re.S)
    return re.sub(r'(?m)^\s*//.*$', '', source)


def block_after(source: str, start: int) -> str:
    """Le corps entre l'accolade ouvrante à l'indice start et sa fermante."""
    depth = 0
    for j in range(start, len(source)):
        if source[j] == '{':
            depth += 1
        elif source[j] == '}':
            depth -= 1
            if depth == 0:
                return source[start + 1:j]
    return source[start + 1:]


def top_level_fields(body: str) -> set[str]:
    """Les champs de premier niveau d'un corps d'interface ou de type objet (minuscules)."""
    fields, depth = set(), 0
    for line in body.splitlines():
        if depth == 0:
            match = re.match(r"\s*(?:readonly\s+)?['\"]?(\w+)['\"]?\??\s*:", line)
            if match:
                fields.add(match.group(1).lower())
        depth += sum(line.count(c) for c in '{([') - sum(line.count(c) for c in '})]')
    return fields


def ts_models(root: Path, folder: Path) -> tuple[dict[str, tuple[set[str], str]], dict[str, str]]:
    """(modèles à corps : nom -> (champs, fichier), déclarations nommées : nom -> fichier), chemins
    relatifs à la racine de l'espace de travail."""
    models: dict[str, tuple[set[str], str]] = {}
    declared: dict[str, str] = {}
    for path in ts_sources(root / folder):
        source = strip_ts_comments(path.read_text(encoding='utf-8'))
        relative = path.relative_to(root).as_posix()
        for match in re.finditer(r'export\s+(?:const\s+)?(?:interface|type|enum|const)\s+(\w+)', source):
            declared.setdefault(match.group(1), relative)
        for match in re.finditer(r'export\s+interface\s+(\w+)[^{]*\{|export\s+type\s+(\w+)(?:<[^=]*>)?\s*=\s*\{', source):
            name = match.group(1) or match.group(2)
            models[name] = (top_level_fields(block_after(source, match.end() - 1)), relative)
    return models, declared


def client_surface(root: Path, models_folder: Path, sources_folder: Path, dto_classes: set[str],
                   dto_enums: set[str]) -> Surface:
    if not (root / models_folder).is_dir():
        raise LookupError(f'dossier de modèles introuvable : {models_folder}')
    models, declared = ts_models(root, models_folder)

    fields: dict[str, set[str]] = {}
    readers: dict[str, str] = {}
    local: dict[str, str] = {}
    outside: dict[str, str] = {}
    for name, (read, reader) in sorted(models.items()):
        if name in CLIENT_OUTSIDE_DTOS:
            outside[name] = CLIENT_OUTSIDE_DTOS[name]
            continue
        dto = CLIENT_ALIASES.get(name) or (name if name.endswith('Dto') or name in dto_classes else None)
        if dto is None:
            local[name] = reader
            continue
        fields.setdefault(dto, set()).update(read)
        readers.setdefault(dto, reader)

    enums = tuple(sorted(name for name in declared if name in dto_enums))

    routes: set[tuple[str, str]] = set()
    codes: set[str] = set()
    for path in ts_sources(root / sources_folder):
        source = path.read_text(encoding='utf-8')
        for position, text in ts_literals(source):
            if ERROR_CODE.match(text):
                codes.add(text)
            if '/api/v1/' not in text:
                continue
            call = HTTP_CALL.search(source[max(0, position - 200):position])
            routes.add((call.group(1).upper() if call else '*', client_route(text)))

    return Surface(fields=fields, routes=routes, error_codes=codes, enums=enums, readers=readers,
                   local_models=local, outside_dtos=outside, codes_must_exist=False)


# --- Lecture d'api-mail et de dtos-mss --------------------------------------------------------

def strip_cs_comments(source: str) -> str:
    """Retire les blocs /* */ et les lignes de commentaire. Une documentation XML qui écrit « record » ou
    « class » (« …record or filter on the patient… ») était lue comme une déclaration : la classe était
    coupée en deux, et ses champs suivants disparaissaient de l'analyse."""
    source = re.sub(r'/\*.*?\*/', '', source, flags=re.S)
    return re.sub(r'(?m)^\s*//.*$', '', source)


def positional_parameters(body: str) -> dict[str, str]:
    """Les paramètres d'un record positionnel (`record X(int A, string? B = null)`), en {champ JSON : type}."""
    opening = re.match(r'\s*(?:<[^>]*>)?\s*\(', body)
    if not opening:
        return {}
    depth, start = 0, opening.end() - 1
    for j in range(start, len(body)):
        depth += {'(': 1, ')': -1}.get(body[j], 0)
        if depth == 0:
            break
    members = {}
    for part in split_top_level(body[start + 1:j]):
        json = re.search(r'JsonPropertyName\("([^"]+)"\)', part)
        declaration = re.sub(r'\[[^\]]*\]', '', part).split('=')[0].split()
        if len(declaration) >= 2:
            members[(json.group(1) if json else declaration[-1]).lower()] = ''.join(declaration[:-1])
    return members


def class_members(source: str) -> dict[str, dict[str, str]]:
    """Classe -> {champ JSON (minuscules) -> type}, pour les classes et records d'un fichier C#."""
    source = strip_cs_comments(source)
    result: dict[str, dict[str, str]] = {}
    declarations = list(re.finditer(r'\b(?:class|record)\s+(\w+)', source))
    for i, declaration in enumerate(declarations):
        end = declarations[i + 1].start() if i + 1 < len(declarations) else len(source)
        body = source[declaration.end():end]
        members = positional_parameters(body)
        for prop in re.finditer(
                r'(?:\[JsonPropertyName\("(?P<json>[^"]+)"\)\]\s*)?public\s+(?P<type>[\w<>\[\]?.,\s]+?)\s+(?P<name>\w+)\s*\{\s*get',
                body):
            name = (prop.group('json') or prop.group('name')).lower()
            members[name] = re.sub(r'\s+', '', prop.group('type'))
        result.setdefault(declaration.group(1), {}).update(members)
    return result


def enum_members(source: str) -> dict[str, dict[str, str]]:
    """Chaque énumération, membre par membre, avec la valeur qui part sur le fil (explicite, sinon la précédente + 1)."""
    source = strip_cs_comments(source)
    enums = {}
    for m in re.finditer(r'\benum\s+(\w+)\s*\{([^}]*)\}', source):
        members, previous = {}, -1
        for part in re.sub(r'//.*', '', m.group(2)).split(','):
            if not part.strip():
                continue
            name, _, explicit = (x.strip() for x in part.partition('='))
            # Une sentinelle à valeur négative explicite (« Unknown = -1 ») n'est pas un membre décodé : ignorée.
            if explicit.startswith('-'):
                continue
            name = name.split()[-1]
            try:
                previous = int(explicit, 0) if explicit else previous + 1
                members[name] = str(previous)
            except (ValueError, TypeError):
                # Une expression (« A | B ») : comparée telle quelle, et le membre suivant n'a plus de valeur sûre.
                members[name], previous = re.sub(r'\s+', '', explicit), previous
        enums[m.group(1)] = members
    return enums


def controller_routes(source: str) -> set[tuple[str, str]]:
    """Les routes (verbe, gabarit normalisé) déclarées par les contrôleurs d'un fichier."""
    routes = set()
    for cls in re.finditer(r'\[Route\("([^"]+)"\)\][^{]*?class\s+(\w+)Controller\b(.*?)(?=\[Route\(|\Z)', source, re.S):
        prefix = cls.group(1).replace('[controller]', cls.group(2))
        for action in re.finditer(r'\[Http(Get|Post|Put|Delete|Patch)(?:\("([^"]*)"\))?\]', cls.group(3)):
            action_template = action.group(2)
            # task-488 — « ~/ » : gabarit absolu d'ASP.NET, qui ignore le préfixe du contrôleur.
            if action_template and action_template.startswith('~/'):
                template = action_template[2:]
            else:
                template = prefix + ('/' + action_template if action_template else '')
            routes.add((action.group(1).upper(), normalize_route(template)))
    return routes


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, encoding='utf-8')
    if done.returncode != 0:
        raise RuntimeError(f'git {" ".join(args)} ({repo}) : {done.stderr.strip()}')
    return done.stdout


def changed_files(repo: Path) -> list[str]:
    """Fichiers .cs modifiés par rapport à origin/develop, travail en cours et fichiers non suivis compris."""
    tracked = git(repo, 'diff', '--name-only', BASE, '--', '*.cs').split()
    untracked = git(repo, 'ls-files', '--others', '--exclude-standard', '--', '*.cs').split()
    return sorted(set(tracked) | set(untracked))


def old_content(repo: Path, path: str) -> str:
    try:
        return git(repo, 'show', f'{BASE}:{path}')
    except RuntimeError:
        return ''


def new_content(repo: Path, path: str) -> str:
    file = repo / path
    return file.read_text(encoding='utf-8-sig') if file.exists() else ''


def base_sources(repo: Path, prefix: str) -> str:
    """Les sources .cs d'un dossier du dépôt, telles qu'elles sont sur origin/develop."""
    paths = [p for p in git(repo, 'ls-tree', '-r', '--name-only', BASE, '--', prefix).split() if p.endswith('.cs')]
    return chr(10).join(old_content(repo, p) for p in paths)


# --- Comparaison --------------------------------------------------------------------------------

def route_present(route: tuple[str, str], routes: set[tuple[str, str]]) -> bool:
    """Un verbe « * » (URL dont l'appel n'est pas lisible, comme un flux SSE) se contente du gabarit."""
    verb, template = route
    if verb == '*':
        return any(t == template for _, t in routes)
    return route in routes


def compare(surface: Surface, old: dict[str, str], new: dict[str, str], consumer: str = 'api-mcp') -> Report:
    """Compare l'avant et l'après des fichiers modifiés d'un dépôt ({chemin: contenu})."""
    report = Report()
    old_all, new_all = '\n'.join(old.values()), '\n'.join(new.values())

    old_members, new_members = class_members(old_all), class_members(new_all)
    for dto, read in sorted(surface.fields.items()):
        if dto not in old_members:
            continue
        reader = surface.readers.get(dto, consumer)
        for name in sorted(read):
            before, after = old_members[dto].get(name), new_members.get(dto, {}).get(name)
            if before is None:
                continue
            if after is None:
                report.reasons.append(f'{dto}.{name} disparaît (lu par {reader})')
            elif after != before:
                report.reasons.append(f'{dto}.{name} change de type : {before} -> {after} (lu par {reader})')

    old_enums, new_enums = enum_members(old_all), enum_members(new_all)
    for enum in surface.enums:
        # Un membre ajouté ne change aucune valeur lue : c'est un ajout (task-508, faux positif AuditActionType). Un membre
        # retiré, renommé ou dont la valeur change (task-515, « Trash = 6 » explicite) est un impact.
        before, after = old_enums.get(enum, {}), new_enums.get(enum, {})
        if enum in old_enums and any(after.get(member) != value for member, value in before.items()):
            report.reasons.append(f'énumération {enum} modifiée : {consumer} la décode par rang')

    old_routes, new_routes = controller_routes(old_all), controller_routes(new_all)
    for route in sorted(surface.routes):
        if route_present(route, old_routes) and not route_present(route, new_routes):
            report.reasons.append(f'route {route[0]} {route[1]} disparaît (appelée par {consumer})')

    for path in sorted(set(old) | set(new)):
        removed = token_lines(old.get(path, ''), new.get(path, ''))
        for token in sorted({*surface.error_codes, *surface.sent_tokens}):
            if any(token in line for line in removed[0]) and not any(token in line for line in removed[1]):
                report.reasons.append(f'« {token} » retiré de {path} (utilisé par {consumer})')
        for token in JSON_SHAPE_TOKENS:
            # Un fichier neuf ne change la forme d'aucun JSON déjà lu (task-508, faux positif AssistantAccessDto).
            if old.get(path) and any(token in line for line in removed[0] + removed[1]):
                report.reasons.append(f'forme du JSON modifiée dans {path} (« {token} »)')
                break
    return report


def token_lines(old: str, new: str) -> tuple[list[str], list[str]]:
    """Lignes présentes seulement avant, puis seulement après (multiensemble)."""
    old_lines, new_lines = old.splitlines(), new.splitlines()
    remaining = list(new_lines)
    only_old = []
    for line in old_lines:
        if line in remaining:
            remaining.remove(line)
        else:
            only_old.append(line)
    return only_old, remaining


def missing_from_base(surface: Surface, dtos: str, controllers: str) -> tuple[list[str], list[str]]:
    """
    Ce que la surface déclare et que origin/develop ne contient pas, en (erreurs, avertissements).
    Erreur : une classe, une énumération, une route ou (pour api-mcp) un code introuvable. Un analyseur
    ou une déclaration est alors périmé, et « aucun impact » ne voudrait rien dire.
    Avertissement : un champ isolé absent. Le consommateur le lit en lecteur tolérant (un champ ajouté
    par une task pas encore mergée, un champ calculé côté client) : son absence ne casse rien.
    """
    errors, warnings = [], []
    # task-518 — un contrat lu peut être déclaré dans un contrôleur d'api-mail (AddTagRequest) : ses champs se cherchent là
    # aussi. Une classe de dtos-mss garde la priorité sur un homonyme de contrôleur.
    members = {**class_members(controllers), **class_members(dtos)}
    for dto, read in sorted(surface.fields.items()):
        if dto not in members:
            errors.append(f'classe {dto} (lue par {surface.readers.get(dto, "?")})')
            continue
        warnings += [f'{dto}.{name}' for name in sorted(read - set(members[dto]))]
    enums = enum_members(dtos)
    errors += [f'énumération {e}' for e in surface.enums if e not in enums]
    routes = controller_routes(controllers)
    errors += [f'route {v} {r}' for v, r in sorted(surface.routes) if not route_present((v, r), routes)]
    if surface.codes_must_exist:
        errors += [f'code {c}' for c in sorted(surface.error_codes) if f'"{c}"' not in dtos]
    return errors, warnings


# --- Consommateurs ------------------------------------------------------------------------------

@dataclass
class Base:
    """Ce que origin/develop contient, lu une fois pour tous les consommateurs."""
    dtos: str
    controllers: str

    @property
    def dto_classes(self) -> set[str]:
        return set(class_members(self.dtos))

    @property
    def dto_enums(self) -> set[str]:
        return set(enum_members(self.dtos))


def read_base(root: Path) -> Base:
    return Base(dtos=base_sources(root / REPOS['dtos-mss'], '.'),
                controllers=base_sources(root / REPOS['api-mail'], 'src/Api/Controllers'))


def with_branch(base: Base, changes: dict[str, tuple[dict[str, str], dict[str, str]]]) -> Base:
    """origin/develop, complété de ce que la branche écrit dans dtos-mss et dans les contrôleurs d'api-mail."""
    dtos_new = changes.get('dtos-mss', ({}, {}))[1]
    api_new = changes.get('api-mail', ({}, {}))[1]
    controllers_new = [content for path, content in api_new.items() if path.startswith('src/Api/Controllers')]
    return Base(dtos=chr(10).join([base.dtos, *dtos_new.values()]),
                controllers=chr(10).join([base.controllers, *controllers_new]))


def consumers(base: Base | None = None) -> list[Consumer]:
    def mobile(root: Path) -> Surface:
        b = base or read_base(root)
        surface = client_surface(root, CLIENT_MOBILE_MODELS, CLIENT_MOBILE_SOURCES, b.dto_classes, b.dto_enums)
        surface.error_codes = {c for c in surface.error_codes if f'"{c}"' in b.dtos}
        return surface

    def angular(root: Path) -> Surface:
        b = base or read_base(root)
        surface = client_surface(root, CLIENT_ANGULAR_MODELS, CLIENT_ANGULAR_SOURCES, b.dto_classes, b.dto_enums)
        surface.error_codes = {c for c in surface.error_codes if f'"{c}"' in b.dtos}
        return surface

    return [
        Consumer('api-mcp', 'pushable', derive_mcp_surface, MCP_API_MAIL),
        Consumer('client-mobile', 'pushable', mobile, CLIENT_MOBILE_MODELS),
        Consumer('client-angular', 'pushable', angular, CLIENT_ANGULAR_MODELS),
    ]


CONSUMER_NAMES = ('api-mcp', 'client-mobile', 'client-angular')

ADAPT = {
    'api-mcp': 'adapter api-mcp (contrats locaux, simulations, tests)',
    'client-mobile': 'adapter client-mobile (branche paresseuse, modèles, services, tests, scénario e2e)',
    'client-angular': 'adapter client-angular (modèles, services, tests ; code seul, fichiers listés pour l\'humain)',
}


def check(root: Path = ROOT, only: tuple[str, ...] = CONSUMER_NAMES) -> int:
    """Verdict par consommateur. 0 : aucun touché ; 1 : au moins un impact ; 2 : erreur d'outil."""
    unknown = [name for name in only if name not in CONSUMER_NAMES]
    if unknown:
        print(f'contract_impact : erreur — consommateur inconnu : {", ".join(unknown)} '
              f'(attendu : {", ".join(CONSUMER_NAMES)})')
        return 2
    try:
        base = read_base(root)
        changes = {}
        for name, repo_path in REPOS.items():
            repo = root / repo_path
            files = changed_files(repo)
            changes[name] = ({f: old_content(repo, f) for f in files}, {f: new_content(repo, f) for f in files})
    except (RuntimeError, OSError) as error:
        print(f'contract_impact : erreur — {error}')
        return 2

    # La surface se cherche sur origin/develop ET sur ce que la branche ajoute : une task qui ajoute un contrat et le
    # fait lire par un client dans le même cycle n'est pas une surface introuvable (task-462, premier cas). Seul ce qui
    # n'existe nulle part est une erreur d'outil.
    branch = with_branch(base, changes)

    worst = 0
    width = max(len(n) for n in only)
    for consumer in consumers(branch):
        if consumer.name not in only:
            continue
        label = consumer.name.ljust(width)
        try:
            surface = consumer.derive(root)
            errors, warnings = missing_from_base(surface, branch.dtos, branch.controllers)
        except (LookupError, RuntimeError, OSError, KeyError) as error:
            print(f'{label} : ERREUR — {error}')
            worst = 2
            continue
        if errors:
            print(f'{label} : ERREUR — surface introuvable sur origin/develop comme sur la branche '
                  '(analyseur ou déclaration périmé) :')
            for item in errors:
                print(f'  - {item}')
            worst = 2
            continue
        reasons = []
        for repo_name, (old, new) in changes.items():
            report = compare(surface, old, new, consumer.name)
            reasons += [f'{repo_name} : {reason}' for reason in report.reasons]
        if warnings:
            shown = ', '.join(warnings[:6]) + (f', … (+{len(warnings) - 6})' if len(warnings) > 6 else '')
            print(f'{label} : avertissement — {len(warnings)} champ(s) lu(s) absent(s) de origin/develop '
                  f'(lecture tolérante, sans effet) : {shown}')
        if not reasons:
            print(f'{label} : aucun impact')
            continue
        print(f'{label} : IMPACT — la task doit {ADAPT[consumer.name]} :')
        for reason in reasons:
            print(f'  - {reason}')
        worst = max(worst, 1)
    return worst


def show_surface(root: Path = ROOT, name: str = 'api-mcp') -> int:
    consumer = next((c for c in consumers() if c.name == name), None)
    if consumer is None:
        print(f'consommateur inconnu : {name} (attendu : {", ".join(CONSUMER_NAMES)})')
        return 2
    surface = consumer.derive(root)
    print(f'Surface de {name} ({consumer.git_mode}) :')
    print('Champs lus :')
    for dto, read in sorted(surface.fields.items()):
        reader = surface.readers.get(dto, name)
        print(f'  {dto} : {", ".join(sorted(read))}' + ('' if reader == name else f'  [{reader}]'))
    print('Routes appelées :')
    for verb, route in sorted(surface.routes, key=lambda r: (r[1], r[0])):
        print(f'  {verb} {route}')
    print(f'Codes d\'erreur lus : {", ".join(sorted(surface.error_codes)) or "aucun"}')
    print(f'Énumérations décodées par rang : {", ".join(surface.enums) or "aucune"}')
    if surface.sent_tokens:
        print(f'En-têtes, cookie et paramètres envoyés : {", ".join(surface.sent_tokens)}')
    if surface.outside_dtos:
        print('Modèles en *Dto sans classe dtos-mss (hors surface) :')
        for model, reason in sorted(surface.outside_dtos.items()):
            print(f'  {model} : {reason}')
    if surface.local_models:
        print('Modèles de vue locaux (hors surface) :')
        for model, path in sorted(surface.local_models.items()):
            print(f'  {model}  [{path}]')
    return 0


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    command = args[0] if args else ''
    consumer = args[args.index('--consumer') + 1] if '--consumer' in args and args.index('--consumer') + 1 < len(args) else None
    if command == 'check':
        return check(only=(consumer,) if consumer else CONSUMER_NAMES)
    if command == 'surface':
        return show_surface(name=consumer or 'api-mcp')
    print(__doc__)
    return 2


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main())
