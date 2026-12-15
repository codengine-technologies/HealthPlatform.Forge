"""Tests de Tools/contracts/mcp_impact.py — sur des dépôts git temporaires, avec les vrais fichiers.

Les dépôts temporaires reprennent les fichiers réels d'api-mcp, et ceux d'api-mail et de dtos-mss tels
qu'ils sont sur origin/develop : un analyseur qui ne comprendrait plus le code réel échoue ici.

    python -m unittest Tools/contracts/test_mcp_impact.py
"""
from __future__ import annotations

import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mcp_impact  # noqa: E402

WORKSPACE = mcp_impact.ROOT
DTO_FILES = ['MailboxDto.cs', 'FolderDto.cs', 'MailDto.cs', 'MailAddressDto.cs', 'SearchRequestDto.cs', 'SearchResultDto.cs',
             'AttachmentDto.cs', 'MailContentDto.cs', 'PractitionerDto.cs', 'ReferenceCodeDto.cs', 'ContactDto.cs',
             'MailThreadInfoDto.cs', 'DashboardWorkCountersDto.cs', 'PractitionerSearchQueryDto.cs',
             # task-510 — les filtres de la recherche et la page « À traiter ».
             'SearchFilterDto.cs', 'SearchFilterFieldDto.cs', 'SearchFilterStatusDto.cs', 'SearchFilterDateDto.cs',
             'SearchFilterContentTypeDto.cs', 'PagedResultDto.cs',
             # task-513 — le brouillon écrit et lu, et la signature par défaut ; task-514 — la réponse à l'écriture.
             'SaveDraftDto.cs', 'DraftDto.cs', 'MailSignatureDto.cs', 'DraftResultDto.cs',
             # task-515 — l'action groupée de delete_messages et restore_messages.
             'BulkMailActionRequestDto.cs', 'BulkMailActionResultDto.cs', 'BulkMailActionType.cs', 'MailKeyDto.cs',
             # task-517 — le résultat de « traité » en groupe et l'état de traitement, lus par mark_messages.
             'MailHandlingBulkResultDto.cs', 'MailHandlingDto.cs',
             # task-518 — l'étiquette, lue par list_tags et sur chaque en-tête.
             'TagDto.cs',
             # task-488 — la citation d'une réponse, lue par reply_to_message.
             'ReplyQuoteDto.cs']
CONTROLLERS = 'src/Api/Controllers/V1'
CONTROLLER_FILES = ['AccountController.cs', 'MailController.cs', 'SearchController.cs', 'AssistantController.cs',
                    'DirectoryController.cs', 'ContactController.cs', 'DashboardController.cs', 'MailHandlingController.cs',
                    # task-513 et task-514 — les brouillons, la signature par défaut ; task-515 — l'action groupée.
                    'DraftController.cs', 'SignatureController.cs', 'BulkMailActionsController.cs',
                    # task-488 — la route de la citation d'une réponse (reply-quote).
                    'ReplyQuoteController.cs']
PROGRAM = 'src/Api/Program.cs'
# task-512 — l'en-tête d'issue de la recherche dans l'annuaire, lu par search_directory.
DIRECTORY_RESULT = 'src/Application/Services/Implementation/AnnuaireSante/DirectorySearchResult.cs'


def sh(cwd: Path, *args: str) -> None:
    subprocess.run(args, cwd=cwd, check=True, capture_output=True)


# Fichiers qu'une task en cours ajoute et qu'origin/develop n'a pas encore : lus sur la branche, comme l'outil cherche la
# surface sur origin/develop ET sur la branche (task-479). Tout autre fichier absent d'origin/develop fait échouer le
# banc : un renommage ou une suppression sur develop ne passe pas en silence. Retirer l'entrée une fois la task mergée.
BRANCH_ONLY = {('Api/Mail', 'src/Api/Controllers/V1/AssistantController.cs'),
               # task-488 — la citation d'une réponse, que lit reply_to_message, et sa route.
               ('Dtos', 'ReplyQuoteDto.cs'),
               ('Api/Mail', 'src/Api/Controllers/V1/ReplyQuoteController.cs')}

