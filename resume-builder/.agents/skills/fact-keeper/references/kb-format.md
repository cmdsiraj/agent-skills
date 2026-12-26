# Knowledge base format

    <data>/
      profile.json
      items/<item-id>.json     one per job, project, degree, certification or award

## profile.json
    { "name": "...", "profession": "...", "target_roles": ["..."],
      "contact": { "email": "...", "phone": "...", "location": "...", "links": ["..."] } }
`name` and `contact` are required. Add `confirmed_on` (YYYY-MM-DD) once the user confirms it.

## item file
    { "id": "clinic-nurse", "type": "role", "title": "Staff Nurse",
      "organization": "Example Clinic", "start": "2023-04", "end": "present",
      "facts": [ { ...fact } ] }

- `id` matches the file name.
- `confirmed_on`: set when the user confirms title, organization and dates. Required to use the item.
- `type`: role, project, education, certification, award, volunteer, other.
- `start`, `end`: YYYY-MM; `end` may be "present". Optional if unknown. Never guess.

## fact
    { "id": "clinic-nurse-01",
      "text": "Trained 6 new nurses on the charting system.",
      "status": "confirmed", "confirmed_on": "2026-12-26",
      "kind": "action", "ownership": "lead",
      "source": { "type": "user", "ref": "init-kb interview" },
      "tags": ["training"] }

- Required: `id` (unique across the knowledge base), `text`, `status`, `source`.
- `status`: pending, confirmed, declined. Only confirmed facts may appear on a resume.
- `kind`: action, result, scope, skill.
- `ownership`: solo, lead, contributor, team.
- `source.type`: user, file, link.