# Fichiers qu'une task en cours MODIFIE, et dont l'api-mcp de sa branche lit déjà la nouvelle surface : lus sur la branche.
# Lus sur origin/develop, ils feraient échouer le banc en « surface introuvable ». Retirer l'entrée une fois la task mergée.
BRANCH_AHEAD: set[tuple[str, str]] = set()


def skip_unless_mcp_has(test: unittest.TestCase, marker: str, task: str) -> None:
    """Saute un test qui affirme une surface qu'une task EN COURS ajoute à api-mcp.

    Chaque couloir lit son propre api-mcp, extrait sur la branche de SA task : la surface d'une autre task n'y est pas
    avant son merge, et le test y échouerait (task-514, task-515 et task-513, 2026-12-11). Le marqueur est un texte que
    seule cette task écrit dans ApiMailContracts.cs ou ApiMailRoutes.cs. Retirer l'appel une fois la task mergée.
    """
    sources = ''.join((WORKSPACE / mcp_impact.MCP_API_MAIL / name).read_text(encoding='utf-8')
                      for name in ('ApiMailContracts.cs', 'ApiMailRoutes.cs'))
    if marker not in sources:
        test.skipTest(f'api-mcp extrait sans {task} (autre couloir, avant le merge)')


def real(repo: str, path: str) -> str:
    if (repo, path) in BRANCH_AHEAD:
        return (WORKSPACE / repo / path).read_text(encoding='utf-8-sig')
    done = subprocess.run(['git', '-C', str(WORKSPACE / repo), 'show', f'origin/develop:{path}'],
                          capture_output=True, text=True, encoding='utf-8')
    if done.returncode == 0:
        return done.stdout
    if (repo, path) not in BRANCH_ONLY:
        raise FileNotFoundError(f'{repo}/{path} absent de origin/develop : banc de test périmé ({done.stderr.strip()})')
    file = WORKSPACE / repo / path
    # Un autre couloir, sur la branche d'une autre task, n'a pas le fichier : rien à lire, comme sur origin/develop.
    return file.read_text(encoding='utf-8-sig') if file.exists() else ''


def make_repo(path: Path, files: dict[str, str]) -> None:
    path.mkdir(parents=True, exist_ok=True)
    sh(path, 'git', 'init', '-q')
    sh(path, 'git', 'config', 'user.email', 't@t')
    sh(path, 'git', 'config', 'user.name', 't')
    for name, content in files.items():
        (path / name).parent.mkdir(parents=True, exist_ok=True)
        (path / name).write_text(content, encoding='utf-8')
    sh(path, 'git', 'add', '.')
    sh(path, 'git', 'commit', '-q', '-m', 'develop')
    sh(path, 'git', 'update-ref', 'refs/remotes/origin/develop', 'HEAD')


class Workspace:
    """Un espace de travail temporaire : api-mcp réel, api-mail et dtos-mss de origin/develop."""

    def __init__(self, root: Path):
        self.root = root
        mcp = root / mcp_impact.MCP_API_MAIL
        mcp.mkdir(parents=True)
        for name in ('ApiMailContracts.cs', 'ApiMailRoutes.cs'):
            shutil.copy(WORKSPACE / mcp_impact.MCP_API_MAIL / name, mcp / name)
        self.dtos = root / 'Dtos'
        make_repo(self.dtos, {f: real('Dtos', f) for f in DTO_FILES})
        self.api = root / 'Api/Mail'
        files = {f'{CONTROLLERS}/{f}': real('Api/Mail', f'{CONTROLLERS}/{f}') for f in CONTROLLER_FILES}
        files[PROGRAM] = real('Api/Mail', PROGRAM)
        files[DIRECTORY_RESULT] = real('Api/Mail', DIRECTORY_RESULT)
        make_repo(self.api, files)

    def edit(self, repo: Path, path: str, old: str, new: str) -> None:
        file = repo / path
        text = file.read_text(encoding='utf-8')
        assert old in text, f'motif absent de {path} : {old}'
        file.write_text(text.replace(old, new, 1), encoding='utf-8')

    def check(self) -> tuple[int, str]:
        out = io.StringIO()
        with redirect_stdout(out):
            code = mcp_impact.check(self.root)
        return code, out.getvalue()


class SurfaceTests(unittest.TestCase):
    def test_surface_is_derived_from_the_real_api_mcp(self):
        surface = mcp_impact.derive_surface(WORKSPACE)

        self.assertIn('email', surface.fields['MailboxDto'])
        self.assertIn('unreadcount', surface.fields['FolderDto'])
        self.assertIn(('POST', 'api/v1/search/semantic'), surface.routes)
        self.assertIn(('GET', 'api/v1/mail/folders/{}/emails/{}'), surface.routes)
        self.assertIn('MAILBOX_ACCESS_REFUSED', surface.error_codes)

    def test_surface_covers_the_message_read_by_the_assistant(self):
        # task-479 — read_message lit le contenu par la route réservée à l'assistant, avec la clé du canal, et la
        # liste des pièces jointes dans les en-têtes : un retrait de l'un d'eux doit être vu.
        surface = mcp_impact.derive_surface(WORKSPACE)

        self.assertTrue({'filename', 'contenttype', 'size'} <= surface.fields['AttachmentDto'])
        self.assertTrue({'body', 'bodyhtml'} <= surface.fields['MailContentDto'])
        self.assertTrue({'attachments', 'to', 'cc'} <= surface.fields['MailDto'])
        self.assertIn(('GET', 'api/v1/assistant/folders/{}/emails/{}/content'), surface.routes)
        self.assertIn('X-Assistant-Channel-Key', surface.sent_tokens)

    def test_surface_covers_the_filtered_reads(self):
        # task-510 — list_messages et search_messages filtrent par api-mail : un filtre retiré de SearchFilterDto, ou la
        # route « À traiter » retirée, priverait l'assistant d'un filtre sans qu'aucun test d'api-mcp ne rougisse.
        routes_source = (WORKSPACE / mcp_impact.MCP_API_MAIL / 'ApiMailRoutes.cs').read_text(encoding='utf-8')
        if 'static string ToHandlePage(' not in routes_source:
            self.skipTest('api-mcp extrait sans task-510 (autre couloir, avant le merge)')
        surface = mcp_impact.derive_surface(WORKSPACE)

        self.assertTrue({'filters', 'offset'} <= surface.fields['SearchRequestDto'])
        self.assertIn('hasabnormalbiology', surface.fields['SearchFilterContentTypeDto'])
        self.assertTrue({'isread', 'isimportant'} <= surface.fields['SearchFilterStatusDto'])
        self.assertTrue({'sentdatefrom', 'sentdateto'} <= surface.fields['SearchFilterDateDto'])
        self.assertTrue({'items', 'totalcount'} <= surface.fields['PagedResultDto'])
        self.assertIn(('GET', 'api/v1/mail/folders/{}/emails/to-handle/page'), surface.routes)

    def test_surface_covers_the_thread_and_the_work_counters(self):
        # task-511 — get_thread lit le Message-ID de l'en-tête puis le fil ; get_mailbox_overview lit « à traiter » des
        # dossiers et les compteurs de travail : un retrait de l'un d'eux doit être vu.
        routes_source = (WORKSPACE / mcp_impact.MCP_API_MAIL / 'ApiMailRoutes.cs').read_text(encoding='utf-8')
        if 'static string Thread(' not in routes_source:
            self.skipTest('api-mcp extrait sans task-511 (autre couloir, avant le merge)')
        surface = mcp_impact.derive_surface(WORKSPACE)

        self.assertIn('messageid', surface.fields['MailDto'])
        self.assertTrue({'uid', 'folderpath', 'sentdate'} <= surface.fields['MailThreadItemDto'])
        self.assertIn('tohandlecount', surface.fields['FolderDto'])
        self.assertTrue({'tohandle', 'forme', 'biologypending', 'unassigned'} <= surface.fields['DashboardWorkCountersDto'])
        self.assertIn(('GET', 'api/v1/mail/thread/{}'), surface.routes)
        self.assertIn(('GET', 'api/v1/dashboard/work-counters'), surface.routes)

    def test_surface_covers_the_reply_and_forward_draft(self):
        # task-514 — reply_to_message et forward_message écrivent un brouillon (POST drafts) avec le fil (Reply-To, In-Reply-To,
        # References) et les pièces jointes d'origine par référence : un retrait de l'un d'eux doit être vu.
        # ApiSaveDraft ne suffit pas : task-513 le déclare aussi. ApiDraftAttachment n'appartient qu'à task-514.
        skip_unless_mcp_has(self, 'record ApiDraftAttachment(', 'task-514')
        surface = mcp_impact.derive_surface(WORKSPACE)

        self.assertTrue({'replyto', 'references', 'messageid'} <= surface.fields['MailDto'])
        self.assertTrue({'draftid', 'to', 'cc', 'subject', 'body', 'bodyhtml', 'inreplyto', 'references', 'attachments'}
                        <= surface.fields['SaveDraftDto'])
        self.assertTrue({'sourcefolderpath', 'sourceuid', 'sourceoccurrence'} <= surface.fields['AttachmentDto'])
        self.assertIn('draftid', surface.fields['DraftResultDto'])
        self.assertIn(('POST', 'api/v1/mail/drafts'), surface.routes)

    def test_a_file_missing_on_develop_fails_the_bench_unless_declared_branch_only(self):
        # Reprise 1 de task-479, S7 : le repli sur la branche est nommé, jamais silencieux.
        with self.assertRaisesRegex(FileNotFoundError, 'absent de origin/develop'):
            real('Api/Mail', 'src/Api/Controllers/V1/NoSuchController.cs')

    def test_a_record_without_declared_dto_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            mcp = Path(tmp) / mcp_impact.MCP_API_MAIL
            mcp.mkdir(parents=True)
            source = (WORKSPACE / mcp_impact.MCP_API_MAIL / 'ApiMailContracts.cs').read_text(encoding='utf-8')
            (mcp / 'ApiMailContracts.cs').write_text(source + '\ninternal sealed record ApiPatient(string Ins);\n', encoding='utf-8')
            shutil.copy(WORKSPACE / mcp_impact.MCP_API_MAIL / 'ApiMailRoutes.cs', mcp / 'ApiMailRoutes.cs')

            with self.assertRaisesRegex(LookupError, 'ApiPatient'):
                mcp_impact.derive_surface(Path(tmp))


    def test_surface_covers_the_recipient_search(self):
        # task-512 — search_directory et search_contacts lisent l'annuaire, sa nomenclature et les contacts : un champ lu
        # ou une route retirés doivent être vus. Le RPPS et l'INS ne sont pas lus.
        routes_source = (WORKSPACE / mcp_impact.MCP_API_MAIL / 'ApiMailRoutes.cs').read_text(encoding='utf-8')
        if 'DirectorySearch' not in routes_source:
            self.skipTest('api-mcp extrait sans task-512 (autre couloir, avant le merge)')
        surface = mcp_impact.derive_surface(WORKSPACE)

        self.assertTrue({'lastname', 'specialtylabel', 'city', 'emails'} <= surface.fields['PractitionerDto'])
        self.assertTrue({'mssaddresses', 'type', 'defaultmssaddress'} <= surface.fields['ContactDto'])
        self.assertTrue({'code', 'label'} <= surface.fields['ReferenceCodeDto'])
        self.assertNotIn('rpps', surface.fields['PractitionerDto'] | surface.fields['ContactDto'])
        self.assertNotIn('ins', surface.fields['ContactDto'])
        self.assertIn('ContactType', surface.enums)
        self.assertTrue({'hasmssaddress', 'pagesize', 'specialtycode', 'lastname'} <= surface.fields['PractitionerSearchQueryDto'])
        self.assertIn('X-Directory-Search-Outcome', surface.sent_tokens)
        self.assertIn('[FromQuery] string q,', surface.sent_tokens)
        for route in ('api/v1/directory/practitioners/search', 'api/v1/directory/specialties', 'api/v1/contact/search'):
            self.assertIn(('GET', route), surface.routes)

    def test_surface_covers_the_bulk_action_of_the_trash_tools(self):
        # task-515 — delete_messages et restore_messages passent par l'action groupée : la requête envoyée, le résultat lu
        # (chaque échec et sa raison), le rang de l'action et la route.
        routes_source = (WORKSPACE / mcp_impact.MCP_API_MAIL / 'ApiMailRoutes.cs').read_text(encoding='utf-8')
        if 'BulkActions' not in routes_source:
            self.skipTest('api-mcp extrait sans task-515 (autre couloir, avant le merge)')
        surface = mcp_impact.derive_surface(WORKSPACE)

        self.assertTrue({'action', 'targetfolderpath', 'items'} <= surface.fields['BulkMailActionRequestDto'])
        self.assertTrue({'folderpath', 'uid'} <= surface.fields['MailKeyDto'])
        self.assertTrue({'succeeded', 'failed'} <= surface.fields['BulkMailActionResultDto'])
        self.assertTrue({'uid', 'reason'} <= surface.fields['BulkMailActionFailureDto'])
        self.assertIn('BulkMailActionType', surface.enums)
        self.assertIn(('POST', 'api/v1/mail/bulk-actions'), surface.routes)

    def test_the_surface_carries_the_mark_routes_and_the_handled_result(self):
        # task-517 — mark_messages : « traité » en groupe, « remettre à traiter » un message à la fois, le résultat de
        # « traité » (messages traités, messages exclus pour une biologie à acquitter) et l'état de traitement de l'en-tête.
        # Les drapeaux passent par l'action groupée : les routes d'état read/unread/flagged/unflagged ne sont pas lues.
        routes_source = (WORKSPACE / mcp_impact.MCP_API_MAIL / 'ApiMailRoutes.cs').read_text(encoding='utf-8')
        if 'BulkStatus' not in routes_source:
            self.skipTest('api-mcp extrait sans task-517 (autre couloir, avant le merge)')
        surface = mcp_impact.derive_surface(WORKSPACE)

        self.assertIn(('PUT', 'api/v1/mail/folders/{}/emails/bulk/status/handled'), surface.routes)
        self.assertNotIn(('PUT', 'api/v1/mail/folders/{}/emails/bulk/status/read'), surface.routes)
        self.assertIn(('PUT', 'api/v1/mail/folders/{}/emails/{}/status/to-handle'), surface.routes)
        self.assertIn(('POST', 'api/v1/mail/bulk-actions'), surface.routes)
        self.assertTrue({'handled', 'excludedbiology'} <= surface.fields['MailHandlingBulkResultDto'])
        self.assertTrue({'istohandle', 'ishandled'} <= surface.fields['MailHandlingDto'])
        self.assertIn('handling', surface.fields['MailDto'])

    def test_the_surface_carries_the_tag_routes_and_the_add_request_declared_in_a_controller(self):
        # task-518 — list_tags, list_messages_by_tag et tag_messages : les deux lectures, poser et retirer une étiquette d'un
        # message, l'étiquette lue sur chaque en-tête, et la demande d'ajout, déclarée dans MailController (pas dans dtos-mss).
        skip_unless_mcp_has(self, 'record ApiTag(', 'task-518')
        surface = mcp_impact.derive_surface(WORKSPACE)

        for route in (('GET', 'api/v1/mail/tags'), ('GET', 'api/v1/mail/tags/emails'),
                      ('POST', 'api/v1/mail/folders/{}/emails/{}/tags'), ('DELETE', 'api/v1/mail/folders/{}/emails/{}/tags/{}')):
            self.assertIn(route, surface.routes)
        self.assertEqual({'tagname'}, surface.fields['AddTagRequest'])
        self.assertTrue({'code', 'name', 'type'} <= surface.fields['TagDto'])
        self.assertTrue({'items', 'totalcount'} <= surface.fields['PagedResultDto'])
        self.assertIn('tags', surface.fields['MailDto'])


class CheckTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ws = Workspace(Path(self._tmp.name))

    def tearDown(self):
        self._tmp.cleanup()

    def assert_impact(self, expected: str):
        code, out = self.ws.check()
        self.assertEqual(1, code, out)
        self.assertIn(expected, out)

    def test_nothing_changed_means_no_impact(self):
        code, out = self.ws.check()
        self.assertEqual(0, code, out)

    def test_adding_a_field_is_not_an_impact(self):
        self.ws.edit(self.ws.dtos, 'MailboxDto.cs', 'public string Email { get; set; }',
                     'public string Email { get; set; }\n    public string? Nouveau { get; set; }')
        code, out = self.ws.check()
        self.assertEqual(0, code, out)

    def test_removing_a_read_field_is_an_impact(self):
        self.ws.edit(self.ws.dtos, 'MailboxDto.cs', 'public string Email { get; set; }', 'public string Adresse { get; set; }')
        self.assert_impact('MailboxDto.email disparaît')

    def test_changing_the_type_of_a_read_field_is_an_impact(self):
        self.ws.edit(self.ws.dtos, 'FolderDto.cs', 'public int UnreadCount { get; set; }', 'public long UnreadCount { get; set; }')
        self.assert_impact('FolderDto.unreadcount change de type')

    def test_reordering_an_enum_decoded_by_rank_is_an_impact(self):
        self.ws.edit(self.ws.dtos, 'FolderDto.cs', 'Inbox,\n    Sent,', 'Sent,\n    Inbox,')
        self.assert_impact('énumération FolderType modifiée')

    def test_reordering_the_draft_status_is_an_impact(self):
        # task-513 — update_draft refuse un brouillon au rang 1 (Sending) : un réordonnancement désarmerait le verrou.
        self.ws.edit(self.ws.dtos, 'DraftDto.cs', 'Editing = 0,\n    Sending = 1', 'Sending = 0,\n    Editing = 1')
        self.assert_impact('énumération DraftStatusDto modifiée')

    def test_changing_the_explicit_value_of_a_member_decoded_by_rank_is_an_impact(self):
        # task-515 — api-mcp envoie l'action groupée par sa valeur (Trash = 6) : la changer enverrait une autre action.
        self.ws.edit(self.ws.dtos, 'BulkMailActionType.cs', 'Trash = 6,', 'Trash = 7,')
        self.assert_impact('énumération BulkMailActionType modifiée')

    def test_removing_the_reason_of_a_bulk_failure_is_an_impact(self):
        # task-515 — sans raison, delete_messages ne dirait plus pourquoi un message n'est pas allé à la Corbeille.
        skip_unless_mcp_has(self, 'record ApiBulkMailActionFailure(', 'task-515')
        self.ws.edit(self.ws.dtos, 'BulkMailActionResultDto.cs', 'public string Reason { get; init; } = string.Empty;', '')
        self.assert_impact('BulkMailActionFailureDto.reason disparaît')

    def test_removing_the_bulk_action_route_is_an_impact(self):
        skip_unless_mcp_has(self, 'BulkActions', 'task-515')
        self.ws.edit(self.ws.api, f'{CONTROLLERS}/BulkMailActionsController.cs', '[HttpPost]', '[HttpPut]')
        self.assert_impact('api/v1/mail/bulk-actions')

    def test_renaming_the_name_of_the_tag_request_declared_in_a_controller_is_an_impact(self):
        # task-518 — tag_messages envoie { tagName } : renommé, api-mail recevrait un nom vide et refuserait chaque ajout.
        skip_unless_mcp_has(self, 'record ApiAddTagRequest(', 'task-518')
        self.ws.edit(self.ws.api, f'{CONTROLLERS}/MailController.cs', 'public string TagName { get; set; }',
                     'public string Name { get; set; }')
        self.assert_impact('AddTagRequest.tagname disparaît')

    def test_removing_the_route_that_removes_a_tag_from_a_message_is_an_impact(self):
        # task-518 — tag_messages retire une étiquette par cette route : déplacée, chaque retrait répondrait « indisponible ».
        skip_unless_mcp_has(self, 'MessageTag(', 'task-518')
        self.ws.edit(self.ws.api, f'{CONTROLLERS}/MailController.cs',
                     '[HttpDelete("folders/{foldername}/emails/{emailid}/tags/{tagcode}")]',
                     '[HttpDelete("folders/{foldername}/emails/{emailid}/etiquettes/{tagcode}")]')
        self.assert_impact('route DELETE api/v1/mail/folders/{}/emails/{}/tags/{} disparaît')

    def test_appending_a_member_to_an_enum_decoded_by_rank_is_not_an_impact(self):
        self.ws.edit(self.ws.dtos, 'FolderDto.cs', '    Custom,\n    Tag\n}', '    Custom,\n    Tag,\n    Archive\n}')
        code, out = self.ws.check()
        self.assertEqual(0, code, out)

    def test_a_negative_sentinel_after_the_last_member_does_not_count_as_a_rank(self):
        self.ws.edit(self.ws.dtos, 'FolderDto.cs', '    Custom,\n    Tag\n}', '    Custom,\n    Tag,\n    Unknown = -1\n}')
        sh(self.ws.dtos, 'git', 'commit', '-q', '-am', 'sentinelle sur develop')
        sh(self.ws.dtos, 'git', 'update-ref', 'refs/remotes/origin/develop', 'HEAD')
        self.ws.edit(self.ws.dtos, 'FolderDto.cs', '    Tag,\n    Unknown = -1', '    Tag,\n    Archive,\n    Unknown = -1')
        code, out = self.ws.check()
        self.assertEqual(0, code, out)

    def test_a_new_file_carrying_a_json_shape_token_is_not_an_impact(self):
        (self.ws.dtos / 'NouveauDto.cs').write_text(
            '[JsonConverter(typeof(JsonStringEnumConverter<Niveau>))]\npublic enum Niveau { A, B }\n', encoding='utf-8')
        code, out = self.ws.check()
        self.assertEqual(0, code, out)

    def test_removing_a_called_route_is_an_impact(self):
        self.ws.edit(self.ws.api, f'{CONTROLLERS}/SearchController.cs', '[HttpPost("semantic")]', '[HttpPost("semantique")]')
        self.assert_impact('route POST api/v1/search/semantic disparaît')

    def test_removing_the_draft_send_route_is_an_impact(self):
        # task-513 — send_draft envoie par cette route : la retirer laisserait l'outil répondre « indisponible ».
        skip_unless_mcp_has(self, 'DraftSend(', 'task-513')
        self.ws.edit(self.ws.api, f'{CONTROLLERS}/DraftController.cs', '[HttpPost("{draftId:guid}/send")]',
                     '[HttpPost("{draftId:guid}/envoyer")]')
        self.assert_impact('route POST api/v1/mail/drafts/{}/send disparaît')

    def test_removing_a_draft_field_read_by_send_draft_is_an_impact(self):
        # task-513 — l'écho de send_draft compare les destinataires cachés (Bcc) du brouillon enregistré.
        skip_unless_mcp_has(self, 'record ApiDraft(', 'task-513')
        self.ws.edit(self.ws.dtos, 'DraftDto.cs', ' Bcc ', ' BlindCopies ')
        self.assert_impact('DraftDto.bcc')

    def test_renaming_the_directory_outcome_header_is_an_impact(self):
        # task-512 — sans l'en-tête, une panne partielle de l'annuaire passerait pour « aucun résultat ».
        self.ws.edit(self.ws.api, DIRECTORY_RESULT, '"X-Directory-Search-Outcome"', '"X-Directory-Outcome"')
        self.assert_impact('« X-Directory-Search-Outcome » retiré')

    def test_no_longer_emitting_the_directory_outcome_header_is_an_impact(self):
        # task-512 (revue, passage 2) — la constante survit (CORS), mais l'en-tête n'est plus émis : api-mcp lirait
        # « complete » et une panne partielle passerait pour « aucun résultat ».
        self.ws.edit(self.ws.api, f'{CONTROLLERS}/DirectoryController.cs',
                     'Response.Headers[DirectorySearchHeaders.Outcome] = result.OutcomeHeaderValue;', '')
        self.assert_impact('Response.Headers[DirectorySearchHeaders.Outcome]')

    def test_removing_a_criterion_sent_to_the_directory_is_an_impact(self):
        # task-512 — HasMssAddress est envoyé en paramètre de requête : retiré du DTO, l'annuaire rendrait des
        # professionnels sans adresse MSSanté.
        self.ws.edit(self.ws.dtos, 'PractitionerSearchQueryDto.cs', 'public bool HasMssAddress { get; set; }', '')
        self.assert_impact('PractitionerSearchQueryDto.hasmssaddress disparaît')

    def test_removing_a_translated_error_code_is_an_impact(self):
        self.ws.edit(self.ws.dtos, 'MailboxDto.cs', '"MAILBOX_ACCESS_REFUSED"', '"MAILBOX_OPERATOR_REFUSED"')
        self.assert_impact('MAILBOX_ACCESS_REFUSED')

    def test_changing_the_json_shape_is_an_impact(self):
        self.ws.edit(self.ws.api, PROGRAM, 'JsonNamingPolicy.CamelCase', 'JsonNamingPolicy.SnakeCaseLower')
        self.assert_impact('forme du JSON modifiée')

    def test_a_class_missing_on_develop_is_a_tool_error_not_a_silent_pass(self):
        self.ws.edit(self.ws.dtos, 'SearchResultDto.cs', 'class SearchHitDto', 'class SearchMatchDto')
        sh(self.ws.dtos, 'git', 'commit', '-q', '-am', 'renommage sur develop')
        sh(self.ws.dtos, 'git', 'update-ref', 'refs/remotes/origin/develop', 'HEAD')

        code, out = self.ws.check()

        self.assertEqual(2, code, out)
        self.assertIn('classe SearchHitDto', out)


class BaseTests(unittest.TestCase):
    def test_a_contract_declared_in_a_controller_is_found_there_not_reported_missing(self):
        # task-518 — AddTagRequest vit dans MailController : chercher ses champs dans dtos-mss seul en ferait une erreur
        # d'outil (classe introuvable) ou un faux « champ absent ».
        surface = mcp_impact.Surface(fields={'AddTagRequest': {'tagname'}}, routes=set(), error_codes=set(), enums=())
        controller = ('[Route("api/v1/Mail")]\npublic class MailController { }\n'
                      'public class AddTagRequest\n{\n    public string TagName { get; set; } = string.Empty;\n}\n')

        errors, warnings = mcp_impact.missing_from_base(surface, 'public class TagDto { public string Code { get; set; } }', controller)

        self.assertEqual(([], []), (errors, warnings))


class ParserTests(unittest.TestCase):
    def test_json_property_name_is_the_read_name(self):
        members = mcp_impact.class_members('public class X {\n [JsonPropertyName("proxy_session_id")]\n public string? Id { get; set; }\n}')
        self.assertIn('proxy_session_id', members['X'])

    def test_controller_routes_resolve_the_controller_token(self):
        routes = mcp_impact.controller_routes(
            '[Route("api/v{version:apiVersion}/[controller]")]\npublic class MailController {\n [HttpGet("folders/{foldername}")]\n}')
        self.assertEqual({('GET', 'api/v1/mail/folders/{}')}, routes)

    def test_controller_routes_read_an_absolute_template_without_the_prefix(self):
        # task-488 — « ~/ » : la route reply-quote est déclarée hors du préfixe de ConversationController.
        routes = mcp_impact.controller_routes(
            '[Route("api/v{version:apiVersion}/Mail/conversation")]\npublic sealed class ConversationController {\n'
            ' [HttpGet("{messageId}")]\n [HttpGet("~/api/v{version:apiVersion}/Mail/{messageId}/reply-quote")]\n}')
        self.assertEqual({('GET', 'api/v1/mail/conversation/{}'), ('GET', 'api/v1/mail/{}/reply-quote')}, routes)


if __name__ == '__main__':
    unittest.main()
